//
//  SummaryScore.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import Foundation

struct SummaryScore: Codable, Equatable {
    let totalClausulasAnalisadas: Int
    let totalConformes: Int
    let totalNaoConformes: Int
    let scoreConfiabilidade: Double
    
    enum CodingKeys: String, CodingKey {
        case totalClausulasAnalisadas = "total_clausulas_analisadas"
        case totalConformes = "total_conformes"
        case totalNaoConformes = "total_nao_conformes"
        case scoreConfiabilidade = "score_confiabilidade"
    }
}
