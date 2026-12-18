import os
import sys

import requests

DEFAULT_URL = "https://models.github.ai/inference/chat/completions"
DEFAULT_MODEL = "openai/gpt-4o-mini"


def ask_llm(system: str, user: str, max_chars: int = 12000):
    token = os.getenv("AI_TOKEN", "").strip()
    if not token or token.lower() == "none":
        print("[ai] No AI_TOKEN set: using OFFLINE mode", file=sys.stderr)
        return None
    url = os.getenv("AI_URL", DEFAULT_URL)
    model = os.getenv("AI_MODEL", DEFAULT_MODEL)
    body = {
        "model": model,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user[:max_chars]},
        ],
    }
    headers = {"Authorization": f"Bearer {token}",
               "Content-Type": "application/json"}
    try:
        r = requests.post(url, json=body, headers=headers, timeout=60)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:  # never break the pipeline because of AI
        print(f"[ai] AI call failed ({e}): using OFFLINE mode", file=sys.stderr)
        return None
