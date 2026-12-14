//
//  ContractRepository.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import Foundation

protocol ContractRepositoryProtocol {
    func analisarContrato(pdfData: Data, fileName: String) async throws -> ContractAnalysisResult
}

final class ContractRepository: ContractRepositoryProtocol {
    private let networkService: NetworkServiceProtocol

    init(networkService: NetworkServiceProtocol = NetworkService()) {
        self.networkService = networkService
    }

    func analisarContrato(pdfData: Data, fileName: String) async throws -> ContractAnalysisResult {
        try await networkService.uploadContrato(pdfData: pdfData, fileName: fileName)
    }
}
