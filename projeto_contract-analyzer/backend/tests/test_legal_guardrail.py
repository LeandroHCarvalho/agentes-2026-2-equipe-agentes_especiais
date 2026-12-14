from unittest.mock import MagicMock, patch
import pytest

from app.domain.legal_guardrail_models import ItemLeiProposto, ResultadoGuardrailBaseLegal
from app.infrastructure.llm.llm_client import LLMClient
from app.infrastructure.retrieval.legal_guardrail import LegalKnowledgeGuardrail
from app.infrastructure.retrieval.legal_retrieval import LegalRetrievalService


@pytest.fixture
def servico_isolado(tmp_path):
    """Cria um LegalRetrievalService isolado em diretório temporário."""
    caminho_base = tmp_path / "base_legal_teste.json"
    return LegalRetrievalService(base_path=caminho_base)


@pytest.fixture
def cliente_mock():
    """Cria um mock de LLMClient sem exigir chave de API real."""
    mock_client = MagicMock(spec=LLMClient)
    return mock_client


def test_guardrail_manter_quando_base_suficiente(servico_isolado, cliente_mock):
    total_inicial = len(servico_isolado.obter_todos_fundamentos())

    cliente_mock.generate_structured.return_value = (
        ResultadoGuardrailBaseLegal(
            base_suficiente=True,
            acao_recomendada="MANTER",
            motivo="A base atual já contém regra expressa sobre dupla garantia.",
            itens_propostos=[],
        ),
        {"total_tokens": 120},
    )

    guardrail = LegalKnowledgeGuardrail(
        llm_client=cliente_mock,
        retrieval_service=servico_isolado,
        min_confianca=0.85,
    )

    saida = guardrail.validar_e_aplicar(
        topico_clausula="Garantias Locatícias",
        texto_clausula="Exige caução em dinheiro e fiador no mesmo contrato.",
        aplicar_automaticamente=True,
    )

    assert saida["avaliacao"].acao_recomendada == "MANTER"
    assert saida["avaliacao"].base_suficiente is True
    assert saida["avaliacao"].itens_propostos == []
    assert saida["aplicacao"]["aplicados"] == 0
    assert len(servico_isolado.obter_todos_fundamentos()) == total_inicial
    cliente_mock.generate_structured.assert_called_once()


def test_guardrail_complementar_adiciona_novo_item_e_reindexa(servico_isolado, cliente_mock):
    total_inicial = len(servico_isolado.obter_todos_fundamentos())

    novo_item = ItemLeiProposto(
        id="lei_8245_art_20_benfeitorias_locador",
        topico="Benfeitorias Realizadas pelo Locador",
        texto=(
            "Artigo 20 da Lei nº 8.245/1991: Salvo disposição expressa em contrário no "
            "contrato, as benfeitorias introduzidas pelo locador, ainda que não autorizadas "
            "pelo locatário, não impedem a manutenção da locação."
        ),
        fonte_normativa="Lei nº 8.245/1991, art. 20",
        confianca=0.95,
    )

    cliente_mock.generate_structured.return_value = (
        ResultadoGuardrailBaseLegal(
            base_suficiente=False,
            acao_recomendada="COMPLEMENTAR",
            motivo="Falta dispositivo específico sobre benfeitorias introduzidas pelo locador.",
            itens_propostos=[novo_item],
        ),
        {"total_tokens": 210},
    )

    guardrail = LegalKnowledgeGuardrail(
        llm_client=cliente_mock,
        retrieval_service=servico_isolado,
        min_confianca=0.85,
    )

    saida = guardrail.validar_e_aplicar(
        topico_clausula="Benfeitorias do Locador",
        texto_clausula="Locador realizou obras internas durante a vigência.",
        aplicar_automaticamente=True,
    )

    assert saida["avaliacao"].acao_recomendada == "COMPLEMENTAR"
    assert saida["aplicacao"]["aplicados"] == 1
    assert saida["aplicacao"]["detalhes"][0]["operacao"] == "adicionado"
    assert len(servico_isolado.obter_todos_fundamentos()) == total_inicial + 1

    # Confirma que a reindexação já torna o novo item recuperável na busca TF-IDF
    buscas = servico_isolado.buscar_fundamento_legal(
        "benfeitorias introduzidas pelo locador vigência",
        top_k=1,
    )
    assert buscas[0]["item"]["id"] == "lei_8245_art_20_benfeitorias_locador"


