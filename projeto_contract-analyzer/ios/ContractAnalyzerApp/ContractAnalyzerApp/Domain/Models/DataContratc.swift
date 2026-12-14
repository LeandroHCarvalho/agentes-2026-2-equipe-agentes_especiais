//
//  DataContract.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import Foundation

struct DataContract: Codable, Equatable {
    let landlordName: String?
    let tenantName: String?
    let propertyAddress: String?
    let rentAmount: Double?
    let condoFee: Double?
    let propertyTax: Double?
    let termInMonths: Int?
    let securityType: String?
    let reserveFundClause: String?
    let adjustmentIndex: String?
    let reformsClause: String?
    let terminationPenaltyClause: String?
    
    enum CodingKeys: String, CodingKey {
        case landlordName = "locador_nome"
        case tenantName = "locatario_nome"
        case propertyAddress = "endereco_imovel"
        case rentAmount = "valor_aluguel"
        case condoFee = "valor_condominio"
        case propertyTax = "valor_iptu"
        case termInMonths = "prazo_meses"
        case securityType = "tipo_garantia"
        case reserveFundClause = "clausula_fundo_reserva"
        case adjustmentIndex = "indice_reajuste"
        case reformsClause = "clausula_reformas"
        case terminationPenaltyClause = "clausula_multa_rescisao"
    }
}
