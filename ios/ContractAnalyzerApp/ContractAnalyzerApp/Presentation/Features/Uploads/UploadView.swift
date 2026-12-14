//
//  UploadView.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import SwiftUI
import UniformTypeIdentifiers

public struct UploadView: View {
    @StateObject private var viewModel: UploadViewModel
    @State private var showFileImporter = false

    init(viewModel: UploadViewModel) {
        _viewModel = StateObject(wrappedValue: viewModel)
    }

    public var body: some View {
        NavigationStack {
            VStack(spacing: 24) {
                Spacer()

                // Header / Ícone
                VStack(spacing: 12) {
                    Image(systemName: "doc.text.magnifyingglass")
                        .font(.system(size: 64))
                        .foregroundColor(.accentColor)

                    Text("Analisador de Contratos")
                        .font(.title2.bold())

                    Text("Selecione um contrato residencial em formato PDF para realizar a auditoria legal automática.")
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                        .multilineTextAlignment(.center)
                        .padding(.horizontal, 24)
                }

                Spacer()

                // Loading ou Botões de Seleção
                if viewModel.isLoading {
                    VStack(spacing: 16) {
                        ProgressView()
                            .scaleEffect(1.3)
                        Text("Analisando cláusulas e legislação...")
                            .font(.footnote)
                            .foregroundColor(.secondary)
                    }
                    .padding()
                } else {
                    VStack(spacing: 12) {
                        Button(action: {
                            showFileImporter = true
                        }) {
                            Label("Selecionar Contrato PDF", systemImage: "arrow.up.doc.fill")
                                .font(.headline)
                                .frame(maxWidth: .infinity)
                                .padding()
                                .background(Color.accentColor)
                                .foregroundColor(.white)
                                .cornerRadius(12)
                        }

                        // Botão de teste para carregar o arquivo local
                        Button(action: simularUploadExemplo) {
                            Label("Usar Contrato de Exemplo", systemImage: "doc.fill")
                                .font(.subheadline.weight(.semibold))
                                .frame(maxWidth: .infinity)
                                .padding(.vertical, 12)
                                .background(Color.secondary.opacity(0.15))
                                .foregroundColor(.primary)
                                .cornerRadius(12)
                        }
                    }
                    .padding(.horizontal, 24)
                }

                Spacer()
            }
            .navigationTitle("Início")
            .navigationBarTitleDisplayMode(.inline)
            .fileImporter(
                isPresented: $showFileImporter,
                allowedContentTypes: [.pdf],
                allowsMultipleSelection: false
            ) { result in
                switch result {
                case .success(let urls):
                    if let selectedURL = urls.first {
                        viewModel.processarPDF(fileURL: selectedURL)
                    }
                case .failure(let error):
                    viewModel.errorMessage = "Falha ao selecionar arquivo: \(error.localizedDescription)"
                }
            }
            .alert("Erro", isPresented: .constant(viewModel.errorMessage != nil), actions: {
                Button("OK") { viewModel.errorMessage = nil }
            }, message: {
                Text(viewModel.errorMessage ?? "")
            })
            .navigationDestination(isPresented: Binding(
                get: { viewModel.analysisResult != nil },
                set: { if !$0 { viewModel.analysisResult = nil } }
            )) {
                if let result = viewModel.analysisResult {
                    DashboardViewBuilder.build(result: result)
                }
            }
        }
    }

    // Método para ler o PDF da pasta Resources no Bundle
    private func simularUploadExemplo() {
        guard let fileURL = Bundle.main.url(forResource: "contrato_exemplo", withExtension: "pdf") else {
            viewModel.errorMessage = "Arquivo contrato_exemplo.pdf não foi encontrado no Target."
            return
        }
        viewModel.processarPDF(fileURL: fileURL)
    }
}
