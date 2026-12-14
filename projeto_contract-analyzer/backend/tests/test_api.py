import os
import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient

from app.api.main import app
from app.domain.models import (
    AvaliacaoClausula,
    DadosContrato,
    ResultadoAnaliseContrato,
    ResumoScore,
)
from tests.fixtures.generate_fixture import gerar_contrato_sintetico_pdf

client = TestClient(app)


@pytest.fixture(scope="module")
def caminho_pdf_teste(tmp_path_factory):
    pasta_temp = tmp_path_factory.mktemp("dados_api")
    caminho_pdf = os.path.join(pasta_temp, "contrato_api_test.pdf")
    gerar_contrato_sintetico_pdf(caminho_pdf)
    return caminho_pdf


def test_health_check():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_analisar_contrato_arquivo_invalido():
    response = client.post(
        "/analisar-contrato",
        files={"file": ("test.txt", b"conteudo invalido", "text/plain")}
    )
    assert response.status_code == 400
    assert "Formato de arquivo inválido" in response.json()["detail"]


@patch("app.application.analyze_contract.PipelineAnaliseContrato.executar")
def test_analisar_contrato_sucesso(mock_executar, caminho_pdf_teste):
    # Mock do retorno do pipeline para evitar chamadas reais à API durante o teste
    mock_resultado = ResultadoAnaliseContrato(
        resumo=ResumoScore(
            total_clausulas_analisadas=1,
            total_conformes=0,
            total_nao_conformes=1,
            score_confiabilidade=0.0,
        ),
        dados_extraidos=DadosContrato(
            locador_nome="CARLOS EDUARDO MENDES",
            locatario_nome="JOÃO PEDRO DA SILVA",
            endereco_imovel="Rua das Palmeiras, 120",
            valor_aluguel=2500.0,
            valor_condominio=450.0,
            valor_iptu=120.0,
            clausula_fundo_reserva="Locatário paga",
            indice_reajuste="IGP-M",
            prazo_meses=30,
            tipo_garantia="Caução e Fiador",
            clausula_reformas="Reparos pelo locatário",
            clausula_multa_rescisao="50% do restante",
        ),
        auditorias=[
            AvaliacaoClausula(
                clausula_nome="Caução em dinheiro e Fiador",
                status="Não Conforme",
                pontuacao=0.0,
                justificativa_simples="Dupla garantia é proibida.",
                fundamento_legal="Art. 37, parágrafo único, Lei nº 8.245/1991",
            )
        ],
    )
    mock_executar.return_value = mock_resultado

    with open(caminho_pdf_teste, "rb") as pdf_file:
        response = client.post(
            "/analisar-contrato",
            files={"file": ("contrato.pdf", pdf_file, "application/pdf")}
        )

    assert response.status_code == 200
    dados = response.json()
    assert dados["dados_extraidos"]["locatario_nome"] == "JOÃO PEDRO DA SILVA"
    assert len(dados["auditorias"]) == 1
    assert dados["auditorias"][0]["status"] == "Não Conforme"