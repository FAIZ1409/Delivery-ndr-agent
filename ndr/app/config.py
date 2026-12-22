import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

TMS_BASE_URL = os.getenv("TMS_BASE_URL", "http://localhost:9000")
TMS_API_KEY = os.getenv("TMS_API_KEY", "")
TMS_RPM = int(os.getenv("TMS_RPM", "30"))
DB_PATH = os.getenv("DB_PATH", str(ROOT / "ndr.db"))
ENABLE_EVAL_HOOKS = os.getenv("ENABLE_EVAL_HOOKS", "false").lower() == "true"
CONSOLE_TOKEN = os.getenv("CONSOLE_TOKEN", "")
REMINDER_MINUTES = float(os.getenv("REMINDER_MINUTES", "60"))
POLL_SECONDS = int(os.getenv("POLL_SECONDS", "0"))  # 0 = polling off
LLM_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "claude-haiku-5-5")
MSG_COST_INR = float(os.getenv("MSG_COST_INR", "0.35"))
LLM_COST_INR = float(os.getenv("LLM_COST_INR", "0.05"))  # per call, set from your price sheet


def brand_config(brand: str) -> dict:
    data = json.loads((ROOT / "config" / "brands.json").read_text(encoding="utf-8"))
    return {**data["default"], **data.get(brand or "", {})}
