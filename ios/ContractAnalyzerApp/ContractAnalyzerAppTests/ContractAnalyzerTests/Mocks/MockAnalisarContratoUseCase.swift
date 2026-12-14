//
//  MockAnalisarContratoUseCase.swift
//  ContractAnalyzerApp
//
//  Created by Leandro Carvalho on 28/09/26.
//

import Foundation
@testable import ContractAnalyzerApp

final class MockAnalisarContratoUseCase: AnalyzeContractUseCaseProtocol {
    var shouldFail = false
    var executeCalled = false
    var mockResult: ContractAnalysisResult?

    func execute(pdfData: Data, fileName: String) async throws -> ContractAnalysisResult {
        executeCalled = true
        
        if shouldFail {
            throw NSError(domain: "TestError", code: 400, userInfo: [NSLocalizedDescriptionKey: "Erro simulado no UseCase."])
        }
        
        return mockResult ?? ContractAnalysisResult.mock()
    }
}

// Extensão utilitária de mock para facilidade nos testes
extension ContractAnalysisResult {
    static func mock() -> ContractAnalysisResult {
        ContractAnalysisResult(
            resume: SummaryScore(
                totalClausesAnalyzed: 2,
                totalCompliant: 1,
                totalNonCompliant: 1,
                reliabilityScore: 7.5
            ),
            stractedData: DataContract(
                landlordName: "João da Silva",
                tenantName: "Maria Souza",
                propertyAddress: "Rua das Flores, 123",
                rentAmount: 2500.0,
                condoFee: 500.0,
                propertyTax: 198.63,
                termInMonths: 30,
                securityType: "Caução"
            ),
            audits: [
                EvaluationClause(
                    clauseName: "Cláusula 1 - Valor e Reajuste",
                    status: "Conforme",
                    point: 8.0,
                    simpleJustification: "Reajuste anual pelo IPCA de acordo com a Lei do Inquilinato.",
                    legalBasis: "Art. 18 da Lei 8.245/91"
                ),
                EvaluationClause(
                    clauseName: "Cláusula 5 - Multa Rescisória",
                    status: "Irregular",
                    point: 1.0,
                    simpleJustification: "Cobrança de multa integral independente do tempo cumprido.",
                    legalBasis: "Art. 4º da Lei 8.245/91"
                )
            ]
        )
    }
}
