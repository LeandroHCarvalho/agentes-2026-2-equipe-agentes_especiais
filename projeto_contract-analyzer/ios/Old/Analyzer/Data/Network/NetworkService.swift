//
//  NetworkService.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import Foundation

protocol NetworkServiceProtocol {
    func uploadContrato(pdfData: Data, fileName: String) async throws -> ContractAnalysisResult
}

final class NetworkService: NetworkServiceProtocol {
    private let baseURL: String
    
    init(baseURL: String = "http://127.0.0.1:8000") {
        self.baseURL = baseURL
    }
    
    func uploadContrato(pdfData: Data, fileName: String) async throws -> ContractAnalysisResult {
        guard let url = URL(string: "\(baseURL)/analisar-contrato") else {
            throw URLError(.badURL)
        }
        
        let boundary = "Boundary-\(UUID().uuidString)"
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("multipart/form-data; boundary=\(boundary)", forHTTPHeaderField: "Content-Type")
        
        var body = Data()
        body.append("--\(boundary)\r\n".data(using: .utf8)!)
        body.append("Content-Disposition: form-data; name=\"file\"; filename=\"\(fileName)\"\r\n".data(using: .utf8)!)
        body.append("Content-Type: application/pdf\r\n\r\n".data(using: .utf8)!)
        body.append(pdfData)
        body.append("\r\n".data(using: .utf8)!)
        body.append("--\(boundary)--\r\n".data(using: .utf8)!)
        
        request.httpBody = body
        
        let (data, response) = try await URLSession.shared.data(for: request)
        
        guard let httpResponse = response as? HTTPURLResponse, (200...299).contains(httpResponse.statusCode) else {
            throw URLError(.badServerResponse)
        }
        
        let decoder = JSONDecoder()
        return try decoder.decode(ContractAnalysisResult.self, from: data)
    }
}
