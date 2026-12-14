//
//  ContractAnalysisResult.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import Foundation

struct ContractAnalysisResult: Codable, Equatable {
    let resumo: SummaryScore
    let dadosExtraidos: DataContract
    let auditorias: [EvaluationClause]
    
    enum CodingKeys: String, CodingKey {
        case resumo
        case dadosExtraidos = "dados_extraidos"
        case auditorias
    }
}
