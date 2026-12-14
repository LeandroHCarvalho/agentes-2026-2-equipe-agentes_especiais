import json
import logging
import os
import time
from dataclasses import dataclass, field
from typing import Any, Callable

logger = logging.getLogger("contract_analyzer.llm_observability")

RETRYABLE_STATUS_CODES = {404, 408, 429, 500, 502, 503, 504}


@dataclass
class LLMCallMetric:
    model: str
    attempt: int
    latency_ms: float
    success: bool
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None
    status_code: int | None = None
    error: str | None = None


@dataclass
class ResilientLLMResult:
    response: Any
    model_used: str
    metrics: list[LLMCallMetric] = field(default_factory=list)

    @property
    def total_latency_ms(self) -> float:
        return round(sum(m.latency_ms for m in self.metrics), 2)

    @property
    def total_tokens(self) -> int:
        return sum(m.total_tokens or 0 for m in self.metrics)


def parse_model_chain(
    primary_model: str | None = None,
    fallback_models: list[str] | None = None,
) -> list[str]:
    primary = (primary_model or os.getenv("LLM_MODEL") or "openai/gpt-oss-120b").strip()
    if fallback_models is not None:
        raw_fallbacks = [m.strip() for m in fallback_models if m and m.strip()]
    else:
        raw_fallbacks = [
            m.strip()
            for m in os.getenv("LLM_FALLBACK_MODELS", "openai/gpt-oss-20b").split(",")
            if m.strip()
        ]

    chain: list[str] = []
    for candidate in [primary, *raw_fallbacks]:
        if candidate and candidate not in chain:
            chain.append(candidate)
    return chain


def _extract_status_code(exc: Exception) -> int | None:
    for attr in ("status_code", "code"):
        val = getattr(exc, attr, None)
        if isinstance(val, int):
            return val

    response = getattr(exc, "response", None)
    if response is not None and isinstance(getattr(response, "status_code", None), int):
        return response.status_code

    msg = str(exc)
    for code in RETRYABLE_STATUS_CODES:
        if f"Error code: {code}" in msg or f"status {code}" in msg.lower() or f" {code} " in msg:
            return code
    return None


def _is_retryable_error(exc: Exception) -> tuple[bool, int | None]:
    status = _extract_status_code(exc)
    if status is not None:
        return status in RETRYABLE_STATUS_CODES, status

    exc_type = type(exc).__name__.lower()
    msg = str(exc).lower()
    if any(token in exc_type or token in msg for token in ("timeout", "ratelimit", "rate_limit", "overloaded", "unavailable", "connection")):
        return True, None
    return False, None


def _extract_usage(response: Any) -> tuple[int | None, int | None, int | None]:
    usage = getattr(response, "usage", None)
    if usage is None and isinstance(response, dict):
        usage = response.get("usage")
    if not usage:
        return None, None, None

    getter = usage.get if isinstance(usage, dict) else lambda k: getattr(usage, k, None)
    prompt_tok = getter("prompt_tokens")
    completion_tok = getter("completion_tokens")
    total_tok = getter("total_tokens")

    if total_tok is None and (prompt_tok is not None or completion_tok is not None):
        total_tok = (prompt_tok or 0) + (completion_tok or 0)

    return prompt_tok, completion_tok, total_tok

def extract_usage_tokens(response: Any) -> dict[str, int]:
    usage = getattr(response, "usage", None)
    if usage is None and isinstance(response, dict):
        usage = response.get("usage")
    if not usage:
        return {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}

    getter = usage.get if isinstance(usage, dict) else lambda k: getattr(usage, k, None)
    prompt_tok = int(getter("prompt_tokens") or 0)
    completion_tok = int(getter("completion_tokens") or 0)
    total_tok = getter("total_tokens")
    resolved_total = int(total_tok) if total_tok is not None else prompt_tok + completion_tok

    return {
        "prompt_tokens": prompt_tok,
        "completion_tokens": completion_tok,
        "total_tokens": resolved_total,
    }

def invoke_with_fallback(
    call_fn: Callable[[str], Any],
    *,
    operation: str = "llm_call",
    primary_model: str | None = None,
    fallback_models: list[str] | None = None,
) -> ResilientLLMResult:
    chain = parse_model_chain(primary_model=primary_model, fallback_models=fallback_models)
    metrics: list[LLMCallMetric] = []
    last_error: Exception | None = None

    for idx, model_name in enumerate(chain, start=1):
        start = time.perf_counter()
        try:
            response = call_fn(model_name)
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            prompt_tok, completion_tok, total_tok = _extract_usage(response)

            metric = LLMCallMetric(
                model=model_name,
                attempt=idx,
                latency_ms=elapsed_ms,
                success=True,
                prompt_tokens=prompt_tok,
                completion_tokens=completion_tok,
                total_tokens=total_tok,
            )
            metrics.append(metric)

            logger.info(
                json.dumps(
                    {
                        "event": "llm_call_success",
                        "operation": operation,
                        "model": model_name,
                        "attempt": idx,
                        "total_attempts": len(chain),
                        "latency_ms": elapsed_ms,
                        "prompt_tokens": prompt_tok,
                        "completion_tokens": completion_tok,
                        "total_tokens": total_tok,
                    }
                )
            )
            return ResilientLLMResult(
                response=response,
                model_used=model_name,
                metrics=metrics,
            )

        except Exception as exc:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            retryable, status_code = _is_retryable_error(exc)
            last_error = exc

            metric = LLMCallMetric(
                model=model_name,
                attempt=idx,
                latency_ms=elapsed_ms,
                success=False,
                status_code=status_code,
                error=str(exc),
            )
            metrics.append(metric)

            logger.warning(
                json.dumps(
                    {
                        "event": "llm_call_error",
                        "operation": operation,
                        "model": model_name,
                        "attempt": idx,
                        "total_attempts": len(chain),
                        "latency_ms": elapsed_ms,
                        "status_code": status_code,
                        "retryable": retryable,
                        "error": str(exc),
                    }
                )
            )

            has_next = idx < len(chain)
            if not retryable or not has_next:
                raise

    assert last_error is not None
    raise last_error