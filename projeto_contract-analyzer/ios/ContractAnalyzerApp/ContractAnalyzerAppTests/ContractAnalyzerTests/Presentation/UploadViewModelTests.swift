//
//  UploadViewModelTests.swift
//  ContractAnalyzerApp
//
//  Created by Leandro Carvalho on 28/09/26.
//

import XCTest
@testable import ContractAnalyzerApp

@MainActor
final class UploadViewModelTests: XCTestCase {
    private var sut: UploadViewModel!
    private var mockUseCase: MockAnalisarContratoUseCase!

    override func setUp() {
        super.setUp()
        mockUseCase = MockAnalisarContratoUseCase()
        sut = UploadViewModel(analyzeContractUseCase: mockUseCase)
    }

    override func tearDown() {
        sut = nil
        mockUseCase = nil
        super.tearDown()
    }

    func test_processarPDF_quandoSucesso_devePreencherResultadoAnaliseEAnularErro() async {
        // Given
        let expectedResult = ContractAnalysisResult.mock()
        mockUseCase.mockResult = expectedResult
        let dummyURL = FileManager.default.temporaryDirectory.appendingPathComponent("test.pdf")
        try? "dummy content".data(using: .utf8)?.write(to: dummyURL)

        // When
        sut.processarPDF(fileURL: dummyURL)
        
        // Pequena espera para execução da Task interna do ViewModel
        try? await Task.sleep(nanoseconds: 100_000_000)

        // Then
        XCTAssertTrue(mockUseCase.executeCalled)
        XCTAssertFalse(sut.isLoading)
        XCTAssertNotNil(sut.analysisResult)
        XCTAssertNil(sut.errorMessage)
        XCTAssertEqual(sut.analysisResult?.resume.reliabilityScore, expectedResult.resume.reliabilityScore)
    }

    func test_processarPDF_quandoUseCaseFalha_devePreencherMensagemDeErro() async {
        // Given
        mockUseCase.shouldFail = true
        let dummyURL = FileManager.default.temporaryDirectory.appendingPathComponent("test.pdf")
        try? "dummy content".data(using: .utf8)?.write(to: dummyURL)

        // When
        sut.processarPDF(fileURL: dummyURL)
        
        try? await Task.sleep(nanoseconds: 100_000_000)

        // Then
        XCTAssertTrue(mockUseCase.executeCalled)
        XCTAssertFalse(sut.isLoading)
        XCTAssertNil(sut.analysisResult)
        XCTAssertNotNil(sut.errorMessage)
        XCTAssertTrue(sut.errorMessage?.contains("Erro ao analisar o contrato") == true)
    }
}
