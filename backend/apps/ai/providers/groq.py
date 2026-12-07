"""Groq provider."""
import os

import requests

from .base import BaseAIProvider


class GroqProvider(BaseAIProvider):
    name = "groq"
    requires_key = True

    def chat(self, messages, api_key=None, base_url=None):
        api_key = api_key or os.environ.get("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY is not configured.")

        url = (base_url or "https://api.groq.com/openai/v1") + "/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": os.environ.get("GROQ_MODEL", "openai/gpt-oss-20b"),
            "messages": messages,
            "temperature": 0.7,
        }
        resp = requests.post(url, headers=headers, json=payload, timeout=60)
        if resp.status_code != 200:
            raise RuntimeError(f"Groq error {resp.status_code}: {resp.text[:200]}")
        data = resp.json()
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError) as exc:
            raise RuntimeError(f"Unexpected Groq response: {data}") from exc
