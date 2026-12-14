package com.example.contractanalyzerapp.domain.usecase

import com.example.contractanalyzerapp.data.network.ContractRepository
import com.example.contractanalyzerapp.domain.model.ContractAnalysisResult

class AnalyzeContractUseCase(
    private val repository: ContractRepository
) {
    suspend operator fun invoke(pdfBytes: ByteArray, fileName: String): ContractAnalysisResult {
        require(pdfBytes.isNotEmpty()) {
            "O arquivo PDF está vazio ou corrompido."
        }
        return repository.analisarContrato(pdfBytes = pdfBytes, fileName = fileName)
    }
}