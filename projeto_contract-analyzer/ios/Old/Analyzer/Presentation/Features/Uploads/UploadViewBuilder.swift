//
//  UploadViewBuilder.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import SwiftUI

@MainActor
public enum UploadViewBuilder {
    public static func build() -> some View {
        let networkService = NetworkService()
        let repository = ContractRepository(networkService: networkService)
        let useCase = AnalyzeContractUseCase(repository: repository)
        let viewModel = UploadViewModel(analyzeContractUseCase: useCase)
        
        return UploadView(viewModel: viewModel)
    }
}
