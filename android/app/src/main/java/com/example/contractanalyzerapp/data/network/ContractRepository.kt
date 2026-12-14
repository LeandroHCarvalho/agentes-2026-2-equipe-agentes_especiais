package com.example.contractanalyzerapp.data.network

import com.example.contractanalyzerapp.domain.model.ContractAnalysisResult
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.MultipartBody
import okhttp3.RequestBody.Companion.toRequestBody

interface ContractRepository {
    suspend fun analisarContrato(pdfBytes: ByteArray, fileName: String): ContractAnalysisResult
}

class ContractRepositoryImpl(
    private val apiService: ContractApiService = ApiClientProvider.service
) : ContractRepository {

    override suspend fun analisarContrato(
        pdfBytes: ByteArray,
        fileName: String
    ): ContractAnalysisResult {
        val requestBody = pdfBytes.toRequestBody("application/pdf".toMediaType())
        val multipartPart = MultipartBody.Part.createFormData(
            name = "file",
            filename = fileName,
            body = requestBody
        )
        return apiService.analisarContrato(multipartPart)
    }
}