def test_guardrail_atualizar_substitui_item_existente_e_persiste(servico_isolado, cliente_mock):
    total_inicial = len(servico_isolado.obter_todos_fundamentos())
    texto_atualizado = (
        "Artigo 37 da Lei nº 8.245/1991 (texto consolidado): Permite caução, fiança, "
        "seguro de fiança locatícia ou cessão fiduciária de quotas de fundo de investimento, "
        "vedando expressamente a cumulação de garantias sob pena de nulidade."
    )

    item_atualizado = ItemLeiProposto(
        id="art_37_dupla_garantia",
        topico="Garantia Locatícia / Vedação à Dupla Garantia",
        texto=texto_atualizado,
        fonte_normativa="Lei nº 8.245/1991, art. 37, parágrafo único",
        confianca=0.92,
    )

    cliente_mock.generate_structured.return_value = (
        ResultadoGuardrailBaseLegal(
            base_suficiente=False,
            acao_recomendada="ATUALIZAR",
            motivo="Atualiza redação do item art_37_dupla_garantia para maior clareza normativa.",
            itens_propostos=[item_atualizado],
        ),
        {"total_tokens": 190},
    )

    guardrail = LegalKnowledgeGuardrail(
        llm_client=cliente_mock,
        retrieval_service=servico_isolado,
        min_confianca=0.85,
    )

    saida = guardrail.validar_e_aplicar(
        topico_clausula="Garantia Locatícia",
        texto_clausula="Cumulação de garantias na locação.",
        aplicar_automaticamente=True,
    )

    assert saida["avaliacao"].acao_recomendada == "ATUALIZAR"
    assert saida["aplicacao"]["aplicados"] == 1
    assert saida["aplicacao"]["detalhes"][0]["operacao"] == "atualizado"
    assert len(servico_isolado.obter_todos_fundamentos()) == total_inicial

    # Instancia um novo serviço no mesmo arquivo para confirmar persistência em disco
    servico_recarregado = LegalRetrievalService(base_path=servico_isolado.base_path)
    item_salvo = next(
        item for item in servico_recarregado.obter_todos_fundamentos()
        if item["id"] == "art_37_dupla_garantia"
    )
    assert item_salvo["texto"] == texto_atualizado


def test_guardrail_descarta_itens_abaixo_da_confianca_minima(servico_isolado, cliente_mock):
    total_inicial = len(servico_isolado.obter_todos_fundamentos())

    item_baixa_confianca = ItemLeiProposto(
        id="tema_incerto_exemplo",
        topico="Regra Hipotética sem Certeza",
        texto="Texto proposto com baixa confiança para evitar inserção duvidosa.",
        fonte_normativa="Fonte incerta",
        confianca=0.60,
    )

    cliente_mock.generate_structured.return_value = (
        ResultadoGuardrailBaseLegal(
            base_suficiente=False,
            acao_recomendada="COMPLEMENTAR",
            motivo="Sugestão com baixa confiança.",
            itens_propostos=[item_baixa_confianca],
        ),
        {"total_tokens": 150},
    )

    guardrail = LegalKnowledgeGuardrail(
        llm_client=cliente_mock,
        retrieval_service=servico_isolado,
        min_confianca=0.85,
    )

    saida = guardrail.validar_e_aplicar(
        topico_clausula="Cláusula Atípica",
        texto_clausula="Condição não prevista claramente na base.",
        aplicar_automaticamente=True,
    )

    assert saida["avaliacao"].itens_propostos == []
    assert saida["avaliacao"].acao_recomendada == "MANTER"
    assert saida["avaliacao"].base_suficiente is True
    assert saida["aplicacao"]["aplicados"] == 0
    assert len(servico_isolado.obter_todos_fundamentos()) == total_inicial


def test_guardrail_com_patch_em_llm_client_sem_chamada_real(servico_isolado):
    """Exemplo usando patch no método generate_structured da classe LLMClient."""
    resposta_simulada = (
        ResultadoGuardrailBaseLegal(
            base_suficiente=True,
            acao_recomendada="MANTER",
            motivo="Cobertura já existente.",
            itens_propostos=[],
        ),
        {"total_tokens": 95},
    )

    with patch.object(LLMClient, "__init__", return_value=None), patch.object(
        LLMClient, "generate_structured", return_value=resposta_simulada
    ) as mock_gerar:
        cliente = LLMClient()
        guardrail = LegalKnowledgeGuardrail(
            llm_client=cliente,
            retrieval_service=servico_isolado,
        )
        avaliacao = guardrail.avaliar_cobertura(
            topico_clausula="Multa Rescisória",
            texto_clausula="Multa proporcional ao tempo restante.",
        )

    assert avaliacao.acao_recomendada == "MANTER"
    assert mock_gerar.call_count == 1