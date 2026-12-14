//
//  NetworkService.swift
//  Analyzer
//
//  Created by Leandro Carvalho on 28/09/26.
//

import Foundation

public protocol NetworkServiceProtocol: Sendable {
    func request<T: Decodable>(_ endpoint: APIEndpoint) async throws -> T
}

public enum NetworkError: LocalizedError {
    case invalidURLRequest
    case invalidResponse
    case httpError(statusCode: Int, message: String?)
    case decodingError(Error)
    case unknown(Error)

    public var errorDescription: String? {
        switch self {
        case .invalidURLRequest:
            return "Não foi possível construir a requisição HTTP."
        case .invalidResponse:
            return "Resposta do servidor inválida."
        case .httpError(let statusCode, let message):
            if let message, !message.isEmpty {
                return "Erro no servidor (\(statusCode)): \(message)"
            }
            return "Erro no servidor (Código: \(statusCode))."
        case .decodingError(let error):
            return "Falha ao processar os dados recebidos: \(error.localizedDescription)"
        case .unknown(let error):
            return error.localizedDescription
        }
    }
}

public final class NetworkService: NetworkServiceProtocol {
    private let session: URLSession

    public init(session: URLSession = .shared) {
        self.session = session
    }

    public func request<T: Decodable>(_ endpoint: APIEndpoint) async throws -> T {
        // 1. Obtém a URLRequest a partir da propriedade 'request' do APIEndpoint
        guard let urlRequest = endpoint.request else {
            throw NetworkError.invalidURLRequest
        }

        let (data, response): (Data, URLResponse)
        do {
            (data, response) = try await session.data(for: urlRequest)
        } catch {
            throw NetworkError.unknown(error)
        }

        guard let httpResponse = response as? HTTPURLResponse else {
            throw NetworkError.invalidResponse
        }

        // 2. Trata erros HTTP capturando a mensagem de erro da API se houver
        guard (200...299).contains(httpResponse.statusCode) else {
            let apiErrorMessage = String(data: data, encoding: .utf8)
            throw NetworkError.httpError(statusCode: httpResponse.statusCode, message: apiErrorMessage)
        }
        
        if let jsonString = String(data: data, encoding: .utf8) {
            print("📥 JSON RECEBIDO DO FASTAPI:\n\(jsonString)")
        }

        // 3. Decodificação do JSON retornado pelo FastAPI
        do {
            let decoder = JSONDecoder()
//            decoder.keyDecodingStrategy = .convertFromSnakeCase
            decoder.dateDecodingStrategy = .iso8601
            return try decoder.decode(T.self, from: data)
        } catch {
            print("❌ ERRO DE DECODIFICAÇÃO DE DADOS: \(error)")
            throw NetworkError.decodingError(error)
        }
    }
}
