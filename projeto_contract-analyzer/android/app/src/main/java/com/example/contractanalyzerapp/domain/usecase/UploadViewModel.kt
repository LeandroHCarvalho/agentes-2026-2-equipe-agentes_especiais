package com.example.contractanalyzerapp.ui.upload

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.contractanalyzerapp.data.network.ContractRepositoryImpl
import com.example.contractanalyzerapp.domain.model.ContractAnalysisResult
import com.example.contractanalyzerapp.domain.usecase.AnalyzeContractUseCase
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

data class UploadUiState(
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    val analysisResult: ContractAnalysisResult? = null
)

class UploadViewModel(
    private val analyzeContractUseCase: AnalyzeContractUseCase = AnalyzeContractUseCase(
        ContractRepositoryImpl()
    )
) : ViewModel() {

    private val _uiState = MutableStateFlow(UploadUiState())
    val uiState: StateFlow<UploadUiState> = _uiState.asStateFlow()

    fun processarPdf(pdfBytes: ByteArray, fileName: String) {
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, errorMessage = null) }
            runCatching {
                analyzeContractUseCase(pdfBytes = pdfBytes, fileName = fileName)
            }.onSuccess { result ->
                _uiState.update { it.copy(isLoading = false, analysisResult = result) }
            }.onFailure { error ->
                _uiState.update {
                    it.copy(
                        isLoading = false,
                        errorMessage = "Erro ao analisar o contrato: ${error.localizedMessage ?: "Erro desconhecido"}"
                    )
                }
            }
        }
    }

    fun consumirResultado() {
        _uiState.update { it.copy(analysisResult = null) }
    }

    fun limparErro() {
        _uiState.update { it.copy(errorMessage = null) }
    }
}