import pytest


@pytest.fixture(autouse=True)
def no_real_groq_calls(monkeypatch):
    """Tests never use a real key from backend/.env or call the network."""
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("GROQ_MODEL", raising=False)
