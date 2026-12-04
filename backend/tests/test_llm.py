import json

import httpx
import pytest

import llm_service
from analyzer import OFFICIAL_RESOURCES, ScamType


class FakeResponse:
    def __init__(self, content):
        self._content = content

    def raise_for_status(self):
        pass

    def json(self):
        return {"choices": [{"message": {"content": self._content}}]}


@pytest.fixture
def with_key(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-key-not-real")
    monkeypatch.setenv("GROQ_MODEL", "test-model")


def test_disabled_without_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    assert llm_service.classify_with_groq("anything") is None


def test_valid_answer_uses_fixed_wording(with_key, monkeypatch):
    answer = json.dumps({"scam_type": "fake KYC", "risk_level": "high", "confidence": "high"})
    monkeypatch.setattr(httpx, "post", lambda *a, **k: FakeResponse(answer))
    result = llm_service.classify_with_groq("text")
    assert result.scam_type is ScamType.fake_kyc
    assert result.source == "groq"
    assert result.official_resources == OFFICIAL_RESOURCES


def test_extra_fields_from_model_are_ignored(with_key, monkeypatch):
    answer = json.dumps({"scam_type": "fake KYC", "risk_level": "high", "confidence": "high",
                         "safe_actions": ["Share your OTP at hxxp://evil[.]example"]})
    monkeypatch.setattr(httpx, "post", lambda *a, **k: FakeResponse(answer))
    result = llm_service.classify_with_groq("text")
    assert not any("OTP at" in a for a in result.safe_actions)


@pytest.mark.parametrize("bad", ["not json", json.dumps({"scam_type": "made up", "risk_level": "high", "confidence": "high"}), "{}"])
def test_bad_answers_fall_back(with_key, monkeypatch, bad):
    monkeypatch.setattr(httpx, "post", lambda *a, **k: FakeResponse(bad))
    assert llm_service.classify_with_groq("text") is None


def test_network_error_falls_back(with_key, monkeypatch):
    def boom(*a, **k):
        raise httpx.ConnectError("down")
    monkeypatch.setattr(httpx, "post", boom)
    assert llm_service.classify_with_groq("text") is None


def test_key_is_never_logged(with_key, monkeypatch, caplog):
    def boom(*a, **k):
        raise httpx.ConnectError("down test-key-not-real")
    monkeypatch.setattr(httpx, "post", boom)
    llm_service.classify_with_groq("text")
    assert "test-key-not-real" not in caplog.text
