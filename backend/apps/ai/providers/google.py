"""Google AI Studio (Gemini) provider."""
import os

import requests

from .base import BaseAIProvider


class GoogleAIProvider(BaseAIProvider):
    name = "google"
    requires_key = True

    def chat(self, messages, api_key=None, base_url=None):
        api_key = api_key or os.environ.get("GOOGLE_AI_STUDIO_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_AI_STUDIO_API_KEY is not configured. Add it to config/api-keys.env (or config/api-keys.local.env) and restart the backend.")

        # Convert to Gemini format: system + user/assistant turns
        contents = []
        system_instruction = None
        for m in messages:
            if m["role"] == "system":
                system_instruction = m["content"]
            else:
                role = "model" if m["role"] == "assistant" else "user"
                contents.append({"role": role, "parts": [{"text": m["content"]}]})

        model = os.environ.get("GOOGLE_AI_MODEL", "gemini-1.5-flash")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        headers = {"Content-Type": "application/json", "X-goog-api-key": api_key}
        payload = {"contents": contents}
        if system_instruction:
            payload["system_instruction"] = {"parts": [{"text": system_instruction}]}

        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        if resp.status_code != 200:
            raise RuntimeError(f"Google AI error {resp.status_code}: {resp.text[:200]}")
        data = resp.json()
        try:
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError) as exc:
            raise RuntimeError(f"Unexpected Google AI response: {data}") from exc
