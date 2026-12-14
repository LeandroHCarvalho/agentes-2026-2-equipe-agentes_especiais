//
//  EvaluationClause.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import Foundation

struct EvaluationClause: Codable, Identifiable, Equatable {
    var id: String { clauseName }
    let clauseName: String
    let status: String
    let point: Double
    let justificativaSimples: String
    let fundamentoLegal: String?
    
    var isConforme: Bool {
        status.caseInsensitiveCompare("Conforme") == .orderedSame
    }
    
    enum CodingKeys: String, CodingKey {
        case clauseName = "clausula_nome"
        case status
        case point = "pontuacao"
        case justificativaSimples = "justificativa_simples"
        case fundamentoLegal = "fundamento_legal"
    }
}
