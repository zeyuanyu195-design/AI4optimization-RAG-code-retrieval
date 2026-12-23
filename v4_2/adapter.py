"""API transport (DeepSeek official or Huawei MaaS) and isolated V3 sandbox evaluator for V4.2."""
from __future__ import annotations

import hashlib
import http.client
import json
import math
import os
from pathlib import Path
import random
import re
import sys
import threading
import time
from urllib import error, request
import uuid


def _v3_modules():
    from v3_miplib_high import runtime

    previous = sys.modules.get("runtime")
    sys.modules["runtime"] = runtime
    try:
        from v3_miplib_high import api_transport, code_eval
    finally:
        if previous is None:
            sys.modules.pop("runtime", None)
        else:
            sys.modules["runtime"] = previous
    if code_eval.rt is not runtime or api_transport.rt is not runtime:
        raise ImportError("V3 modules were loaded with a different runtime")
    return runtime, api_transport, code_eval


_rt, _transport, _evaluator = _v3_modules()
_locks = [threading.Lock() for _ in range(4096)]
_log_lock = threading.Lock()
_THINK_RE = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)
_PY_BLOCK_RE = re.compile(r"```(?:python)?\s*(def\s+(?:build_model|audit_model|audit_pair)\s*\(.*?)```", re.DOTALL)
_STRICT_PROMPT_SPAN_RE = re.compile(
    r"Allowed builtins: range \(at most 20000 entries per call\).*?"
    r"Standard model construction should need only list/dict comprehensions and for loops\.",
    re.DOTALL,
)
_RELAXED_PROMPT_REPLACEMENT = (
    "Standard Python 3 syntax (loops, comprehensions, helper functions, set/dict/list/string methods "
    "such as set.add() or .sort(), and pure-computation standard modules such as math, collections, "
    "itertools, re) is supported inside the isolated sandbox. Use only the provided read_csv, "
    "read_csv_rows, read_json, and parse_literal helpers for declared input files (no direct file, "
    "OS, or network access)."
)


def _parse_flexible_json(raw_text: str) -> dict:
    s = (raw_text or "").strip()
    try:
        out = _rt.parse_response(s)
        if isinstance(out, dict):
            return out
    except Exception:
        pass
    s = _THINK_RE.sub("", s).strip()
    if "</think>" in s:
        s = s.split("</think>", 1)[1].strip()
    try:
        out = _rt.parse_response(s)
        if isinstance(out, dict):
            return out
    except Exception:
        pass
    for m in re.finditer(r"```json\s*(\{.*?\})\s*```", s, flags=re.DOTALL | re.IGNORECASE):
        try:
            obj = json.loads(m.group(1))
            if isinstance(obj, dict) and obj:
                return obj
        except Exception:
            pass
    py_matches = [m.group(1).strip() for m in _PY_BLOCK_RE.finditer(s) if m.group(1).strip()]
    if py_matches:
        return {"code": py_matches[-1]}
    dec = json.JSONDecoder()
    candidates = []
    pos = 0
    while True:
        idx = s.find("{", pos)
        if idx < 0:
            break
        try:
            obj, _ = dec.raw_decode(s, idx)
            if isinstance(obj, dict) and obj:
                candidates.append(obj)
        except Exception:
            pass
        pos = idx + 1
    if candidates:
        pref = {"code", "selected", "variables", "objective", "constraints", "verdict", "sets"}
        for c in reversed(candidates):
            if set(c.keys()) & pref:
                return c
        return candidates[-1]
    raise _rt.TransientAPI("MalformedJSON")


def _json(data) -> str:
    return json.dumps(data, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":"))


