from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any, Dict

import requests


@dataclass
class LlmResponse:
    content: str
    used_llm: bool
    error: str = ""


class LlmProvider:
    def complete(self, system: str, user: str) -> LlmResponse:
        raise NotImplementedError


class NullLlmProvider(LlmProvider):
    def complete(self, system: str, user: str) -> LlmResponse:
        return LlmResponse("", used_llm=False, error="LLM not configured")


class OpenAiChatProvider(LlmProvider):
    def __init__(self, api_key: str, model: str = "gpt-4o-mini", base_url: str | None = None):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url or "https://api.openai.com/v1/chat/completions"

    def complete(self, system: str, user: str) -> LlmResponse:
        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.1,
        }
        try:
            response = requests.post(
                self.base_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                data=json.dumps(payload),
                timeout=30,
            )
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            return LlmResponse(content=content, used_llm=True)
        except Exception as exc:
            return LlmResponse(content="", used_llm=False, error=str(exc))


def build_llm_provider() -> LlmProvider:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
    base_url = os.getenv("OPENAI_BASE_URL", "").strip() or None
    if not api_key:
        return NullLlmProvider()
    return OpenAiChatProvider(api_key=api_key, model=model, base_url=base_url)
