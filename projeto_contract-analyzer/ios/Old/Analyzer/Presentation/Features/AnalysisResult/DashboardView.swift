//
//  DashboardView.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import SwiftUI

struct DashboardView: View {
    let resultado: ContractAnalysisResult
    
    var body: some View {
        ScrollView {
            VStack(spacing: 20) {
                // Header com Score e Métricas
                HStack(spacing: 12) {
                    ScoreCardView(score: resultado.resumo.scoreConfiabilidade)
                    SummaryStatsView(resumo: resultado.resumo)
                }
                .padding(.horizontal)
                
                // Dados Extraídos do Contrato
                ContractDetailsView(dados: resultado.dadosExtraidos)
                    .padding(.horizontal)
                
                // Lista de Auditorias de Cláusulas
                VStack(alignment: .leading, spacing: 12) {
                    Text("Auditoria de Cláusulas")
                        .font(.title3.bold())
                        .padding(.horizontal)
                    
                    ForEach(resultado.auditorias) { item in
                        AuditCardView(item: item)
                            .padding(.horizontal)
                    }
                }
            }
            .padding(.vertical)
        }
        .background(Color(uiColor: .systemGroupedBackground))
        .navigationTitle("Análise do Contrato")
        .navigationBarTitleDisplayMode(.inline)
    }
}

//#Preview {
//    DashboardView()
//}
