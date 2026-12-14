from __future__ import annotations

import json
import logging
import time
from typing import Any

from app.domain.models import (
    AvaliacaoClausula,
    DadosContrato,
    ResultadoAnaliseContrato,
    ResumoScore,
)
from app.infrastructure.documents.pdf_service import ler_pdf
from app.infrastructure.llm.llm_client import LLMClient
from app.infrastructure.llm.resilient_client import LLMCallMetric
from app.infrastructure.retrieval.legal_guardrail import LegalKnowledgeGuardrail
from app.infrastructure.retrieval.legal_retrieval import LegalRetrievalService

logger = logging.getLogger("contract_analyzer.pipeline")


def calcular_resumo_auditoria(auditorias: list[AvaliacaoClausula]) -> ResumoScore:
    """Calcula a pontuação e o score geral de confiabilidade do contrato."""
    total = len(auditorias)
    if total == 0:
        return ResumoScore(
            total_clausulas_analisadas=0,
            total_conformes=0,
            total_nao_conformes=0,
            score_confiabilidade=100.0,
        )

    conformes = sum(1 for a in auditorias if a.status.lower() == "conforme")
    nao_conformes = total - conformes

    soma_pontos = sum(a.pontuacao for a in auditorias)
    score_percentual = (soma_pontos / (total * 10.0)) * 100.0

    return ResumoScore(
        total_clausulas_analisadas=total,
        total_conformes=conformes,
        total_nao_conformes=nao_conformes,
        score_confiabilidade=round(score_percentual, 1),
    )


