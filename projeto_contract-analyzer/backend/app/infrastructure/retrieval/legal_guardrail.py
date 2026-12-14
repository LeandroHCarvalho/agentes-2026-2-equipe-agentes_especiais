from __future__ import annotations

from typing import Any

from app.domain.legal_guardrail_models import ResultadoGuardrailBaseLegal
from app.infrastructure.llm.llm_client import LLMClient
from app.infrastructure.retrieval.legal_retrieval import LegalRetrievalService


class LegalKnowledgeGuardrail:
    """Valida a cobertura da base legal e propõe complementos ou atualizações controladas."""

    def __init__(
        self,
        llm_client: LLMClient,
        retrieval_service: LegalRetrievalService,
        min_confianca: float = 0.85,
        top_k_evidencias: int = 3,
    ):
        self.llm_client = llm_client
        self.retrieval_service = retrieval_service
        self.min_confianca = min_confianca
        self.top_k_evidencias = top_k_evidencias

    def _formatar_evidencias(self, evidencias: list[dict[str, Any]]) -> str:
        if not evidencias:
            return "Nenhum fundamento encontrado na base atual."

        linhas: list[str] = []
        for idx, ev in enumerate(evidencias, start=1):
            item = ev.get("item", {})
            score = ev.get("score", 0.0)
            linhas.append(
                f"{idx}. [id={item.get('id', 'sem_id')} | score={score:.3f}] "
                f"{item.get('topico', '')}: {item.get('texto', '')}"
            )
        return "\n".join(linhas)

    def avaliar_cobertura(
        self,
        topico_clausula: str,
        texto_clausula: str,
        consulta_busca: str | None = None,
    ) -> ResultadoGuardrailBaseLegal:
        """Avalia se a base atual cobre a cláusula e filtra propostas por confiança mínima."""
        query = (consulta_busca or f"{topico_clausula} {texto_clausula}").strip()
        evidencias = self.retrieval_service.buscar_fundamento_legal(
            query,
            top_k=self.top_k_evidencias,
        )
        contexto_base = self._formatar_evidencias(evidencias)

        instrucao_sistema = (
            "Você é um guardrail jurídico de curadoria para análise de contratos de "
            "locação residencial no Brasil (Lei nº 8.245/1991, Código Civil e jurisprudência "
            "consolidada de STF/STJ). "
            "Sua função é verificar se a base legal recuperada é suficiente para auditar "
            "a cláusula ou se há lacuna real ou item desatualizado.\n"
            "REGRAS ESTRITAS:\n"
            "1. Nunca invente artigos de lei, números de súmula, temas ou redações normativas.\n"
            "2. Se você não tiver certeza absoluta da fonte normativa real, defina "
            "confianca < 0.85, deixe itens_propostos vazio e use acao_recomendada='MANTER'.\n"
            "3. Se a base atual já atender ao tópico, defina base_suficiente=True, "
            "acao_recomendada='MANTER' e itens_propostos=[].\n"
            "4. Use acao_recomendada='ATUALIZAR' apenas quando um item existente com o mesmo "
            "'id' precisar de ajuste factual/normativo; use 'COMPLEMENTAR' apenas para lacuna "
            "real com fonte normativa verificável."
        )

        mensagem_usuario = (
            f"Tópico da cláusula: {topico_clausula}\n"
            f"Trecho/situação do contrato: {texto_clausula}\n\n"
            f"Fundamentos atuais recuperados da base:\n{contexto_base}"
        )

        mensagens = [
            {"role": "system", "content": instrucao_sistema},
            {"role": "user", "content": mensagem_usuario},
        ]

        resultado, _ = self.llm_client.generate_structured(
            mensagens,
            ResultadoGuardrailBaseLegal,
        )

        # Aplica o limiar de confiança no código (não confia apenas no prompt)
        itens_validos = [
            item for item in resultado.itens_propostos
            if item.confianca >= self.min_confianca
            and item.id.strip()
            and item.topico.strip()
            and item.texto.strip()
        ]
        resultado.itens_propostos = itens_validos

        if not resultado.itens_propostos and resultado.acao_recomendada != "MANTER":
            resultado.acao_recomendada = "MANTER"
            resultado.base_suficiente = True

        return resultado

    def validar_e_aplicar(
        self,
        topico_clausula: str,
        texto_clausula: str,
        consulta_busca: str | None = None,
        aplicar_automaticamente: bool = True,
    ) -> dict[str, Any]:
        """Executa a validação do guardrail e, se aprovado, aplica no LegalRetrievalService."""
        avaliacao = self.avaliar_cobertura(
            topico_clausula=topico_clausula,
            texto_clausula=texto_clausula,
            consulta_busca=consulta_busca,
        )

        if not aplicar_automaticamente:
            return {
                "avaliacao": avaliacao,
                "aplicacao": {
                    "aplicados": 0,
                    "detalhes": [],
                    "total_itens": len(self.retrieval_service.obter_todos_fundamentos()),
                },
            }

        aplicacao = self.retrieval_service.aplicar_itens_guardrail(
            acao=avaliacao.acao_recomendada,
            itens_propostos=avaliacao.itens_para_aplicar(),
        )

        return {
            "avaliacao": avaliacao,
            "aplicacao": aplicacao,
        }