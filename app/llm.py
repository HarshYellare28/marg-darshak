from __future__ import annotations

import requests

from sarvamai import SarvamAI

from .config import (
    LLM_API_KEY,
    LLM_API_URL,
    LLM_MODEL,
    LLM_PROVIDER,
    LLM_TEMPERATURE,
    SARVAM_API_KEY,
    SARVAM_LLM_MODEL,
)


def _chat_sarvam(messages: list[dict]) -> str:
    if not SARVAM_API_KEY:
        raise RuntimeError("SARVAM_API_KEY is not configured.")
    client = SarvamAI(api_subscription_key=SARVAM_API_KEY)
    response = client.chat.completions(
        messages=messages,
        model=SARVAM_LLM_MODEL,
        temperature=LLM_TEMPERATURE,
        wiki_grounding=False,
    )
    try:
        return response.choices[0].message.content
    except (AttributeError, IndexError) as exc:
        raise RuntimeError("Unexpected Sarvam LLM response shape.") from exc


def _chat_openai_compatible(messages: list[dict]) -> str:
    if not LLM_API_URL:
        raise RuntimeError("LLM_API_URL is not configured.")

    headers = {"Content-Type": "application/json"}
    if LLM_API_KEY:
        headers["Authorization"] = f"Bearer {LLM_API_KEY}"

    payload = {
        "model": LLM_MODEL,
        "messages": messages,
        "temperature": LLM_TEMPERATURE,
    }
    response = requests.post(LLM_API_URL, json=payload, headers=headers, timeout=60)
    response.raise_for_status()
    data = response.json()

    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError(f"Unexpected LLM response shape: {data}") from exc


def chat(messages: list[dict]) -> str:
    if LLM_PROVIDER.lower() == "sarvam":
        return _chat_sarvam(messages)
    return _chat_openai_compatible(messages)
