import asyncio
import secrets
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse, RedirectResponse
from pydantic import BaseModel, Field

from . import config, db, service
from .pii import get_logger, mask
from .tms import TMSError

log = get_logger("api")
STATIC = config.ROOT / "app" / "static"


async def background():
    last_poll = 0.0
    while True:
        try:
            await asyncio.to_thread(service.send_reminders)
            now = asyncio.get_running_loop().time()
            if config.POLL_SECONDS and now - last_poll >= config.POLL_SECONDS:
                last_poll = now
                await asyncio.to_thread(service.poll_once)
        except Exception as e:  # keep the loop alive
            log.error("background: %s", e)
        await asyncio.sleep(15)


@asynccontextmanager
async def lifespan(_):
    task = asyncio.create_task(background())
    yield
    task.cancel()


app = FastAPI(title="Dellivery NDR Agent", lifespan=lifespan)


class Start(BaseModel):
    awb: str = Field(min_length=1, max_length=64)
    tms_api_key: str = ""


class Msg(BaseModel):
    text: str = Field(min_length=1, max_length=1000)


def auth(x_console_token: str = Header("")):
    """Fails closed: with no CONSOLE_TOKEN set, the console is disabled."""
    if not config.CONSOLE_TOKEN or not secrets.compare_digest(x_console_token.encode(), config.CONSOLE_TOKEN.encode()):
        raise HTTPException(401, "bad console token")


def start_or_502(awb, key=""):
    try:
        return service.start(awb, key)
    except TMSError as e:
        raise HTTPException(502, str(e))


def deliver(cid, text):
    try:
        return {"messages": [{"text": t} for t in service.customer_message(cid, text)]}
    except KeyError:
        raise HTTPException(404, "unknown conversation")


if config.ENABLE_EVAL_HOOKS:
    @app.post("/api/eval/conversations")
    def eval_start(body: Start):
        cid, texts = start_or_502(body.awb, body.tms_api_key)
        return {"conversation_id": cid, "messages": [{"text": t} for t in texts]}

    @app.post("/api/eval/conversations/{cid}/messages")
    def eval_message(cid: str, body: Msg):
        return deliver(cid, body.text)


@app.post("/api/webhooks/ndr", dependencies=[Depends(auth)])
def webhook(body: Start):
    cid, _ = start_or_502(body.awb)
    return {"conversation_id": cid, "chat_url": f"/chat/{cid}"}


# Customer side: the unguessable conversation id is the access token.
@app.get("/chat/{cid}")
def chat_page(cid: str):
    return FileResponse(STATIC / "chat.html")


@app.get("/api/chat/{cid}")
def chat_history(cid: str):
    if not db.get_conversation(cid):
        raise HTTPException(404)
    return db.run("SELECT sender,text,ts FROM messages WHERE conversation_id=? ORDER BY id", cid)


@app.post("/api/chat/{cid}")
def chat_send(cid: str, body: Msg):
    return deliver(cid, body.text)


# Ops console
@app.get("/")
def root():
    return RedirectResponse("/console")


@app.get("/console")
def console():
    return FileResponse(STATIC / "console.html")


@app.get("/api/ops/conversations", dependencies=[Depends(auth)])
def ops_list(status: str = "", reason: str = "", q: str = ""):
    return db.run("SELECT id,awb,brand,reason,lang,status,outcome,updated FROM conversations "
                  "WHERE (?='' OR status=?) AND (?='' OR reason=?) AND (?='' OR awb LIKE ?) "
                  "ORDER BY updated DESC LIMIT 200", status, status, reason, reason, q, f"%{q}%")


@app.get("/api/ops/metrics", dependencies=[Depends(auth)])
def ops_metrics():
    return service.metrics()


@app.get("/api/ops/conversations/{cid}", dependencies=[Depends(auth)])
def ops_detail(cid: str):
    conv = db.get_conversation(cid)
    if not conv:
        raise HTTPException(404)
    messages = db.run("SELECT sender,text,ts FROM messages WHERE conversation_id=? ORDER BY id", cid)
    for m in messages:
        m["text"] = mask(m["text"])
    return {"awb": conv["awb"], "status": conv["status"], "messages": messages,
            "timeline": db.run("SELECT event,detail,ts FROM timeline WHERE awb=? ORDER BY id", conv["awb"])}


@app.post("/api/ops/conversations/{cid}/{mode}", dependencies=[Depends(auth)])
def ops_takeover(cid: str, mode: str):
    conv = db.get_conversation(cid)
    if not conv or mode not in ("takeover", "release"):
        raise HTTPException(404)
    if conv["status"] not in ("open", "human"):
        raise HTTPException(409, "conversation is closed")
    conv["status"] = "human" if mode == "takeover" else "open"
    db.save(conv)
    db.event(conv["awb"], mode)
    return {"status": conv["status"]}


@app.post("/api/ops/conversations/{cid}/messages/send", dependencies=[Depends(auth)])
def ops_send(cid: str, body: Msg):
    conv = db.get_conversation(cid)
    if not conv or conv["status"] != "human":
        raise HTTPException(409, "take over first")
    db.message(cid, "human", body.text)
    db.event(conv["awb"], "human_replied")
    return {"ok": True}
