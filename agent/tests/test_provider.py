import pytest

from selfheal_agent.provider import FakeProvider, GroqProvider, ProviderError


def test_fake_provider_returns_reply_and_records_call():
    fake = FakeProvider("hello")
    assert fake.complete("sys", "usr") == "hello"
    assert fake.calls == [("sys", "usr")]


def test_groq_provider_needs_a_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    with pytest.raises(ProviderError):
        GroqProvider()
