"""OpenRouter provider."""
import os

import requests

from .base import BaseAIProvider


class OpenRouterProvider(BaseAIProvider):
    name = "openrouter"
    requires_key = True

    def chat(self, messages, api_key=None, base_url=None):
        api_key = api_key or os.environ.get("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY is not configured. Add it to config/api-keys.env (or config/api-keys.local.env) and restart the backend.")

        url = (base_url or "https://openrouter.ai/api/v1") + "/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://citypulse.local",
            "X-Title": "CityPulse",
        }
        payload = {
            "model": os.environ.get("OPENROUTER_MODEL", "openrouter/auto"),
            "messages": messages,
            "temperature": 0.7,
        }
        resp = requests.post(url, headers=headers, json=payload, timeout=60)
        if resp.status_code != 200:
            raise RuntimeError(f"OpenRouter error {resp.status_code}: {resp.text[:200]}")
        data = resp.json()
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError) as exc:
            raise RuntimeError(f"Unexpected OpenRouter response: {data}") from exc
