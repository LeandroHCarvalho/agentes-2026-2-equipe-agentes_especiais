//
//  AnalyzeContractUseCase.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import Foundation

protocol AnalyzeContractUseCaseProtocol: Sendable {
    func execute(pdfData: Data, fileName: String) async throws -> ContractAnalysisResult
}

public final class AnalyzeContractUseCase: AnalyzeContractUseCaseProtocol {
    private let repository: ContractRepositoryProtocol

    init(repository: ContractRepositoryProtocol) {
        self.repository = repository
    }

    func execute(pdfData: Data, fileName: String) async throws -> ContractAnalysisResult {
        // Validação preventiva antes de acionar a rede
        guard !pdfData.isEmpty else {
            throw NSError(
                domain: "AnalisarContratoUseCase",
                code: 400,
                userInfo: [NSLocalizedDescriptionKey: "O arquivo PDF está vazio ou corrompido."]
            )
        }

        return try await repository.analisarContrato(pdfData: pdfData, fileName: fileName)
    }
}
