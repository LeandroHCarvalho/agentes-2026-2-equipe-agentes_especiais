//
//  ContractRepository.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import Foundation

protocol ContractRepositoryProtocol: Sendable {
    func analisarContrato(pdfData: Data, fileName: String) async throws -> ContractAnalysisResult
}

public final class ContractRepository: ContractRepositoryProtocol {
    private let networkService: NetworkServiceProtocol

    public init(networkService: NetworkServiceProtocol = NetworkService()) {
        self.networkService = networkService
    }

    func analisarContrato(pdfData: Data, fileName: String) async throws -> ContractAnalysisResult {
        let endpoint = APIEndpoint.analisarContrato(pdfData: pdfData, fileName: fileName)
        let resultado: ContractAnalysisResult = try await networkService.request(endpoint)
        return resultado
    }
}
