//
//  AnalyzeContractUseCase.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import Foundation

protocol AnalyzeContractUseCaseProtocol {
    func execute(pdfData: Data, fileName: String) async throws -> ContractAnalysisResult
}

final class AnalyzeContractUseCase: AnalyzeContractUseCaseProtocol {
    private let repository: ContractRepositoryProtocol

    init(repository: ContractRepositoryProtocol = ContractRepository()) {
        self.repository = repository
    }

    func execute(pdfData: Data, fileName: String) async throws -> ContractAnalysisResult {
        try await repository.analisarContrato(pdfData: pdfData, fileName: fileName)
    }
}
