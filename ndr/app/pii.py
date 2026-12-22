import logging
import re

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
_PHONE = re.compile(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)")
_PIN = re.compile(r"(?<!\d)[1-9]\d{2}\s?\d{3}(?!\d)")
_LONGNUM = re.compile(r"\d{9,}")
_ADDR = re.compile(
    r"(?i)\b(?:flat|door|house|plot|no\.?|h\.no)\s*[\w/-]*\d[^.;\n]*"
    r"|[^,.;\n]*\b(?:street|road|nagar|colony|lane|apartment|layout|sector)\b[^.;\n]*"
)


def mask(text: str, names=()) -> str:
    text = _EMAIL.sub("[EMAIL]", text or "")
    text = _PHONE.sub("[PHONE]", text)
    text = _ADDR.sub("[ADDRESS]", text)
    text = _PIN.sub("[PINCODE]", text)
    text = _LONGNUM.sub("[NUMBER]", text)
    for name in names:
        for part in (name or "").split():
            if len(part) > 2:
                text = re.sub(re.escape(part), "[NAME]", text, flags=re.I)
    return text


class MaskFilter(logging.Filter):
    def filter(self, record):
        record.msg, record.args = mask(record.getMessage()), ()
        return True


def get_logger(name: str) -> logging.Logger:
    log = logging.getLogger(name)
    if not log.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s %(name)s %(levelname)s %(message)s"))
        handler.addFilter(MaskFilter())
        log.addHandler(handler)
        log.setLevel(logging.INFO)
        log.propagate = False
    return log
