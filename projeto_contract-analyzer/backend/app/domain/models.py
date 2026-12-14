from pydantic import BaseModel, Field

class DadosContrato(BaseModel):
    locador_nome: str = Field(description="Nome completo do LOCADOR")
    locatario_nome: str = Field(description="Nome completo do LOCATÁRIO")
    endereco_imovel: str = Field(description="Endereço completo do imóvel")
    valor_aluguel: float = Field(description="Valor mensal do aluguel")
    valor_condominio: float = Field(description="Valor da taxa de condomínio")
    valor_iptu: float = Field(description="Valor do IPTU")
    clausula_fundo_reserva: str = Field(description="Cláusula de Fundo de Reserva e taxa extraordinária")
    indice_reajuste: str = Field(description="Índice de reajuste (ex: IGP-M, IPCA)")
    prazo_meses: int = Field(description="Prazo de duração em meses")
    tipo_garantia: str = Field(description="Garantias exigidas no contrato")
    clausula_reformas: str = Field(description="Responsabilidade por benfeitorias e reformas")
    clausula_multa_rescisao: str = Field(description="Regras e proporcionalidade da multa rescisória")

class AvaliacaoClausula(BaseModel):
    clausula_nome: str = Field(description="Nome do tópico ou cláusula analisada")
    status: str = Field(description="'Conforme' para dentro da lei, 'Não Conforme' para irregularidades")
    pontuacao: float = Field(description="Nota de 0.0 a 10.0 (10.0 se Conforme, < 5.0 se Não Conforme)")
    justificativa_simples: str = Field(description="Explicação sucinta sobre a conformidade ou vício encontrado")
    fundamento_legal: str = Field(description="Artigo ou lei correspondente da base legal fornecida")

class ResumoScore(BaseModel):
    total_clausulas_analisadas: int = Field(description="Total de cláusulas avaliadas")
    total_conformes: int = Field(description="Total de cláusulas regulares")
    total_nao_conformes: int = Field(description="Total de cláusulas com vícios/ilegalidades")
    score_confiabilidade: float = Field(description="Média percentual ponderada de 0.0% a 100.0%")

# Modelo agrupador atualizado para a resposta da API
class ResultadoAnaliseContrato(BaseModel):
    resumo: ResumoScore
    dados_extraidos: DadosContrato
    auditorias: list[AvaliacaoClausula]