//
//  DashboardViewBuilder.swift
//  ContractAnalyzerApp
//
//  Created by Leandro Carvalho on 28/09/26.
//

import SwiftUI

@MainActor
public enum DashboardViewBuilder {
    static func build(result: ContractAnalysisResult) -> some View {
        let viewModel = DashboardViewModel(result: result)
        return DashboardView(viewModel: viewModel)
    }
}
