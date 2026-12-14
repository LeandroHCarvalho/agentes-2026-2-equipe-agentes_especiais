from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any, Literal

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

LEIS_E_JURISPRUDENCIAS: list[dict[str, Any]] = [
    # ----------------------------------------------------
    # LEI DO INQUILINATO (Lei nº 8.245/1991)
    # ----------------------------------------------------
    {
        "id": "art_37_dupla_garantia",
        "topico": "Garantia Locatícia / Vedação à Dupla Garantia",
        "texto": (
            "Artigo 37 da Lei nº 8.245/1991: Estabelece as modalidades válidas "
            "de garantia locatícia (caução, fiança, seguro de fiança locatícia e "
            "cessão fiduciária de quotas de fundo de investimento). O parágrafo "
            "único veda expressamente, sob pena de nulidade absoluta, a exigência "
            "de mais de uma modalidade de garantia em um mesmo contrato de locação."
        ),
    },
    {
        "id": "art_22_obrigacoes_locador",
        "topico": "Obras Estruturais, Vícios e Fundo de Reserva",
        "texto": (
            "Artigo 22 da Lei nº 8.245/1991: Define os deveres do locador, "
            "incluindo a responsabilidade exclusiva por vícios ou defeitos anteriores "
            "à locação, despesas extraordinárias de condomínio (obras de ampliação "
            "ou reforma estrutural, pintura de fachada, indenizações trabalhistas "
            "anteriores e constituição do Fundo de Reserva) e reparos essenciais à habitação."
        ),
    },
    {
        "id": "art_23_obrigacoes_locatario",
        "topico": "Despesas Ordinárias e Conservação do Imóvel",
        "texto": (
            "Artigo 23 da Lei nº 8.245/1991: Determina que o locatário deve "
            "pagar pontualmente o aluguel e encargos ordinários do condomínio "
            "(como manutenção preventiva, limpeza, consumo de água e luz das áreas "
            "comuns e salários dos empregados), além de zelar pelo imóvel e reparar "
            "danos decorrentes do uso inadequado."
        ),
    },
    {
        "id": "art_4_multa_proporcional",
        "topico": "Multa Rescisória e Proporcionalidade OBRIGATÓRIA",
        "texto": (
            "Artigo 4º da Lei nº 8.245/1991: Permite que o locatário devolva o imóvel "
            "antes do prazo estipulado mediante pagamento da multa contratual, a qual "
            "deve obrigatoriamente ser calculada de forma proporcional ao tempo restante "
            "para o término do contrato, sendo nula a cláusula que fixa multa de forma integral "
            "ou irredutível."
        ),
    },
    {
        "id": "art_17_18_reajuste_moeda",
        "topico": "Regras de Fixação e Reajuste do Aluguel",
        "texto": (
            "Artigos 17 e 18 da Lei nº 8.245/1991: Vedam a fixação do valor do "
            "aluguel em moeda estrangeira ou vinculado ao salário mínimo e à variação "
            "cambial. O reajuste deve ser anual e indexado a índice de preços oficial "
            "pactuado entre as partes (ex: IPCA, IGP-M)."
        ),
    },
    {
        "id": "art_35_36_benfeitorias",
        "topico": "Direito de Retenção e Indenização por Benfeitorias",
        "texto": (
            "Artigos 35 e 36 da Lei nº 8.245/1991: Salvo disposição contratual em contrário, "
            "as benfeitorias necessárias introduzidas pelo locatário, ainda que não autorizadas, "
            "bem como as úteis autorizadas, são indenizáveis e dão direito de retenção do imóvel."
        ),
    },
    # ----------------------------------------------------
    # CÓDIGO CIVIL (Lei nº 10.406/2002)
    # ----------------------------------------------------
    {
        "id": "cc_art_412_413_multa_penal",
        "topico": "Limites da Cláusula Penal e Redução Judicial",
        "texto": (
            "Artigos 412 e 413 do Código Civil: O valor da cominação imposta na "
            "cláusula penal não pode exceder o da obrigação principal. Ademais, o juiz "
            "deverá reduzir equitativamente a penalidade se a obrigação principal "
            "tiver sido cumprida em parte ou se o montante for manifestamente excessivo."
        ),
    },
    {
        "id": "cc_art_421_422_boa_fe",
        "topico": "Função Social do Contrato e Boa-Fé Objetiva",
        "texto": (
            "Artigos 421 e 422 do Código Civil: A liberdade contratual será exercida "
            "nos limites da função social do contrato. Os contratantes são obrigados a "
            "guardar, assim na conclusão do contrato, como em sua execução, os princípios "
            "de probidade e boa-fé."
        ),
    },
    {
        "id": "cc_art_566_568_locacao_geral",
        "topico": "Garantia de Uso Pacífico e Vícios Ocultos",
        "texto": (
            "Artigos 566 a 568 do Código Civil: O locador é obrigado a entregar ao "
            "locatário a coisa alugada em estado de servir ao uso a que se destina e a "
            "garantir-lhe, durante o tempo do contrato, o uso pacífico da coisa, "
            "respondendo por seus vícios ou defeitos ocultos."
        ),
    },
    # ----------------------------------------------------
    # CÓDIGO DE DEFESA DO CONSUMIDOR & APLICABILIDADE
    # ----------------------------------------------------
    {
        "id": "stj_sumula_aplicacao_cdc",
        "topico": "Inaplicabilidade do CDC na Relação Locatícia Direta",
        "texto": (
            "Jurisprudência Consolidada do STJ (Tema do CDC na Locação): O Código de Defesa "
            "do Consumidor (Lei 8.078/90) não se aplica aos contratos de locação residencial "
            "diretos regulados pela Lei 8.245/91, pois as relações locatícias possuem legislação "
            "própria. O CDC aplica-se, contudo, à relação entre o proprietário/inquilino e a "
            "imobiliária (prestação de serviços de intermediação)."
        ),
    },
    # ----------------------------------------------------
    # CONSTITUIÇÃO FEDERAL DE 1988
    # ----------------------------------------------------
    {
        "id": "cf_art_6_direito_moradia",
        "topico": "Direito Fundamental à Moradia",
        "texto": (
            "Artigo 6º da Constituição Federal de 1988: São direitos sociais a educação, "
            "a saúde, a alimentação, o trabalho, a moradia, o transporte, o lazer, a "
            "segurança, a previdência social, a proteção à maternidade e à infância."
        ),
    },
    {
        "id": "stf_tema_1098_fiador_penhora",
        "topico": "Penhorabilidade do Bem de Família do Fiador",
        "texto": (
            "Jurisprudência do STF (Tema 1098 / Súmula 549 do STJ): É constitucional a "
            "penhora de bem de família pertencente a fiador de contrato de locação, "
            "seja ela residencial ou comercial, nos termos do art. 3º, VII, da Lei 8.009/1990."
        ),
    },
]


