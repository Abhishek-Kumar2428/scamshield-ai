from pathlib import Path

import pytest

from preprocessing import defang_urls, preprocess, redact_pii

INPUTS = Path(__file__).resolve().parents[2] / "inputs"


def read_input(name: str) -> str:
    return (INPUTS / name).read_text(encoding="utf-8")


def test_email_redacted():
    assert redact_pii("write to a.b@bank-support.example now") == "write to [EMAIL REDACTED] now"


def test_upi_id_redacted():
    assert redact_pii("pay to ravi@okbank today") == "pay to [UPI ID REDACTED] today"


@pytest.mark.parametrize(
    "phone", ["+91 98765 43210", "9876543210", "98765-43210", "+91 90000 12345"]
)
def test_phone_redacted(phone):
    assert redact_pii(f"call {phone} now") == "call [PHONE REDACTED] now"


def test_aadhaar_like_number_redacted():
    assert redact_pii("id 1234 5678 9012 given") == "id [FINANCIAL DATA REDACTED] given"


def test_card_number_redacted():
    assert redact_pii("card 4111 1111 1111 1111 used") == "card [FINANCIAL DATA REDACTED] used"


def test_account_number_redacted():
    assert redact_pii("account 50100123456789 blocked") == "account [FINANCIAL DATA REDACTED] blocked"


def test_name_after_greeting_redacted():
    assert redact_pii("Hello Priya Verma, your KYC") == "Hello [NAME REDACTED], your KYC"


def test_generic_greeting_not_redacted():
    assert redact_pii("Dear Customer, your KYC") == "Dear Customer, your KYC"


def test_scam_signal_is_kept():
    text = "Pay Rs 49 fee within 2 hours or it will be returned"
    assert redact_pii(text) == text


def test_url_defanged():
    assert defang_urls("http://fake-bank.example") == "hxxp://fake-bank[.]example"
    assert defang_urls("https://a.b.example/x?y=1") == "hxxps://a[.]b[.]example/x?y=1"
    assert defang_urls("visit www.example.com now") == "visit www[.]example[.]com now"


def test_no_clickable_link_left():
    out = preprocess("go to http://bad.example/a and https://worse.example")
    assert "http://" not in out and "https://" not in out


def test_courier_sample():
    out = preprocess(read_input("courier_scam.txt"))
    assert "Rahul Sharma" not in out and "[NAME REDACTED]" in out
    assert "90000 12345" not in out and "[PHONE REDACTED]" in out
    assert "hxxp://fast-courier-track[.]example/pay" in out
    assert "redelivery fee" in out


def test_kyc_sample():
    out = preprocess(read_input("fake_kyc.txt"))
    assert "kyc.help@bank-support.example" not in out and "[EMAIL REDACTED]" in out
    assert "hxxp://bank-kyc-update[.]example/verify" in out
    assert "OTP" in out


def test_job_sample():
    out = preprocess(read_input("fake_job_offer.txt"))
    assert "fakeuser@examplebank" not in out and "[UPI ID REDACTED]" in out
    assert "registration fee" in out


def test_news_sample_unchanged():
    text = read_input("news_advisory.txt")
    assert preprocess(text) == text
