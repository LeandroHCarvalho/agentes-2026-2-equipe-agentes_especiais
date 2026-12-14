import pytest
from app.infrastructure.retrieval.legal_retrieval import LegalRetrievalService

@pytest.fixture
def retrieval_service():
    return LegalRetrievalService()

def test_buscar_fundamento_dupla_garantia(retrieval_service):
    # Busca por termos relacionados à vedação de dupla garantia
    resultados = retrieval_service.buscar_fundamento_legal("dupla garantia caução fiador cumulação", top_k=1)
    
    assert len(resultados) == 1
    assert resultados[0]["item"]["id"] == "art_37_dupla_garantia"
    assert resultados[0]["score"] > 0.0

def test_buscar_fundamento_multa_rescisoria(retrieval_service):
    # Busca por termos de multa e proporcionalidade
    resultados = retrieval_service.buscar_fundamento_legal("multa rescisao proporcionalidade tempo cumprido", top_k=1)
    
    assert len(resultados) == 1
    assert resultados[0]["item"]["id"] == "art_4_multa_proporcional"

def test_buscar_fundamento_obras_estruturais(retrieval_service):
    # Busca por termos de reformas e despesas extraordinárias
    resultados = retrieval_service.buscar_fundamento_legal("obras reformas estruturais fundo reserva", top_k=1)
    
    assert len(resultados) == 1
    assert resultados[0]["item"]["id"] == "art_22_obrigacoes_locador"