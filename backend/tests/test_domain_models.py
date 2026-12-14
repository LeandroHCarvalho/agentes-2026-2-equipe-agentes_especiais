import pytest
from pydantic import ValidationError
from app.domain.models import DadosContrato, AvaliacaoClausula

def test_criar_dados_contrato_valido():
    dados = DadosContrato(
        locador_nome="Carlos Mendes",
        locatario_nome="João Silva",
        endereco_imovel="Rua das Flores, 123",
        valor_aluguel=2500.0,
        valor_condominio=400.0,
        valor_iptu=100.0,
        clausula_fundo_reserva="Locatário paga",
        indice_reajuste="IGP-M",
        prazo_meses=30,
        tipo_garantia="Caução e Fiador",
        clausula_reformas="Reparos pelo locatário",
        clausula_multa_rescisao="50% do restante"
    )
    
    assert dados.locatario_nome == "João Silva"
    assert dados.valor_aluguel == 2500.0
    assert dados.prazo_meses == 30

def test_criar_dados_contrato_tipagem_invalida():
    # Deve falhar se passarmos um tipo incompatível (ex: texto no lugar de int/float)
    with pytest.raises(ValidationError):
        DadosContrato(
            locador_nome="Carlos Mendes",
            locatario_nome="João Silva",
            endereco_imovel="Rua das Flores, 123",
            valor_aluguel="DUIS MIL E QUINHENTOS",  # Invalido para float
            valor_condominio=400.0,
            valor_iptu=100.0,
            clausula_fundo_reserva="Locatário paga",
            indice_reajuste="IGP-M",
            prazo_meses="Trinta",  # Invalido para int
            tipo_garantia="Caução e Fiador",
            clausula_reformas="Reparos pelo locatário",
            clausula_multa_rescisao="50% do restante"
        )

def test_criar_avaliacao_clausula_valida():
    avaliacao = AvaliacaoClausula(
        clausula_nome="Garantia",
        status="Irregular",
        pontuacao=0.0,
        justificativa_simples="Dupla garantia é vedada.",
        fundamento_legal="Artigo 37, parágrafo único"
    )
    assert avaliacao.status == "Irregular"