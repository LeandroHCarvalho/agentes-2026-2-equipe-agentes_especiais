from types import SimpleNamespace
from unittest.mock import MagicMock
import pytest

from app.infrastructure.llm.llm_client import LLMClient
from app.infrastructure.llm.resilient_client import invoke_with_fallback


class FakeAPIStatusError(Exception):
    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code


def _fake_parsed_response(parsed_obj: dict, prompt_tokens: int = 100, completion_tokens: int = 50):
    return SimpleNamespace(
        usage=SimpleNamespace(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=prompt_tokens + completion_tokens,
        ),
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(parsed=parsed_obj)
            )
        ],
    )


@pytest.mark.parametrize("status_code", [404, 429, 500, 502, 503])
def test_llm_client_fallback_on_retryable_status(monkeypatch, status_code: int):
    monkeypatch.setenv("GROQ_API_KEY", "gsk_test_key")
    monkeypatch.setenv("LLM_MODEL", "modelo-primario")
    monkeypatch.setenv("LLM_FALLBACK_MODELS", "openai/gpt-oss-120b,openai/gpt-oss-20b")

    # Evita espera real de backoff durante o teste unitário
    monkeypatch.setattr("tenacity.nap.time.sleep", lambda _: None)

    models_called: list[str] = []

    def fake_parse(model: str, messages: list[dict], response_format, temperature: float = 0.0):
        models_called.append(model)
        if model == "modelo-primario":
            raise FakeAPIStatusError(status_code, f"Error code: {status_code} - transient error")
        return _fake_parsed_response({"ok": True}, prompt_tokens=150, completion_tokens=70)

    client = LLMClient()
    client.client = MagicMock()
    client.client.beta.chat.completions.parse.side_effect = fake_parse

    parsed, tokens = client.generate_structured(
        [{"role": "user", "content": "teste"}],
        response_format=dict,
        operation="teste_fallback",
    )

    assert parsed == {"ok": True}
    assert tokens == {
        "prompt_tokens": 150,
        "completion_tokens": 70,
        "total_tokens": 220,
    }
    assert models_called[-1] == "openai/gpt-oss-120b"
    assert any(m.model == "modelo-primario" and not m.success for m in client.last_call_metrics)
    assert any(m.model == "openai/gpt-oss-120b" and m.success and m.latency_ms >= 0 for m in client.last_call_metrics)


def test_llm_client_401_does_not_fallback(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "gsk_test_key")
    monkeypatch.setenv("LLM_MODEL", "openai/gpt-oss-120b")
    monkeypatch.setenv("LLM_FALLBACK_MODELS", "openai/gpt-oss-20b")
    monkeypatch.setattr("tenacity.nap.time.sleep", lambda _: None)

    models_called: list[str] = []

    def fake_parse(model: str, messages: list[dict], response_format, temperature: float = 0.0):
        models_called.append(model)
        raise FakeAPIStatusError(401, "Error code: 401 - Invalid API Key")

    client = LLMClient()
    client.client = MagicMock()
    client.client.beta.chat.completions.parse.side_effect = fake_parse

    with pytest.raises(FakeAPIStatusError) as exc_info:
        client.generate_structured(
            [{"role": "user", "content": "teste"}],
            response_format=dict,
            operation="teste_401",
        )

    assert exc_info.value.status_code == 401
    assert "openai/gpt-oss-20b" not in models_called


def test_invoke_with_fallback_tracks_latency_and_tokens():
    def fake_call(model_name: str):
        return _fake_parsed_response({"campo": "valor"}, prompt_tokens=40, completion_tokens=60)

    res = invoke_with_fallback(
        fake_call,
        operation="metricas_diretas",
        primary_model="openai/gpt-oss-120b",
        fallback_models=["openai/gpt-oss-20b"],
    )

    assert res.model_used == "openai/gpt-oss-120b"
    assert res.total_tokens == 100
    assert res.total_latency_ms >= 0
    assert len(res.metrics) == 1
    assert res.metrics[0].prompt_tokens == 40
    assert res.metrics[0].completion_tokens == 60