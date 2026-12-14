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

                // Loading ou Botão de Seleção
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
                get: { viewModel.resultadoAnalise != nil },
                set: { if !$0 { viewModel.resultadoAnalise = nil } }
            )) {
                if let resultado = viewModel.resultadoAnalise {
                    DashboardView(resultado: resultado)
                }
            }
        }
    }
}
