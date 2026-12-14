from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field


class ItemLeiProposto(BaseModel):
    id: str = Field(
        description="Identificador único em snake_case, ex.: lei_8245_art_20_benfeitorias_locador"
    )
    topico: str = Field(
        description="Título curto do tema jurídico ou jurisprudencial"
    )
    texto: str = Field(
        description="Texto claro e objetivo da regra legal ou entendimento consolidado, sem invenções"
    )
    fonte_normativa: str = Field(
        description="Referência exata da norma ou tribunal, ex.: Lei nº 8.245/1991, art. 20"
    )
    confianca: float = Field(
        ge=0.0,
        le=1.0,
        description="Nível de confiança de 0.0 a 1.0 na exatidão da fonte e na necessidade da alteração"
    )

    def to_retrieval_item(self) -> dict[str, Any]:
        """Converte o item validado para o formato aceito por LegalRetrievalService."""
        return {
            "id": self.id.strip(),
            "topico": self.topico.strip(),
            "texto": self.texto.strip(),
            "fonte_normativa": self.fonte_normativa.strip(),
        }


class ResultadoGuardrailBaseLegal(BaseModel):
    base_suficiente: bool = Field(
        description="True se os trechos atuais já cobrem o tema de forma adequada e atualizada"
    )
    acao_recomendada: Literal["MANTER", "COMPLEMENTAR", "ATUALIZAR"] = Field(
        description="MANTER se suficiente ou sem certeza; COMPLEMENTAR para lacuna; ATUALIZAR para corrigir item existente"
    )
    motivo: str = Field(
        description="Justificativa objetiva sobre cobertura, lacuna ou divergência na base atual"
    )
    itens_propostos: list[ItemLeiProposto] = Field(
        default_factory=list,
        description="Lista de itens novos ou atualizados apenas quando houver base normativa segura"
    )

    def itens_para_aplicar(self) -> list[dict[str, Any]]:
        """Retorna a lista de dicionários pronta para LegalRetrievalService.aplicar_itens_guardrail."""
        return [item.to_retrieval_item() for item in self.itens_propostos]