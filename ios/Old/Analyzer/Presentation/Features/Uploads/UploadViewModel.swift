//
//  UploadViewModel.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import Foundation
public import Combine

@MainActor
final class UploadViewModel: ObservableObject {
    @Published var isLoading = false
    @Published var errorMessage: String?
    @Published var resultadoAnalise: ContractAnalysisResult?

    private let analyzeContractUseCase: AnalyzeContractUseCaseProtocol

    init(analyzeContractUseCase: AnalyzeContractUseCaseProtocol) {
        self.analyzeContractUseCase = analyzeContractUseCase
    }

    func processarPDF(fileURL: URL) {
        isLoading = true
        errorMessage = nil

        Task {
            do {
                guard fileURL.startAccessingSecurityScopedResource() else {
                    throw NSError(domain: "SecurityScopedError", code: -1, userInfo: [NSLocalizedDescriptionKey: "Acesso negado ao arquivo selecionado."])
                }
                defer { fileURL.stopAccessingSecurityScopedResource() }

                let data = try Data(contentsOf: fileURL)
                let resultado = try await analyzeContractUseCase.execute(pdfData: data, fileName: fileURL.lastPathComponent)

                self.resultadoAnalise = resultado
            } catch {
                self.errorMessage = "Erro ao analisar o contrato: \(error.localizedDescription)"
            }
            self.isLoading = false
        }
    }
}
