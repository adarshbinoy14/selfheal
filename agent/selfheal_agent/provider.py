"""LLM providers: system and user text in, reply text out."""

import json
import os
import urllib.error
import urllib.request
from typing import Protocol

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-oss-20b"


class ProviderError(RuntimeError):
    """The model call failed. No retry in v0.2."""


class Provider(Protocol):
    def complete(self, system: str, user: str) -> str: ...


class FakeProvider:
    """Returns canned replies in order and records what it was asked."""

    def __init__(self, *replies: str) -> None:
        self._replies = list(replies)
        self.calls: list[tuple[str, str]] = []

    def complete(self, system: str, user: str) -> str:
        self.calls.append((system, user))
        return self._replies.pop(0)


class GroqProvider:
    def __init__(self, timeout: float = 20.0) -> None:
        self._key = os.environ.get("GROQ_API_KEY", "")
        if not self._key:
            raise ProviderError("GROQ_API_KEY is not set")
        self.model = os.environ.get("SELFHEAL_MODEL", DEFAULT_MODEL)
        self._timeout = timeout

    def complete(self, system: str, user: str) -> str:
        body = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "response_format": {"type": "json_object"},
        }
        request = urllib.request.Request(
            GROQ_URL,
            data=json.dumps(body).encode(),
            headers={
                "Authorization": f"Bearer {self._key}",
                "Content-Type": "application/json",
                "User-Agent": "selfheal-agent",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=self._timeout) as response:
                data = json.load(response)
            return data["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as err:
            raise ProviderError(f"Groq returned HTTP {err.code}") from err
        except (OSError, ValueError, KeyError, IndexError) as err:
            raise ProviderError(f"Groq call failed: {type(err).__name__}") from err
