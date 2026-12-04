import re

# Order matters: longer / more specific patterns run before shorter ones.
_NAME_AFTER_TITLE = re.compile(
    r"\b((?i:dear|hi|hello|mr|mrs|ms|miss|shri|smt)\.?\s+)"
    r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})"
)
_NOT_NAMES = {
    "customer", "sir", "madam", "user", "valued", "friend",
    "applicant", "candidate", "account", "holder",
}
_EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+")
_UPI = re.compile(r"\b[\w.\-]{2,}@[A-Za-z]{2,}\b")
_CARD = re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)")  # 13 to 19 digits
_AADHAAR = re.compile(r"(?<!\d)\d{4}[ -]?\d{4}[ -]?\d{4}(?!\d)")  # 12 digits
_PHONE = re.compile(r"(?<!\d)(?:\+?91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)")
_ACCOUNT = re.compile(r"(?<!\d)\d{9,18}(?!\d)")

_URL = re.compile(r"\b(https?|ftp)://([^\s/?#]+)([^\s]*)", re.IGNORECASE)
_WWW = re.compile(r"(?<![\w/.\[])www\.[^\s/?#]+", re.IGNORECASE)
_SCHEMES = {"http": "hxxp", "https": "hxxps", "ftp": "fxp"}


def _redact_name(match: re.Match) -> str:
    first_word = match.group(2).split()[0].lower()
    if first_word in _NOT_NAMES:
        return match.group(0)
    return match.group(1) + "[NAME REDACTED]"


def redact_pii(text: str) -> str:
    """Replace personal identifiers with placeholders. Keeps the scam signal."""
    text = _NAME_AFTER_TITLE.sub(_redact_name, text)
    text = _EMAIL.sub("[EMAIL REDACTED]", text)
    text = _UPI.sub("[UPI ID REDACTED]", text)
    text = _CARD.sub("[FINANCIAL DATA REDACTED]", text)
    text = _AADHAAR.sub("[FINANCIAL DATA REDACTED]", text)
    text = _PHONE.sub("[PHONE REDACTED]", text)
    text = _ACCOUNT.sub("[FINANCIAL DATA REDACTED]", text)
    return text


def _defang_match(match: re.Match) -> str:
    scheme = _SCHEMES[match.group(1).lower()]
    host = match.group(2).replace(".", "[.]")
    return f"{scheme}://{host}{match.group(3)}"


def defang_urls(text: str) -> str:
    """Make links unclickable. Never opens or resolves any link."""
    text = _URL.sub(_defang_match, text)
    text = _WWW.sub(lambda m: m.group(0).replace(".", "[.]"), text)
    return text


def preprocess(text: str) -> str:
    """Full privacy step: redact personal data, then defang links."""
    return defang_urls(redact_pii(text))
