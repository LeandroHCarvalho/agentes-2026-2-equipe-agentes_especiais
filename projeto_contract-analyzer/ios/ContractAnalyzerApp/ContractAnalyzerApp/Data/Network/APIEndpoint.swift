//
//  APIEndpoint.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import Foundation

public enum APIEndpoint {
    case analisarContrato(pdfData: Data, fileName: String)

//    public var baseURL: URL {
//        // Altere para a URL base da sua API backend (ex: OpenAI API, Claude API ou backend próprio)
//        guard let url = URL(string: "https://api.seubackend.com/v1") else {
//            fatalError("URL Base inválida")
//        }
//        return url
//    }
    
    public var baseURL: URL {
        // Usar '127.0.0.1' ou 'localhost' NÃO funciona no Simulator para acessar a máquina hospedeira
        // O alias 'http://127.0.0.1:8080' ou 'http://localhost:8080' dentro do simulador refere-se ao próprio dispositivo virtual.
        guard let url = URL(string: "http://127.0.0.1:8000") else { // ou http://localhost:8080/v1
            fatalError("URL Base inválida")
        }
        return url
    }

    public var path: String {
            switch self {
            case .analisarContrato:
                return "/analisar-contrato"
            }
        }

        public var method: String {
            switch self {
            case .analisarContrato:
                return "POST"
            }
        }

        public var request: URLRequest? {
            guard let url = URL(string: "\(baseURL)\(path)") else {
                return nil
            }

            var urlRequest = URLRequest(url: url)
            urlRequest.httpMethod = method
            urlRequest.timeoutInterval = 60.0

            switch self {
            case .analisarContrato(let fileData, let fileName):
                let boundary = "Boundary-\(UUID().uuidString)"
                urlRequest.setValue("multipart/form-data; boundary=\(boundary)", forHTTPHeaderField: "Content-Type")
                urlRequest.httpBody = createMultipartBody(fileData: fileData, fileName: fileName, boundary: boundary)
            }

            return urlRequest
        }

        private func createMultipartBody(fileData: Data, fileName: String, boundary: String) -> Data {
            var body = Data()
            let lineBreak = "\r\n"

            body.append("--\(boundary)\(lineBreak)".data(using: .utf8)!)
            body.append("Content-Disposition: form-data; name=\"file\"; filename=\"\(fileName)\"\(lineBreak)".data(using: .utf8)!)
            body.append("Content-Type: application/pdf\(lineBreak)\(lineBreak)".data(using: .utf8)!)
            body.append(fileData)
            body.append("\(lineBreak)".data(using: .utf8)!)
            body.append("--\(boundary)--\(lineBreak)".data(using: .utf8)!)

            return body
        }
    }
