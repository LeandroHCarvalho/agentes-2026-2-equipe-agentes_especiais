from __future__ import annotations

import os
from dotenv import load_dotenv
from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from app.infrastructure.llm.resilient_client import (
    LLMCallMetric,
    extract_usage_tokens,
    invoke_with_fallback,
)

load_dotenv()

class LLMClient:
    def __init__(self, fallback_models: list[str] | None = None):
        self.api_key = os.getenv("GROQ_API_KEY")
        self.base_url = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1")
        self.model = os.getenv("LLM_MODEL", "openai/gpt-oss-120b")
        self.fallback_models = fallback_models
        self.last_call_metrics: list[LLMCallMetric] = []

        if not self.api_key:
            raise RuntimeError("GROQ_API_KEY não foi encontrada nas variáveis de ambiente.")

        self.client = OpenAI(base_url=self.base_url, api_key=self.api_key)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        reraise=True,
    )
    def _parse_with_model(self, model_name: str, mensagens: list[dict], response_format):
        return self.client.beta.chat.completions.parse(
            model=model_name,
            messages=mensagens,
            response_format=response_format,
            temperature=0.0,
        )
    def generate_structured(
        self,
        mensagens: list[dict],
        response_format,
        operation: str = "generate_structured",
    ):
        resilient_result = invoke_with_fallback(
            lambda model_name: self._parse_with_model(model_name, mensagens, response_format),
            operation=operation,
            primary_model=self.model,
            fallback_models=self.fallback_models,
        )
        self.last_call_metrics = resilient_result.metrics
        tokens = extract_usage_tokens(resilient_result.response)
        return resilient_result.response.choices[0].message.parsed, tokens