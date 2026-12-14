//
//  DashboardViewModel.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import Foundation
import Combine

public enum StatusFilter: String, CaseIterable, Identifiable {
    case all = "Todas"
    case conform = "Conformes"
    case nonConform = "Irregulares"

    public var id: String { self.rawValue }
}

@MainActor
public final class DashboardViewModel: ObservableObject {
    @Published private(set) var result: ContractAnalysisResult
    @Published public var searchText: String = ""
    @Published public var selectedFilter: StatusFilter = .all

    init(result: ContractAnalysisResult) {
        self.result = result
    }

    var filteredClausulas: [EvaluationClause] {
        result.audits.filter { audits in
            let matchesSearch = searchText.isEmpty ||
            audits.clauseName.localizedCaseInsensitiveContains(searchText) ||
            audits.simpleJustification.localizedCaseInsensitiveContains(searchText) ||
                (audits.legalBasis?.localizedCaseInsensitiveContains(searchText) ?? false)

            let matchesFilter: Bool
            switch selectedFilter {
            case .all:
                matchesFilter = true
            case .conform:
                matchesFilter = audits.isConforme
            case .nonConform:
                matchesFilter = audits.isConforme
            }

            return matchesSearch && matchesFilter
        }
    }
}
