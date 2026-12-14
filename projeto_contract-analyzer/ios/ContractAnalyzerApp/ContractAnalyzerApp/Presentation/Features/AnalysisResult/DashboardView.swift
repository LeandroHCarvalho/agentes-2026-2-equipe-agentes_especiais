//
//  DashboardView.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import SwiftUI

public struct DashboardView: View {
    @StateObject private var viewModel: DashboardViewModel

    public init(viewModel: DashboardViewModel) {
        _viewModel = StateObject(wrappedValue: viewModel)
    }

    public var body: some View {
        ScrollView {
            VStack(spacing: 20) {
                // Score Geral
                ScoreCardView(
                    score: viewModel.result.resume.reliabilityScore,
                    statusGeral: viewModel.result.resume.statusGeral
                )

                // Estatísticas Rápidas
                SummaryStatsView(resume: viewModel.result.resume)

                // Dados Extraídos do Contrato
                ContractDetailsView(data: viewModel.result.stractedData)

                Divider()
                    .padding(.vertical, 4)

                // Seção da Auditoria de Cláusulas
                VStack(alignment: .leading, spacing: 12) {
                    Text("Auditoria de Cláusulas")
                        .font(.title3.bold())

                    // Filtros Segmentados
                    Picker("Filtro", selection: $viewModel.selectedFilter) {
                        ForEach(StatusFilter.allCases) { filter in
                            Text(filter.rawValue).tag(filter)
                        }
                    }
                    .pickerStyle(.segmented)

                    // Lista de Cláusulas Auditadas
                    if viewModel.filteredClausulas.isEmpty {
                        ContentUnavailableView(
                            "Nenhuma cláusula encontrada",
                            systemImage: "doc.text.magnifyingglass",
                            description: Text("Tente alterar o filtro ou o termo de busca.")
                        )
                        .padding(.top, 20)
                    } else {
                        LazyVStack(spacing: 12) {
                            ForEach(viewModel.filteredClausulas) { item in
                                AuditCardView(item: item)
                            }
                        }
                    }
                }
            }
            .padding()
        }
        .navigationTitle("Resultado da Análise")
        .navigationBarTitleDisplayMode(.inline)
        .searchable(text: $viewModel.searchText, prompt: "Buscar em cláusulas e leis")
        .background(Color(uiColor: .systemGroupedBackground))
    }
}
