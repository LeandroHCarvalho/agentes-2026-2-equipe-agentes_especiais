//
//  DashboardViewModelTests.swift
//  ContractAnalyzerApp
//
//  Created by Leandro Carvalho on 28/09/26.
//

import XCTest
@testable import ContractAnalyzerApp

@MainActor
final class DashboardViewModelTests: XCTestCase {
    private var sut: DashboardViewModel!

    override func setUp() {
        super.setUp()
        let mockResult = ContractAnalysisResult.mock()
        sut = DashboardViewModel(result: mockResult)
    }

    override func tearDown() {
        sut = nil
        super.tearDown()
    }

    func test_filteredClausulas_filtroTodas_deveRetornarTodasAsClausulas() {
        sut.selectedFilter = .all
        XCTAssertEqual(sut.filteredClausulas.count, 2)
    }

    func test_filteredClausulas_filtroConformes_deveRetornarApenasConformes() {
        sut.selectedFilter = .conform
        XCTAssertEqual(sut.filteredClausulas.count, 1)
        XCTAssertTrue(sut.filteredClausulas.allSatisfy { $0.isConforme })
    }

    func test_filteredClausulas_filtroIrregulares_deveRetornarApenasIrregulares() {
        sut.selectedFilter = .nonConform
        XCTAssertEqual(sut.filteredClausulas.count, 1)
        XCTAssertFalse(sut.filteredClausulas.first?.isConforme ?? true)
    }

    func test_filteredClausulas_buscaTextual_deveFiltrarPorNomeOuLei() {
        sut.searchText = "Multa"
        XCTAssertEqual(sut.filteredClausulas.count, 1)
        XCTAssertEqual(sut.filteredClausulas.first?.clauseName, "Cláusula 5 - Multa Rescisória")
    }
}