class PipelineAnaliseContrato:
    def __init__(
        self,
        llm_client: LLMClient | None = None,
        retrieval_service: LegalRetrievalService | None = None,
        min_score_similaridade: float = 0.15,
        habilitar_guardrail_baixo_score: bool = True,
        aplicar_guardrail_automaticamente: bool = False,
        min_confianca_guardrail: float = 0.85,
    ):
        self.llm_client = llm_client or LLMClient()
        self.retrieval_service = retrieval_service or LegalRetrievalService()
        self.min_score_similaridade = min_score_similaridade
        self.habilitar_guardrail_baixo_score = habilitar_guardrail_baixo_score
        self.aplicar_guardrail_automaticamente = aplicar_guardrail_automaticamente
        self.guardrail = LegalKnowledgeGuardrail(
            llm_client=self.llm_client,
            retrieval_service=self.retrieval_service,
            min_confianca=min_confianca_guardrail,
        )
        self._metricas_execucao: list[LLMCallMetric] = []
        self.ultima_observabilidade: dict[str, Any] = {}

    def _coletar_metricas_chamada(self, tokens_acumulados: dict[str, int], tokens_chamada: dict[str, int]) -> None:
        for k in ("prompt_tokens", "completion_tokens", "total_tokens"):
            tokens_acumulados[k] = tokens_acumulados.get(k, 0) + int(tokens_chamada.get(k, 0) or 0)

        chamada_metricas = getattr(self.llm_client, "last_call_metrics", None)
        if chamada_metricas:
            self._metricas_execucao.extend(chamada_metricas)

    def extrair_dados(
        self,
        texto_contrato: str,
        tokens_acumulados: dict[str, int] | None = None,
    ) -> tuple[DadosContrato, dict]:
        instrucao = (
            "Você é um especialista em análise de contratos imobiliários. "
            "Extraia os dados solicitados com máxima precisão."
        )
        mensagens = [
            {"role": "system", "content": instrucao},
            {"role": "user", "content": texto_contrato},
        ]
        dados, tokens = self.llm_client.generate_structured(
            mensagens,
            DadosContrato,
            operation="extrair_dados",
        )
        if tokens_acumulados is not None:
            self._coletar_metricas_chamada(tokens_acumulados, tokens)
        return dados, tokens

    def auditar_ponto(
        self,
        nome_clausula: str,
        texto_clausula: str,
        contexto_legal: str,
        tokens_acumulados: dict[str, int] | None = None,
    ) -> AvaliacaoClausula:
        prompt = f"""
        Analise a seguinte cláusula do contrato com base no contexto legal fornecido.

        Nome do Tópico: {nome_clausula}
        Texto da Cláusula/Situação no Contrato: {texto_clausula}
        Contexto Legal Aplicável: {contexto_legal}

        REGRAS:
- Se a cláusula estiver de acordo com a lei, defina status="Conforme" e pontuacao=10.0.
- Se violar a lei ou exigir cobrança/obrigação indevida, defina status="Não Conforme" e pontuacao=2.0 (ou inferior).
        """
        mensagens = [
            {
                "role": "system",
                "content": "Você é um auditor jurídico especialista em contratos de locação residencial.",
            },
            {"role": "user", "content": prompt},
        ]
        resultado, tokens = self.llm_client.generate_structured(
            mensagens,
            AvaliacaoClausula,
            operation=f"auditar_ponto:{nome_clausula}",
        )
        if tokens_acumulados is not None:
            self._coletar_metricas_chamada(tokens_acumulados, tokens)
        return resultado

    def _resolver_contexto_com_guardrail(
        self,
        nome_clausula: str,
        texto_clausula: str,
        query: str,
        evidencias: list[dict[str, Any]],
        tokens_acumulados: dict[str, int] | None = None,
    ) -> tuple[str, dict[str, Any] | None]:
        """Verifica o score TF-IDF e aciona o guardrail quando o melhor score fica abaixo do limiar."""
        melhor_score = max((float(ev.get("score", 0.0)) for ev in evidencias), default=0.0)
        contexto = evidencias[0]["item"]["texto"] if evidencias else ""

        if not self.habilitar_guardrail_baixo_score or melhor_score >= self.min_score_similaridade:
            return contexto, None

        print(
            f"⚠️ Score TF-IDF ({melhor_score:.3f}) abaixo do limiar "
            f"({self.min_score_similaridade:.3f}) em '{nome_clausula}'. Acionando guardrail..."
        )

        resultado_guardrail = self.guardrail.validar_e_aplicar(
            topico_clausula=nome_clausula,
            texto_clausula=texto_clausula,
            consulta_busca=query,
            aplicar_automaticamente=self.aplicar_guardrail_automaticamente,
        )
        if tokens_acumulados is not None:
            self._coletar_metricas_chamada(tokens_acumulados, {})

        avaliacao = resultado_guardrail["avaliacao"]
        aplicacao = resultado_guardrail["aplicacao"]

        if aplicacao.get("aplicados", 0) > 0:
            evidencias_atualizadas = self.retrieval_service.buscar_fundamento_legal(query, top_k=1)
            if evidencias_atualizadas:
                contexto = evidencias_atualizadas[0]["item"]["texto"]
        elif avaliacao.itens_propostos:
            sugestoes = "\n".join(
                f"[{item.fonte_normativa}] {item.topico}: {item.texto}"
                for item in avaliacao.itens_propostos
            )
            contexto = (
                f"{contexto}\n\nFundamento complementar sugerido pelo guardrail:\n{sugestoes}"
            ).strip()

        return contexto, {
            "clausula": nome_clausula,
            "score_tfidf": melhor_score,
            "acao_recomendada": avaliacao.acao_recomendada,
            "itens_aplicados": aplicacao.get("aplicados", 0),
        }

    def executar(self, caminho_pdf: str) -> ResultadoAnaliseContrato:
        inicio_pipeline = time.perf_counter()
        self._metricas_execucao = []
        tokens_acumulados = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}

        print("1. 📄 Lendo o PDF...")
        texto_bruto = ler_pdf(caminho_pdf)

        print("2. 🤖 Extraindo dados estruturados do contrato...")
        dados, _ = self.extrair_dados(texto_bruto, tokens_acumulados=tokens_acumulados)
        print(f"✅ Dados Extraídos para o Locatário: {dados.locatario_nome}")

        print("3. 🔍 Executando busca de fundamentos e auditoria completa...")
        consultas = [
            (
                "Fixação e Reajuste",
                f"Índice: {dados.indice_reajuste}",
                "reajuste anual indice oficial igpm ipca vedacao variacao cambial moeda estrangeira",
            ),
            (
                "Garantias Locatícias",
                dados.tipo_garantia,
                "dupla garantia caucao fiador cumulacao vedada unicidade",
            ),
            (
                "Obras e Fundo de Reserva",
                dados.clausula_fundo_reserva,
                "obras extraordinarias fundo reserva pintura fachada responsabilidade locador",
            ),
            (
                "Reformas e Benfeitorias",
                dados.clausula_reformas,
                "obras reformas estruturais vazamento benfeitorias necessarias responsabilidade locador",
            ),
            (
                "Multa Rescisória",
                dados.clausula_multa_rescisao,
                "multa rescisao antecipada proporcionalidade tempo cumprido",
            ),
            (
                "Prazo Contratual",
                f"{dados.prazo_meses} meses",
                "prazo locacao residencial devolucao imovel vicio",
            ),
        ]

        lista_auditorias: list[AvaliacaoClausula] = []
        eventos_guardrail: list[dict[str, Any]] = []

        for item, texto, query in consultas:
            evidencias = self.retrieval_service.buscar_fundamento_legal(query, top_k=1)
            contexto, evento = self._resolver_contexto_com_guardrail(
                nome_clausula=item,
                texto_clausula=texto,
                query=query,
                evidencias=evidencias,
                tokens_acumulados=tokens_acumulados,
            )
            if evento:
                eventos_guardrail.append(evento)

            auditoria = self.auditar_ponto(
                item,
                texto,
                contexto,
                tokens_acumulados=tokens_acumulados,
            )
            lista_auditorias.append(auditoria)

            print(f"\n--- Auditoria: {auditoria.clausula_nome} ---")
            print(f"Status: {auditoria.status} | Nota: {auditoria.pontuacao}")
            print(f"Justificativa: {auditoria.justificativa_simples}")
            print(f"Fundamento Legal: {auditoria.fundamento_legal}")

        resumo_score = calcular_resumo_auditoria(lista_auditorias)
        latencia_total_ms = round((time.perf_counter() - inicio_pipeline) * 1000, 2)
        modelos_sucesso = [m.model for m in self._metricas_execucao if m.success]
        modelo_final = modelos_sucesso[-1] if modelos_sucesso else self.llm_client.model

        self.ultima_observabilidade = {
            "pipeline_latency_ms": latencia_total_ms,
            "prompt_tokens": tokens_acumulados["prompt_tokens"],
            "completion_tokens": tokens_acumulados["completion_tokens"],
            "total_tokens": tokens_acumulados["total_tokens"],
            "models_used": modelos_sucesso,
            "final_model": modelo_final,
            "llm_calls_count": len(self._metricas_execucao),
        }

        logger.info(
            json.dumps(
                {
                    "event": "pipeline_analise_concluida",
                    "arquivo": caminho_pdf,
                    **self.ultima_observabilidade,
                }
            )
        )

        print(f"\n📊 Score Final de Confiabilidade: {resumo_score.score_confiabilidade}%")
        print(
            f"⏱️ Tempo Total: {latencia_total_ms} ms | "
            f"🪙 Tokens Totais: {tokens_acumulados['total_tokens']} | "
            f"🤖 Modelo: {modelo_final}"
        )
        if eventos_guardrail:
            print(f"🛡️ Guardrail acionado em {len(eventos_guardrail)} consulta(s) de baixo score.")

        return ResultadoAnaliseContrato(
            resumo=resumo_score,
            dados_extraidos=dados,
            auditorias=lista_auditorias,
        )