class LegalRetrievalService:
    """Serviço de recuperação legal baseado em TF-IDF com persistência segura em JSON."""

    def __init__(self, base_path: str | Path | None = None):
        default_path = (
            Path(__file__).resolve().parents[3]
            / "dados"
            / "exemplo"
            / "base_legal_locacao.json"
        )
        self.base_path = Path(base_path) if base_path else default_path

        self.base_dados: list[dict[str, Any]] = []
        self.corpus: list[str] = []
        self.vectorizer = TfidfVectorizer()
        self.vetores_leis = None

        self._carregar_base()
        self._reindexar()

    def _carregar_base(self) -> None:
        """Carrega os fundamentos do arquivo JSON ou cria o arquivo inicial com a base padrão."""
        if self.base_path.exists():
            with self.base_path.open("r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
            if not isinstance(dados, list):
                raise ValueError(
                    f"Base legal inválida em {self.base_path}: era esperada uma lista de itens."
                )
            self.base_dados = [self._normalizar_item(item) for item in dados]
        else:
            self.base_dados = [self._normalizar_item(item) for item in LEIS_E_JURISPRUDENCIAS]
            self._salvar_atomico(self.base_dados)

    def _normalizar_item(self, item: dict[str, Any]) -> dict[str, Any]:
        """Valida e padroniza os campos obrigatórios e opcionais de um item legal."""
        item_id = str(item.get("id", "")).strip()
        topico = str(item.get("topico", "")).strip()
        texto = str(item.get("texto", "")).strip()

        if not item_id:
            raise ValueError("O campo 'id' do fundamento legal não pode ser vazio.")
        if not texto:
            raise ValueError(f"O campo 'texto' do item '{item_id}' não pode ser vazio.")

        normalizado: dict[str, Any] = {
            "id": item_id,
            "topico": topico or item_id,
            "texto": texto,
        }
        if item.get("fonte_normativa"):
            normalizado["fonte_normativa"] = str(item["fonte_normativa"]).strip()
        return normalizado

    def buscar_fundamento_legal(self, consulta: str, top_k: int = 5) -> list[dict[str, Any]]:
        """Retorna os top_k fundamentos legais mais relevantes para a consulta."""
        if not self.base_dados or self.vetores_leis is None or not consulta.strip():
            return []

        vetor_consulta = self.vectorizer.transform([consulta])
        similaridades = cosine_similarity(vetor_consulta, self.vetores_leis).flatten()
        k = min(max(top_k, 1), len(self.base_dados))
        indices_top_k = np.argsort(similaridades)[::-1][:k]

        return [
            {
                "item": self.base_dados[int(idx)],
                "score": float(similaridades[int(idx)]),
            }
            for idx in indices_top_k
        ]

    def obter_todos_fundamentos(self) -> list[dict[str, Any]]:
        """Retorna toda a base para análise completa ou inspeção."""
        return self.base_dados

    def adicionar_ou_atualizar_item(
        self,
        item: dict[str, Any],
        acao: Literal["COMPLEMENTAR", "ATUALIZAR"] = "COMPLEMENTAR",
        upsert: bool = True,
    ) -> dict[str, Any]:
        """Insere um novo item ou atualiza um item existente por 'id', salva em disco e reindexa."""
        novo_item = self._normalizar_item(item)
        candidatos = [dict(existente) for existente in self.base_dados]

        idx_existente = next(
            (i for i, existente in enumerate(candidatos) if existente["id"] == novo_item["id"]),
            None,
        )

        if idx_existente is not None:
            if acao == "COMPLEMENTAR" and not upsert:
                raise ValueError(f"Item com id '{novo_item['id']}' já existe na base legal.")
            candidatos[idx_existente] = novo_item
            operacao = "atualizado"
        else:
            if acao == "ATUALIZAR" and not upsert:
                raise KeyError(f"Item com id '{novo_item['id']}' não encontrado para atualização.")
            candidatos.append(novo_item)
            operacao = "adicionado"

        self._salvar_atomico(candidatos)
        self.base_dados = candidatos
        self._reindexar()

        return {
            "operacao": operacao,
            "item": novo_item,
            "total_itens": len(self.base_dados),
        }

    def aplicar_itens_guardrail(
        self,
        acao: Literal["MANTER", "COMPLEMENTAR", "ATUALIZAR"],
        itens_propostos: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Aplica os itens validados pelo guardrail quando a ação exigir complemento ou atualização."""
        if acao == "MANTER" or not itens_propostos:
            return {
                "aplicados": 0,
                "detalhes": [],
                "total_itens": len(self.base_dados),
            }

        detalhes = [
            self.adicionar_ou_atualizar_item(proposto, acao=acao, upsert=True)
            for proposto in itens_propostos
        ]
        return {
            "aplicados": len(detalhes),
            "detalhes": detalhes,
            "total_itens": len(self.base_dados),
        }

    def _reindexar(self) -> None:
        """Reconstrói o corpus e a matriz TF-IDF com base nos itens atuais."""
        if not self.base_dados:
            self.corpus = []
            self.vectorizer = TfidfVectorizer()
            self.vetores_leis = None
            return

        self.corpus = [f"{item['topico']} {item['texto']}" for item in self.base_dados]
        novo_vectorizer = TfidfVectorizer()
        nova_matriz = novo_vectorizer.fit_transform(self.corpus)

        self.vectorizer = novo_vectorizer
        self.vetores_leis = nova_matriz

    def _salvar_atomico(self, itens: list[dict[str, Any]]) -> None:
        """Grava o JSON com segurança via arquivo temporário, fsync e substituição atômica."""
        self.base_path.parent.mkdir(parents=True, exist_ok=True)
        conteudo = json.dumps(itens, ensure_ascii=False, indent=2)

        fd, tmp_caminho = tempfile.mkstemp(
            dir=str(self.base_path.parent),
            prefix=f".{self.base_path.name}.",
            suffix=".tmp",
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as tmp_arquivo:
                tmp_arquivo.write(conteudo)
                tmp_arquivo.flush()
                os.fsync(tmp_arquivo.fileno())
            os.replace(tmp_caminho, self.base_path)
        except Exception:
            if os.path.exists(tmp_caminho):
                try:
                    os.remove(tmp_caminho)
                except OSError:
                    pass
            raise