"""OpenAI / vLLM / MaaS / DeepSeek HTTP inference engine for `ccfa_baselines`.

Allows running all 6 main evaluation methods (`native_no_rag`, `v3_fusion`, `optitree`,
`reloop`, `sacopt`, `autoformulator`) plus `orlm_copt` (official `coptpy` SFT prompt mode
for `CardinalOperations/ORLM-LLaMA-3-8B`) against any standard `vllm serve` endpoint
(`http://127.0.0.1:8000/v1`) or OpenAI-compatible API without requiring SenseCore AFS paths.
"""
from __future__ import annotations

from dataclasses import dataclass
import http.client
import json
import os
import random
import re
import threading
import time
from urllib import error, request

from .common import DEFAULT_ANS_MAX_TOKENS, LOW_THINK_MAX_TOKENS, WAIT_EVT

_THINK_BLOCK_RE = re.compile(r"<think>(.*?)</think>", re.DOTALL | re.IGNORECASE)


@dataclass
class HTTPInferResult:
    raw_content: str = ""
    reasoning_text: str = ""
    in_tokens: int = 0
    out_tokens: int = 0
    reasoning_tokens: int = 0
    finish_reason: str = "stop"


def is_native_thinking_model(model_name: str) -> bool:
    low = (model_name or "").lower()
    return any(k in low for k in ("qwen3", "deepseek-r1", "deepseek-v4", "qwq", "phi-4-reasoning"))


def strip_thinking_trace(text: str) -> tuple[str, str]:
    if not text:
        return "", ""
    reasons: list[str] = []
    for m in _THINK_BLOCK_RE.finditer(text):
        reasons.append(m.group(1).strip())
    cleaned = _THINK_BLOCK_RE.sub("", text).strip()
    if "</think>" in cleaned:
        before, after = cleaned.split("</think>", 1)
        reasons.append(re.sub(r"^\s*<think>\s*", "", before, flags=re.IGNORECASE).strip())
        cleaned = after.strip()
    return cleaned, "\n".join(x for x in reasons if x)


