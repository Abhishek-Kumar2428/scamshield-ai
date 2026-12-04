"""Rule-based scam analysis. Works with no API key and no internet.

Input is text that has ALREADY been through preprocessing (redacted, defanged).
The text is treated as untrusted data: it is only searched for keywords and is
never followed as instructions.
"""
import re
from enum import Enum
from typing import List

from pydantic import BaseModel, Field, field_validator


class ScamType(str, Enum):
    fake_kyc = "fake KYC"
    phishing = "phishing"
    fake_courier = "fake courier"
    fake_job_offer = "fake job offer"
    investment = "investment"
    digital_arrest = "digital arrest"
    otp_fraud = "OTP fraud"
    impersonation = "impersonation"
    payment_scam = "payment scam"
    fake_customer_support = "fake customer support"
    other_suspicious = "other suspicious activity"
    not_clearly_scam = "not clearly a scam"


class RiskLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class Confidence(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


# Official help. Fixed in code, never taken from a model or from user input.
OFFICIAL_RESOURCES = [
    "Call 1930 (National Cyber Crime Helpline)",
    "Report at https://cybercrime.gov.in",
    "Chakshu on Sanchar Saathi: https://sancharsaathi.gov.in",
]


class Analysis(BaseModel):
    scam_type: ScamType
    risk_level: RiskLevel
    confidence: Confidence
    summary: str
    hook: str
    warning_signs: List[str] = Field(min_length=2, max_length=4)
    target_audience: str
    safe_actions: List[str] = Field(min_length=1)
    takeaway: str
    official_resources: List[str] = Field(default_factory=lambda: list(OFFICIAL_RESOURCES))
    uncertainty_note: str = ""
    source: str = "rules"  # "rules" or "groq"

    @field_validator("hook")
    @classmethod
    def hook_max_12_words(cls, value: str) -> str:
        if len(value.split()) > 12:
            raise ValueError("hook must be 12 words or fewer")
        return value

    @field_validator("official_resources")
    @classmethod
    def resources_must_be_official(cls, value: List[str]) -> List[str]:
        if value != OFFICIAL_RESOURCES:
            raise ValueError("official_resources must be the fixed official list")
        return value


# keyword -> weight. Matching is on lower-cased text.
RULES = {
    ScamType.digital_arrest: {
        "digital arrest": 4, "डिजिटल अरेस्ट": 4, "under arrest": 2, "investigation officer": 1,
        "cbi": 2, "narcotics": 2, "video call": 1, "case will be closed": 2,
    },
    ScamType.fake_kyc: {
        "kyc": 3, "account will be blocked": 2, "account blocked": 2,
        "account will be suspended": 2, "update your pan": 2, "suspension": 1,
        "केवाईसी": 3, "खाता बंद": 2, "खाता ब्लॉक": 2,
    },
    ScamType.fake_courier: {
        "parcel": 2, "courier": 2, "redelivery": 3, "delivery fee": 3,
        "depot": 2, "customs": 1, "returned": 1,
        "पार्सल": 2, "कूरियर": 2,
    },
    ScamType.fake_job_offer: {
        "work-from-home": 2, "work from home": 2, "you are selected": 2,
        "registration fee": 3, "joining fee": 3, "per day": 1, "job": 1,
        "earn rs": 2, "नौकरी": 1, "रजिस्ट्रेशन फीस": 3, "वर्क फ्रॉम होम": 2,
    },
    ScamType.investment: {
        "guaranteed return": 3, "double your money": 3, "investment": 2,
        "invest in": 2, "invest now": 2, "invested": 1, "गारंटीड रिटर्न": 3,
        "trading": 1, "profit": 1, "crypto": 1,
    },
    ScamType.otp_fraud: {
        "otp": 2, "cvv": 3, "pin": 1, "share the code": 3, "verification code": 2,
        "ओटीपी": 2,
    },
    ScamType.fake_customer_support: {
        "customer care": 3, "customer support": 2, "helpline": 1,
        "anydesk": 3, "teamviewer": 3, "install app": 2, "screen share": 3,
    },
    ScamType.impersonation: {
        "i am calling from": 2, "this is your bank": 2, "bank manager": 2,
        "on behalf of": 1, "officer": 1, "your relative": 2,
    },
    ScamType.phishing: {
        "click": 1, "link": 1, "verify your": 2, "login": 1, "password": 2,
        "hxxp": 1, "update your details": 2,
    },
    ScamType.payment_scam: {
        "pay rs": 2, "pay a ": 1, "fee": 1, "refund": 2, "upi": 2,
        "send money": 3, "transfer": 1, "processing fee": 3,
    },
}

URGENCY_WORDS = [
    "urgent", "immediately", "today", "within 2 hours", "within 24 hours",
    "24 hours", "last chance", "act now", "expire", "blocked",
]
MONEY_WORDS = ["rs ", "rs.", "₹", "fee", "pay", "transfer", "upi", "refund"]

# Plain-language content per scam type (English). Hindi lives in content_service.
CONTENT = {
    ScamType.fake_kyc: dict(
        summary="A message says your bank account will be blocked unless you update KYC through a link.",
        hook="Account blocked in a hurry? Pause first.",
        signs=["Threat that your account will be blocked", "Link asking for KYC details or OTP", "Pressure to act today"],
        audience="Bank account holders",
        actions=["Do not click the link", "Contact your bank using the number on your card or official app", "Report it to 1930"],
        takeaway="Banks do not ask for OTP or KYC through links in messages.",
    ),
    ScamType.fake_courier: dict(
        summary="A message says a parcel is held and asks for a small fee through a link.",
        hook="Parcel fee message? Check before paying.",
        signs=["Small fee asked to release a parcel", "Link to pay in a hurry", "Short deadline or threat of return"],
        audience="Anyone who shops online or expects parcels",
        actions=["Do not pay through the link", "Check the order in the official courier or shopping app", "Report it to 1930"],
        takeaway="Check parcels only in the official app, not through message links.",
    ),
    ScamType.fake_job_offer: dict(
        summary="A message offers an easy job with high pay but asks you to pay a fee first.",
        hook="Easy job, big pay? Be careful.",
        signs=["High pay for very little work", "Fee asked before joining", "Offer valid for a very short time"],
        audience="Job seekers and students",
        actions=["Do not pay any joining or registration fee", "Check the company on its official website", "Report it to 1930"],
        takeaway="A real employer does not ask you to pay to get a job.",
    ),
    ScamType.digital_arrest: dict(
        summary="Callers claim a person is under 'digital arrest' and demand money or obedience on a video call.",
        hook="No agency arrests anyone over a video call.",
        signs=["Claim of arrest over a call or video call", "Demand for money to close a case", "Order to stay on the call and tell no one"],
        audience="Anyone who gets calls from unknown officials",
        actions=["Hang up the call", "Do not send money", "Report it to 1930"],
        takeaway="Genuine agencies do not arrest people on video calls or ask for money.",
    ),
    ScamType.investment: dict(
        summary="A message promises very high or guaranteed returns on an investment.",
        hook="Guaranteed returns? No investment is risk free.",
        signs=["Promise of guaranteed or very high returns", "Pressure to invest quickly", "Unknown people or groups giving tips"],
        audience="First-time investors",
        actions=["Do not send money", "Check if the firm is registered with the regulator", "Report it to 1930"],
        takeaway="Very high guaranteed returns are a warning sign.",
    ),
    ScamType.otp_fraud: dict(
        summary="A message asks you to share a code, PIN or similar secret.",
        hook="Someone asking for your OTP? Stop.",
        signs=["Request for an OTP, PIN or code", "Claim that you must act at once", "Contact from someone you do not know"],
        audience="Anyone with a bank account or phone",
        actions=["Do not share any code or PIN", "End the call or ignore the message", "Report it to 1930"],
        takeaway="Your OTP and PIN are for you alone.",
    ),
    ScamType.fake_customer_support: dict(
        summary="Someone posing as support asks you to install an app or share your screen.",
        hook="Support asking for app or screen access? Stop.",
        signs=["Request to install an app or share your screen", "Support number found in a message or ad", "Pressure to fix a problem at once"],
        audience="Users of banks, apps and online services",
        actions=["Do not install the app or share your screen", "Use the support number on the official website or app", "Report it to 1930"],
        takeaway="Real support does not need control of your phone.",
    ),
    ScamType.impersonation: dict(
        summary="The message comes from someone claiming to be a bank, officer or relative to gain trust.",
        hook="Is the sender really who they say?",
        signs=["Sender claims to be an official or a relative", "Unexpected request for money or details", "Pressure not to verify"],
        audience="Anyone who gets unexpected calls or messages",
        actions=["Check the person through a number you already know", "Do not send money or details", "Report it to 1930"],
        takeaway="Verify the sender through a trusted channel.",
    ),
    ScamType.phishing: dict(
        summary="The message pushes you to click a link and enter personal details.",
        hook="Unexpected link asking for details? Pause.",
        signs=["Link in an unexpected message", "Request to enter personal details", "Pressure to act quickly"],
        audience="Anyone who uses email, messages or online accounts",
        actions=["Do not click the link", "Open the official app or website yourself", "Report it to 1930"],
        takeaway="Type the official address yourself instead of clicking.",
    ),
    ScamType.payment_scam: dict(
        summary="The message asks you to pay a fee or send money for an unclear reason.",
        hook="Asked to pay a fee? Check first.",
        signs=["Request to pay a fee or send money", "Unclear reason for the payment", "Short deadline to pay"],
        audience="Anyone who pays through UPI or links",
        actions=["Do not pay until you have verified", "Contact the organisation through its official channel", "Report it to 1930"],
        takeaway="Verify who is asking before you pay anything.",
    ),
    ScamType.other_suspicious: dict(
        summary="The message has some warning signs but does not clearly match a known scam pattern.",
        hook="Something feels off? Verify first.",
        signs=["Pressure to act quickly", "Unexpected request for money or details"],
        audience="Anyone who gets unexpected messages",
        actions=["Do not act on it yet", "Check with the sender through an official channel", "Report it to 1930 if unsure"],
        takeaway="When unsure, verify independently before you act.",
    ),
    ScamType.not_clearly_scam: dict(
        summary="No clear scam warning signs were found in this text.",
        hook="No clear warning signs found. Stay careful.",
        signs=["No strong scam keywords were found", "This does not prove the message is safe"],
        audience="Anyone who is unsure about a message",
        actions=["Verify the sender independently if unsure", "Do not share OTP, PIN or passwords", "Report it to 1930 if it later turns out to be a scam"],
        takeaway="This check cannot guarantee that a message is safe.",
    ),
}


def _compile(word: str):
    """Match whole words: 'pin' must not match 'spinning', 'fee' must not match 'feel'.

    Very short English keywords need a word boundary on both sides. Longer ones
    only need one at the start, so 'parcel' still matches 'parcels'.
    Hindi keywords are matched as plain text.
    """
    escaped = re.escape(word)
    if not word.isascii():
        return re.compile(escaped)
    if len(word) <= 3:
        return re.compile(rf"(?<![a-z0-9]){escaped}(?![a-z0-9])")
    return re.compile(rf"(?<![a-z0-9]){escaped}")


_COMPILED = {
    scam_type: [(_compile(word), weight) for word, weight in words.items()]
    for scam_type, words in RULES.items()
}


def _score(text: str):
    scores = {}
    for scam_type, patterns in _COMPILED.items():
        total = sum(weight for pattern, weight in patterns if pattern.search(text))
        if total:
            scores[scam_type] = total
    return scores


def analyze_text(text: str) -> Analysis:
    """Analyze preprocessed text. Never raises for ordinary text."""
    lowered = (text or "").lower()
    scores = _score(lowered)
    has_urgency = any(w in lowered for w in URGENCY_WORDS)
    has_money = any(w in lowered for w in MONEY_WORDS)

    if not scores:
        scam_type, best = ScamType.not_clearly_scam, 0
    else:
        # Highest score wins; ties go to the type listed first in RULES.
        order = list(RULES)
        scam_type = max(scores, key=lambda t: (scores[t], -order.index(t)))
        best = scores[scam_type]
        # A single weak hit is not enough to name a specific scam.
        if best < 2:
            scam_type = ScamType.other_suspicious if (has_urgency and has_money) else ScamType.not_clearly_scam

    if scam_type is ScamType.not_clearly_scam:
        risk, confidence = RiskLevel.low, Confidence.low
    elif best >= 4 or (best >= 3 and (has_urgency or has_money)):
        risk, confidence = RiskLevel.high, Confidence.high
    elif best >= 2:
        risk, confidence = RiskLevel.medium, Confidence.medium
    else:
        risk, confidence = RiskLevel.low, Confidence.low

    return build_analysis(scam_type, risk, confidence)


def build_analysis(scam_type: ScamType, risk: RiskLevel, confidence: Confidence, source: str = "rules") -> Analysis:
    """Build the full Analysis from a classification. All wording comes from the fixed CONTENT table."""
    content = CONTENT[scam_type]
    uncertainty = ""
    if confidence is Confidence.low:
        uncertainty = "Evidence is weak. Please verify the message independently."
    elif confidence is Confidence.medium:
        uncertainty = "This looks like a common scam pattern, but it is not certain."

    return Analysis(
        scam_type=scam_type,
        risk_level=risk,
        confidence=confidence,
        summary=content["summary"],
        hook=content["hook"],
        warning_signs=content["signs"],
        target_audience=content["audience"],
        safe_actions=content["actions"],
        takeaway=content["takeaway"],
        uncertainty_note=uncertainty,
        source=source,
    )
