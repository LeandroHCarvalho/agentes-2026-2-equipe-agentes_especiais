package com.example.contractanalyzerapp.domain.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class ContractAnalysisResult(
    @SerialName("resumo")
    val resume: SummaryScore,
    @SerialName("dados_extraidos")
    val extractedData: DataContract,
    @SerialName("auditorias")
    val audits: List<EvaluationClause>
)

@Serializable
data class SummaryScore(
    @SerialName("total_clausulas_analisadas")
    val totalClausesAnalyzed: Int,
    @SerialName("total_conformes")
    val totalCompliant: Int,
    @SerialName("total_nao_conformes")
    val totalNonCompliant: Int,
    @SerialName("score_confiabilidade")
    val reliabilityScore: Double
) {
    val statusGeral: String
        get() = when {
            reliabilityScore >= 9.0 -> "Sem risco"
            reliabilityScore >= 7.0 -> "Risco Baixo"
            reliabilityScore >= 5.0 -> "Risco Médio"
            else -> "Risco Alto"
        }
}

@Serializable
data class DataContract(
    @SerialName("locador_nome")
    val landlordName: String? = null,
    @SerialName("locatario_nome")
    val tenantName: String? = null,
    @SerialName("endereco_imovel")
    val propertyAddress: String? = null,
    @SerialName("valor_aluguel")
    val rentAmount: Double? = null,
    @SerialName("valor_condominio")
    val condoFee: Double? = null,
    @SerialName("valor_iptu")
    val propertyTax: Double? = null,
    @SerialName("prazo_meses")
    val termInMonths: Int? = null,
    @SerialName("tipo_garantia")
    val securityType: String? = null,
    @SerialName("clausula_fundo_reserva")
    val reserveFundClause: String? = null,
    @SerialName("indice_reajuste")
    val adjustmentIndex: String? = null,
    @SerialName("clausula_reformas")
    val reformsClause: String? = null,
    @SerialName("clausula_multa_rescisao")
    val terminationPenaltyClause: String? = null
)

@Serializable
data class EvaluationClause(
    @SerialName("clausula_nome")
    val clauseName: String,
    @SerialName("status")
    val status: String,
    @SerialName("pontuacao")
    val point: Double,
    @SerialName("justificativa_simples")
    val simpleJustification: String,
    @SerialName("fundamento_legal")
    val legalBasis: String? = null
) {
    val isConforme: Boolean
        get() = status.equals("Conforme", ignoreCase = true)
}