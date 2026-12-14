//
//  ContractAnalysisResult.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import Foundation

struct ContractAnalysisResult: Codable, Equatable {
    let resume: SummaryScore
    let stractedData: DataContract
    let audits: [EvaluationClause]
    
    enum CodingKeys: String, CodingKey {
        case resume = "resumo"
        case stractedData = "dados_extraidos"
        case audits = "auditorias"
    }
}

