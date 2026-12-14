//
//  DataContract.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import Foundation

struct DataContract: Codable, Equatable {
    let locadorNome: String?
    let locatarioNome: String?
    let enderecoImovel: String?
    let valorAluguel: Double?
    let valorCondominio: Double?
    let valorIptu: Double?
    let prazoMeses: Int?
    let tipoGarantia: String?
    
    enum CodingKeys: String, CodingKey {
        case locadorNome = "locador_nome"
        case locatarioNome = "locatario_nome"
        case enderecoImovel = "endereco_imovel"
        case valorAluguel = "valor_aluguel"
        case valorCondominio = "valor_condominio"
        case valorIptu = "valor_iptu"
        case prazoMeses = "prazo_meses"
        case tipoGarantia = "tipo_garantia"
    }
}
