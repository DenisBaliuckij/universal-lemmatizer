"""Pluggable neural backend (OpenAI-compatible chat completions).

Points at any OpenAI-compatible endpoint. Pointing it at a local/on-prem GPU model keeps
text on your own network (nothing is sent to a third party). Entirely optional: when no endpoint is configured
or the call fails, `complete` returns None and every neural path degrades gracefully
to its interpretable counterpart (the pipeline never 500s for lack of a model).
"""
from __future__ import annotations

import json

import requests


class LLMClient:
    def __init__(self, cfg) -> None:
        self.cfg = cfg

    @property
    def available(self) -> bool:
        return bool(self.cfg.llm_url)

    def complete(self, system: str, user: str, *, want_json: bool = False,
                 max_tokens: int | None = None) -> str | None:
        if not self.available:
            return None
        headers = {"Content-Type": "application/json"}
        if self.cfg.llm_api_key:
            headers["Authorization"] = f"Bearer {self.cfg.llm_api_key}"
        body = {
            "model": self.cfg.llm_model,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
            "temperature": 0,
            "stream": False,
        }
        tok = max_tokens if max_tokens is not None else self.cfg.llm_max_tokens
        if tok:
            body["max_tokens"] = tok           # bound latency/output (num_predict)
        if want_json:
            body["response_format"] = {"type": "json_object"}
        try:
            r = requests.post(f"{self.cfg.llm_url.rstrip('/')}/chat/completions",
                              headers=headers, json=body, timeout=self.cfg.llm_timeout)
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
        except Exception:  # noqa: BLE001 — any failure => "no answer", caller degrades
            return None

    def complete_json(self, system: str, user: str, *, max_tokens: int | None = None) -> dict | None:
        raw = self.complete(system, user, want_json=True, max_tokens=max_tokens)
        if not raw:
            return None
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            # tolerate models that wrap JSON in prose / fences
            import re
            m = re.search(r"\{.*\}", raw, re.DOTALL)
            if m:
                try:
                    return json.loads(m.group(0))
                except json.JSONDecodeError:
                    return None
            return None
