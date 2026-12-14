//
//  ContractDetailsView.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import SwiftUI

public struct ContractDetailsView: View {
    let data: DataContract

    private var currencyFormatter: NumberFormatter {
        let formatter = NumberFormatter()
        formatter.numberStyle = .currency
        formatter.locale = Locale(identifier: "pt_BR")
        return formatter
    }

    init(data: DataContract) {
        self.data = data
    }

    public var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Resumo do Contrato")
                .font(.headline)

            LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible())], spacing: 12) {
                DetailCell(title: "LOCADOR", value: data.landlordName ?? "Não informado")
                DetailCell(title: "LOCATÁRIO", value: data.tenantName ?? "Não informado")
                DetailCell(
                    title: "VALOR DO ALUGUEL",
                    value: data.rentAmount != nil ? currencyFormatter.string(from: NSNumber(value: data.rentAmount!)) ?? "N/A" : "Não informado"
                )
                DetailCell(title: "PRAZO", value: data.termInMonths != nil ? "\(data.termInMonths!) meses" : "Não informado")
                DetailCell(title: "GARANTIA", value: data.securityType ?? "Não informada")
                DetailCell(title: "ENDEREÇO", value: data.propertyAddress ?? "Não informado")
            }
        }
    }
}