def _digest(data) -> str:
    return hashlib.sha256(_json(data).encode("utf-8")).hexdigest()


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class HTTPProvider:
    """Thread-safe streaming chat completion provider with pacing and exponential backoff."""

    def __init__(self, url: str, key: str, pace_seconds: float = 0.05, max_attempts: int = 11):
        if not key or not key.strip():
            raise ValueError("Missing API key")
        self.url = url
        self.key = key.strip()
        self.pace_seconds = pace_seconds
        self.max_attempts = max_attempts
        self.stopped = threading.Event()
        self._gate = threading.Lock()
        self._next = 0.0

    def _pace(self) -> None:
        if self.pace_seconds <= 0:
            return
        with self._gate:
            delay = self._next - time.monotonic()
            if delay > 0:
                self.stopped.wait(delay)
            if self.stopped.is_set():
                raise RuntimeError("Provider stopped")
            self._next = time.monotonic() + self.pace_seconds

    def call_api(self, wire: dict, key: str) -> dict:
        opener = request.build_opener(NoRedirect)
        is_openai_compat = (getattr(self, "is_vllm", False) is True) or (getattr(self, "is_openai", False) is True)
        req_timeout = 300 if is_openai_compat else 90
        cur_wire = dict(wire)
        for n in range(self.max_attempts):
            self._pace()
            body = json.dumps(cur_wire, ensure_ascii=False).encode("utf-8")
            req = request.Request(self.url, data=body, headers=dict(headers))
            retry_after = 0
            try:
                with opener.open(req, timeout=req_timeout) as stream:
                    response = _transport.read_stream(stream)
                usage = response.get("usage") or {}
                if cur_wire.get("thinking", {}).get("type") == "disabled" and (
                    (usage.get("completion_tokens_details") or {}).get("reasoning_tokens")
                    or response["choices"][0]["message"].get("reasoning_content")
                ):
                    self.stopped.set()
                    raise RuntimeError("Unexpected reasoning while disabled")
                if cur_wire.get("response_format", {}).get("type") == "json_object" or is_openai_compat:
                    choice = (response.get("choices") or [{}])[0]
                    if choice.get("finish_reason") != "stop":
                        raise _rt.TransientAPI("IncompleteOutput")
                    raw_msg = choice.get("message", {}).get("content", "")
                    parsed = _parse_flexible_json(raw_msg) if is_openai_compat else _rt.parse_response(raw_msg)
                    if not isinstance(parsed, dict):
                        raise _rt.TransientAPI("NonDictJSON")
                return response
            except error.HTTPError as exc:
                detail = f"HTTP_{exc.code}"
                err_txt = ""
                if is_openai_compat and exc.code == 400:
                    try:
                        err_txt = exc.read().decode("utf-8", errors="replace")[:500]
                    except Exception:
                        pass
                if exc.code in (401, 402):
                    self.stopped.set()
                retry = exc.code in (403, 408, 429) or exc.code >= 500
                if is_openai_compat and exc.code == 400:
                    low_err = err_txt.lower()
                    if "response_format" in cur_wire and "response_format" in low_err:
                        cur_wire.pop("response_format", None)
                        exc.close()
                        continue
                    if "reasoning_effort" in cur_wire and ("reasoning_effort" in low_err or "extra" in low_err or "unexpected" in low_err):
                        cur_wire.pop("reasoning_effort", None)
                        exc.close()
                        continue
                    if "chat_template_kwargs" in cur_wire and ("chat_template" in low_err or "extra" in low_err or "unexpected" in low_err):
                        cur_wire.pop("chat_template_kwargs", None)
                        exc.close()
                        continue
                    if any(k in low_err for k in ("max_tokens", "context length", "maximum context", "too large")):
                        mt = int(cur_wire.get("max_tokens") or 0)
                        if mt > 1024:
                            cur_wire["max_tokens"] = max(768, mt // 2)
                        elif "max_tokens" in cur_wire:
                            cur_wire.pop("max_tokens", None)
                        else:
                            retry = False
                        if "max_tokens" in cur_wire or retry:
                            exc.close()
                            continue
                seconds = exc.headers.get("Retry-After", "")
                if seconds.isdigit():
                    retry_after = min(int(seconds), 300)
                exc.close()
            except (
                error.URLError,
                TimeoutError,
                ConnectionError,
                http.client.HTTPException,
                _rt.TransientAPI,
                UnicodeError,
                json.JSONDecodeError,
            ) as exc:
                detail = type(exc).__name__
                retry = True
            print(time.strftime("%FT%T"), "api_retry", detail, n + 1, flush=True)
            if not retry or n == self.max_attempts - 1:
                raise RuntimeError(detail)
            self.stopped.wait(max(retry_after, min(60, 2 ** (n + 1))) + random.random() * 3)
        raise RuntimeError("API retries exhausted")


PROVIDER_KINDS = ("deepseek", "maas", "vllm", "openai")


def make_provider(kind: str, key: str, *, base_url: str | None = None) -> HTTPProvider:
    if kind == "deepseek":
        url = base_url.strip() if base_url else "https://api.deepseek.com/chat/completions"
        return HTTPProvider(url, key, pace_seconds=0.05)
    if kind == "maas":
        pace = float(os.environ.get("MAAS_PACE_SECONDS", "0.27"))
        url = base_url.strip() if base_url else "https://api.modelarts-maas.com/v2/chat/completions"
        return HTTPProvider(url, key, pace_seconds=pace)
    if kind in ("vllm", "openai"):
        raw_url = (
            base_url
            or os.environ.get("VLLM_BASE_URL" if kind == "vllm" else "OPENAI_BASE_URL")
            or os.environ.get("OPENAI_BASE_URL")
            or ("http://127.0.0.1:8000/v1/chat/completions" if kind == "vllm" else "https://api.openai.com/v1/chat/completions")
        ).strip().rstrip("/")
        if raw_url.endswith("/v1"):
            raw_url += "/chat/completions"
        pace = float(os.environ.get("OPENAI_PACE_SECONDS", "0.0" if kind == "vllm" else "0.05"))
        prov = HTTPProvider(raw_url, key, pace_seconds=pace)
        prov.is_vllm = kind == "vllm"
        prov.is_openai = kind == "openai"
        return prov
    raise ValueError(f"Unknown provider: {kind}")


def resolve_cli_provider(args, root: Path) -> tuple[HTTPProvider, str]:
    kind = args.provider
    default_models = {
        "deepseek": "deepseek-flash",
        "maas": "deepseek-v4.1-flash-1017",
        "vllm": "Qwen/Qwen3-8B",
        "openai": "gpt-4.1-mini",
    }
    model = args.model or os.environ.get("MODEL_NAME") or default_models[kind]
    key_map = {
        "deepseek": ("DEEPSEEK_API_KEY", "api_key.txt"),
        "maas": ("MAAS_API_KEY", "maas_key.txt"),
        "vllm": ("VLLM_API_KEY", None),
        "openai": ("OPENAI_API_KEY", "openai_key.txt"),
    }
    env_name, default_file = key_map[kind]
    if getattr(args, "key_file", None):
        key = args.key_file.read_text(encoding="utf-8-sig")
    elif os.environ.get(env_name):
        key = os.environ[env_name]
    elif kind == "vllm":
        key = os.environ.get("OPENAI_API_KEY") or "EMPTY"
    elif default_file and (root / default_file).is_file():
        key = (root / default_file).read_text(encoding="utf-8-sig")
    else:
        raise FileNotFoundError(f"Provide --key-file or set environment variable {env_name}")
    return make_provider(kind, key, base_url=getattr(args, "base_url", None)), model


class ModelClient:
    """Cached JSON chat client with per-stage token accounting."""

    def __init__(self, work: Path, effort: str, model: str = "deepseek-flash", api_workers: int = 40, *, provider: HTTPProvider):
        if effort not in ("disabled", "low", "high"):
            raise ValueError("effort must be disabled, low or high")
        if not model or api_workers < 1:
            raise ValueError("A model and positive api_workers are required")
        self.work = Path(work)
        self.effort = effort
        self.model = model
        self.provider = provider
        self.stage = "generation"
        self.case_id = ""
        self.events: list[dict] = []
        self._slots = threading.BoundedSemaphore(api_workers)

    def __call__(self, system: str, user: str) -> dict:
        return self.request(
            {"messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        )

    def _payload(self, req: dict) -> dict:
        messages = req.get("messages")
        if not isinstance(messages, list) or not messages:
            raise ValueError("Expected nonempty messages")
        is_openai_compat = (getattr(self.provider, "is_vllm", False) is True) or (getattr(self.provider, "is_openai", False) is True)
        relax_prompt = is_openai_compat and os.environ.get("AI4OPT_RELAXED_SANDBOX") == "1"
        formatted_msgs = []
        for m in messages:
            content = m["content"]
            if relax_prompt and isinstance(content, str):
                content = _STRICT_PROMPT_SPAN_RE.sub(_RELAXED_PROMPT_REPLACEMENT, content)
            formatted_msgs.append({"role": m["role"], "content": content})

        if is_openai_compat:
            default_cap = int(os.environ.get("VLLM_MAX_TOKENS", "4096" if self.effort == "disabled" else "6144"))
            max_toks = min(int(req.get("max_tokens", default_cap)), default_cap)
            wire = {
                "messages": formatted_msgs,
                "model": self.model,
                "max_tokens": max_toks,
                "stream": True,
                "stream_options": {"include_usage": True},
                "response_format": {"type": "json_object"},
            }
            if self.effort != "disabled":
                wire["reasoning_effort"] = self.effort
            if (getattr(self.provider, "is_vllm", False) is True) and "qwen3" in self.model.lower():
                wire["chat_template_kwargs"] = {"enable_thinking": self.effort != "disabled"}
        else:
            wire = {
                "messages": formatted_msgs,
                "model": self.model,
                "thinking": {"type": "disabled" if self.effort == "disabled" else "enabled"},
                "max_tokens": min(int(req.get("max_tokens", 131072)), 131072),
                "stream": True,
                "stream_options": {"include_usage": True},
                "response_format": {"type": "json_object"},
            }
            if self.effort != "disabled":
                wire["reasoning_effort"] = self.effort
        for option in ("temperature", "top_p", "frequency_penalty", "presence_penalty", "stop"):
            if option in req:
                wire[option] = req[option]
        return wire

    def _record(self, digest: str, hit: bool, usage: dict, status: str) -> None:
        event = dict(
            digest=digest,
            case_id=self.case_id,
            stage=self.stage,
            model=self.model,
            effort=self.effort,
            cache_hit=hit,
            status=status,
            usage=usage,
        )
        with _log_lock:
            self.work.mkdir(parents=True, exist_ok=True)
            with (self.work / "api_usage.jsonl").open("a", encoding="utf-8") as fp:
                fp.write(_json(event) + "\n")
            self.events.append(event)

    def request(self, req: dict) -> dict:
        wire = self._payload(req)
        digest = _digest([self.provider.url, wire])
        cache = self.work / "api_cache" / f"{digest}.json"
        with _locks[int(digest[:4], 16) % len(_locks)]:
            if cache.exists():
                saved = json.loads(cache.read_bytes())
                if (
                    saved.get("digest") != digest
                    or not isinstance(saved.get("output"), dict)
                    or saved.get("output_sha256") != _digest(saved["output"])
                ):
                    raise ValueError("Cached model output failed validation: " + digest)
                self._record(digest, True, saved["usage"], "ok")
                return saved["output"]
            key = self.provider.key
            usage = {}
            try:
                with self._slots:
                    response = self.provider.call_api(wire, key)
                usage = response.get("usage") or {}
                if not isinstance(usage, dict) or key in _json(usage):
                    usage = {}
                choice = response["choices"][0]
                if choice.get("finish_reason") != "stop":
                    raise ValueError("Incomplete model output")
                is_openai_compat = (getattr(self.provider, "is_vllm", False) is True) or (getattr(self.provider, "is_openai", False) is True)
                raw_content = choice["message"]["content"]
                output = _parse_flexible_json(raw_content) if is_openai_compat else _rt.parse_response(raw_content)
                if not isinstance(output, dict) or key in _json(output):
                    raise ValueError("Invalid model output")
            except Exception as exc:
                self._record(digest, False, usage, "failed")
                raise RuntimeError(f"Model request failed: {type(exc).__name__} ({digest})") from None
            artifact = dict(digest=digest, output=output, output_sha256=_digest(output), usage=usage)
            cache.parent.mkdir(parents=True, exist_ok=True)
            temp = cache.with_suffix("." + uuid.uuid4().hex + ".tmp")
            temp.write_text(_json(artifact), encoding="utf-8")
            temp.replace(cache)
            self._record(digest, False, usage, "ok")
            return output


def evaluate(
    work: Path,
    qid: str,
    code: str,
    destination: Path,
    *,
    solver_limit: int = 3600,
    build_limit: int = 60,
) -> dict:
    if not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*", qid):
        raise ValueError("Invalid question ID")
    if solver_limit <= 0 or build_limit <= 0:
        raise ValueError("Timeouts must be positive")
    from .data import ensure_public_inputs
    ensure_public_inputs(work)
    inputs = Path(work) / "inputs"
    records = [item for item in _rt.read(inputs / "test_set.json") if item["id"] == qid]
    if len(records) != 1:
        raise ValueError(f"Expected one evaluation record for {qid}, found {len(records)}")
    item = records[0]
    kind = item.get("reference_kind") or "finite_objective"
    if kind not in ("infeasible", "finite_objective"):
        raise ValueError("Unknown reference kind")
    gold = None if kind == "infeasible" else float(item["gold"])
    if gold is not None and not math.isfinite(gold):
        raise ValueError("Invalid numeric reference")
    manifest = inputs / "public_input_manifests" / f"{qid}.json"
    if (item.get("input_files") or item.get("has_external_files")) and not manifest.is_file():
        raise FileNotFoundError("Missing declared public input manifest for " + qid)
    dest = Path(destination).resolve()
    dest.mkdir(parents=True, exist_ok=True)
    candidate = dest / "candidate.py"
    candidate.write_text(code, encoding="utf-8")
    result = _evaluator.evaluate_code(
        candidate,
        dest / "job",
        gold,
        solver_limit,
        build_limit,
        input_manifest=str(manifest.resolve()) if manifest.is_file() else None,
        reference_kind=kind,
    )
    return {"case_id": qid, **result}
