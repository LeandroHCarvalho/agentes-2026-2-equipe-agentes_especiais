//
//  ContractDetailsView.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import SwiftUI

struct ContractDetailsView: View {
    let dados: DataContract

    private var formatter: NumberFormatter {
        let f = NumberFormatter()
        f.numberStyle = .currency
        f.locale = Locale(identifier: "pt_BR")
        return f
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Resumo do Contrato")
                .font(.headline)

            LazyVGrid(columns: [GridItem(.flexible()), GridItem(.flexible())], spacing: 12) {
                DetailCell(title: "LOCADOR", value: dados.locadorNome ?? "N/A")
                DetailCell(title: "LOCATÁRIO", value: dados.locatarioNome ?? "N/A")
                DetailCell(title: "ALUGUEL", value: dados.valorAluguel != nil ? formatter.string(from: NSNumber(value: dados.valorAluguel!)) ?? "N/A" : "N/A")
                DetailCell(title: "PRAZO", value: dados.prazoMeses != nil ? "\(dados.prazoMeses!) meses" : "N/A")
                DetailCell(title: "GARANTIA", value: dados.tipoGarantia ?? "N/A")
                DetailCell(title: "ENDEREÇO", value: dados.enderecoImovel ?? "N/A")
            }
        }
    }
}

//#Preview {
//    ContractDetailsView()
//}
