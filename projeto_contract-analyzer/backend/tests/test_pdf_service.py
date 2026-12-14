import os
import pytest
from app.infrastructure.documents.pdf_service import ler_pdf
from tests.fixtures.generate_fixture import gerar_contrato_sintetico_pdf

@pytest.fixture(scope="module")
def caminho_pdf_teste(tmp_path_factory):
    # Cria um PDF temporário para garantir reprodutibilidade nos testes
    pasta_temp = tmp_path_factory.mktemp("dados")
    caminho_pdf = os.path.join(pasta_temp, "contrato_teste.pdf")
    gerar_contrato_sintetico_pdf(caminho_pdf)
    return caminho_pdf

def test_ler_pdf_sucesso(caminho_pdf_teste):
    # Executa a leitura
    texto = ler_pdf(caminho_pdf_teste)
    
    # Validações
    assert isinstance(texto, str)
    assert len(texto) > 0
    assert "LOCADOR" in texto
    assert "LOCATÁRIO" in texto
    assert "CARLOS EDUARDO MENDES" in texto