class HTTPBaselineEngine:
    """Thread-safe OpenAI-compatible chat engine matching `VllmFreeformQwen3Engine.submit`."""

    def __init__(
        self,
        *,
        provider_kind: str = "vllm",
        base_url: str | None = None,
        api_key: str | None = None,
        model_name: str = "Qwen/Qwen3-8B",
        max_concurrency: int = 32,
        request_timeout: int = 600,
    ):
        self.provider_kind = provider_kind
        self.model_name = model_name
        self.request_timeout = request_timeout
        self._slots = threading.BoundedSemaphore(max(1, int(max_concurrency)))

        if provider_kind == "deepseek":
            url = base_url or "https://api.deepseek.com/chat/completions"
            key = api_key or os.environ.get("DEEPSEEK_API_KEY") or ""
        elif provider_kind == "maas":
            url = base_url or "https://api.modelarts-maas.com/v2/chat/completions"
            key = api_key or os.environ.get("MAAS_API_KEY") or ""
        else:
            raw = (
                base_url
                or os.environ.get("VLLM_BASE_URL" if provider_kind == "vllm" else "OPENAI_BASE_URL")
                or os.environ.get("OPENAI_BASE_URL")
                or ("http://127.0.0.1:8000/v1" if provider_kind == "vllm" else "https://api.openai.com/v1")
            ).strip().rstrip("/")
            if raw.endswith("/v1"):
                raw += "/chat/completions"
            elif not raw.endswith("/chat/completions"):
                raw += "/v1/chat/completions"
            url = raw
            key = (
                api_key
                or os.environ.get("VLLM_API_KEY" if provider_kind == "vllm" else "OPENAI_API_KEY")
                or os.environ.get("OPENAI_API_KEY")
                or ("EMPTY" if provider_kind == "vllm" else "")
            )
        if not key:
            raise ValueError(f"Missing API key for provider {provider_kind}")
        self.url = url
        self.api_key = key.strip()
        self.is_qwen3 = "qwen3" in model_name.lower()

    def _merge_system_into_user(self, messages: list[dict]) -> list[dict]:
        if len(messages) >= 2 and messages[0].get("role") == "system":
            sys_txt = messages[0].get("content", "").strip()
            rest = [dict(m) for m in messages[1:]]
            if rest and rest[0].get("role") == "user":
                rest[0]["content"] = (sys_txt + "\n\n" + rest[0].get("content", "")).strip()
                return rest
        return [dict(m) for m in messages]

    def _post_json(self, payload: dict) -> dict:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        req = request.Request(self.url, data=body, headers=headers)
        with self._slots:
            with request.urlopen(req, timeout=self.request_timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
        return json.loads(raw)

    def submit(
        self,
        messages: list[dict],
        *,
        enable_thinking: bool,
        max_ans_tokens: int = DEFAULT_ANS_MAX_TOKENS,
        temperature: float | None = None,
        top_p: float | None = None,
        repetition_penalty: float | None = None,
    ) -> HTTPInferResult:
        if not enable_thinking:
            temp = 0.70 if temperature is None else float(temperature)
            tp = 0.80 if top_p is None else float(top_p)
            max_toks = int(max_ans_tokens)
        else:
            temp = 0.60 if temperature is None else float(temperature)
            tp = 0.95 if top_p is None else float(top_p)
            max_toks = int(max_ans_tokens) + LOW_THINK_MAX_TOKENS

        env_cap = os.environ.get("VLLM_MAX_TOKENS")
        if env_cap and env_cap.isdigit():
            max_toks = min(max_toks, int(env_cap))

        base_payload: dict = {
            "model": self.model_name,
            "messages": [{"role": m["role"], "content": m["content"]} for m in messages],
            "max_tokens": max_toks,
            "temperature": temp,
            "top_p": tp,
            "stream": False,
        }
        if self.provider_kind in ("maas", "deepseek"):
            base_payload["thinking"] = {"type": "enabled" if enable_thinking else "disabled"}
            if enable_thinking:
                base_payload["reasoning_effort"] = "low"
        elif self.provider_kind == "vllm" and self.is_qwen3:
            base_payload["chat_template_kwargs"] = {"enable_thinking": bool(enable_thinking)}

        payload = dict(base_payload)
        last_err: str = "unknown"
        for attempt in range(7):
            try:
                data = self._post_json(payload)
                choice = (data.get("choices") or [{}])[0]
                msg = choice.get("message") or {}
                raw_txt = str(msg.get("content") or "")
                api_reason = str(msg.get("reasoning_content") or "")
                clean_txt, inline_reason = strip_thinking_trace(raw_txt)
                reason_full = (api_reason + "\n" + inline_reason).strip()

                usage = data.get("usage") or {}
                in_toks = int(usage.get("prompt_tokens") or 0)
                out_toks = int(usage.get("completion_tokens") or 0)
                r_toks = int((usage.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0)
                if r_toks == 0 and reason_full:
                    r_toks = max(1, len(reason_full) // 4)

                return HTTPInferResult(
                    raw_content=clean_txt,
                    reasoning_text=reason_full,
                    in_tokens=in_toks,
                    out_tokens=out_toks,
                    reasoning_tokens=0 if not enable_thinking else r_toks,
                    finish_reason=str(choice.get("finish_reason") or "stop"),
                )
            except error.HTTPError as exc:
                err_body = ""
                try:
                    err_body = exc.read().decode("utf-8", errors="replace")[:600]
                except Exception:
                    pass
                exc.close()
                last_err = f"HTTP_{exc.code}: {err_body}"
                if exc.code == 400:
                    low_err = err_body.lower()
                    # Automatically adapt to smaller context windows (e.g. 8192 on ORLM-LLaMA-3-8B) or chat templates
                    if "chat_template_kwargs" in payload and ("chat_template" in low_err or "extra" in low_err or "unexpected" in low_err):
                        payload.pop("chat_template_kwargs", None)
                        continue
                    if "system" in low_err or "role" in low_err or "alternat" in low_err:
                        payload["messages"] = self._merge_system_into_user(payload["messages"])
                        continue
                    if any(k in low_err for k in ("max_tokens", "context length", "maximum context", "input_tokens", "too large")):
                        m_ctx = re.search(r"maximum context length is (\d+).*?(\d+) input tokens", err_body, re.I | re.S)
                        if m_ctx:
                            avail = max(256, int(m_ctx.group(1)) - int(m_ctx.group(2)) - 64)
                            payload["max_tokens"] = avail
                        elif payload.get("max_tokens", 0) and int(payload["max_tokens"]) > 1024:
                            payload["max_tokens"] = max(512, int(payload["max_tokens"]) // 2)
                        else:
                            payload.pop("max_tokens", None)
                        continue
                if exc.code in (401, 403):
                    raise RuntimeError(last_err) from None
            except (
                error.URLError,
                TimeoutError,
                ConnectionError,
                http.client.HTTPException,
                json.JSONDecodeError,
            ) as exc:
                last_err = f"{type(exc).__name__}: {exc}"

            if attempt < 6:
                WAIT_EVT.wait(min(30.0, (1.6 ** attempt) + random.random()))

        raise RuntimeError(f"HTTPBaselineEngine failed after retries: {last_err}")
