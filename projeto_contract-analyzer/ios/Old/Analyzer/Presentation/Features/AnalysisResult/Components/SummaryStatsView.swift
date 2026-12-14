//
//  SummaryStatsView.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import SwiftUI

struct SummaryStatsView: View {
    let resumo: SummaryScore

    var body: some View {
        HStack(spacing: 8) {
            StatBoxView(title: "Analisadas", value: "\(resumo.totalClausulasAnalisadas)", color: .primary)
            StatBoxView(title: "Conformes", value: "\(resumo.totalConformes)", color: .green)
            StatBoxView(title: "Irregulares", value: "\(resumo.totalNaoConformes)", color: .red)
        }
    }
}

//#Preview {
//    SummaryStatsView()
//}
