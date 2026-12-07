"""Ollama local provider — no API key required."""
import os

import requests

from .base import BaseAIProvider


class OllamaProvider(BaseAIProvider):
    name = "ollama"
    requires_key = False

    def chat(self, messages, api_key=None, base_url=None):
        base_url = base_url or os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
        model = os.environ.get("OLLAMA_MODEL", "llama3.2")

        url = base_url.rstrip("/") + "/api/chat"
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
        }
        resp = requests.post(url, json=payload, timeout=300)
        if resp.status_code != 200:
            raise RuntimeError(f"Ollama error {resp.status_code}: {resp.text[:200]}")
        data = resp.json()
        try:
            return data["message"]["content"]
        except (KeyError, TypeError) as exc:
            raise RuntimeError(f"Unexpected Ollama response: {data}") from exc
