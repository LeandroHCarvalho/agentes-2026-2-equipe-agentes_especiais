//
//  SummaryScore.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import Foundation

struct SummaryScore: Codable, Equatable {
    let totalClausesAnalyzed: Int
    let totalCompliant: Int
    let totalNonCompliant: Int
    let reliabilityScore: Double
    
    enum CodingKeys: String, CodingKey {
        case totalClausesAnalyzed = "total_clausulas_analisadas"
        case totalCompliant = "total_conformes"
        case totalNonCompliant = "total_nao_conformes"
        case reliabilityScore = "score_confiabilidade"
    }
    
    public var statusGeral: String {
            switch reliabilityScore {
            case 9.0...10.0:
                return "Sem risco"
            case 7.0..<9.0:
                return "Risco Baixo"
            case 5.0..<7.0:
                return "Risco Médio"
            default:
                return "Risco Alto"
            }
        }
}
