import Foundation

/// Typed API client for the Talq backend.
/// Matches endpoints in backend/app/api/ per API-CONTRACT.md.
actor APIClient {
    static let shared = APIClient()

    private let baseURL: URL
    private var token: String?

    private init() {
        #if DEBUG
        self.baseURL = URL(string: "http://localhost:8000")!
        #else
        self.baseURL = URL(string: "https://api.talq.app")!
        #endif
    }

    func setToken(_ token: String) {
        self.token = token
    }

    // MARK: - Panels

    func listPanels() async throws -> [Panel] {
        return try await request(method: "GET", path: "/panels")
    }

    func createPanel(name: String, event: String?) async throws -> Panel {
        let body = CreatePanelRequest(name: name, event: event)
        return try await request(method: "POST", path: "/panels", body: body)
    }

    func getPanel(id: String) async throws -> Panel {
        return try await request(method: "GET", path: "/panels/\(id)")
    }

    // MARK: - Takes

    func getUploadURL(questionId: String) async throws -> UploadURLResponse {
        return try await request(method: "POST", path: "/questions/\(questionId)/takes/upload-url")
    }

    func finalizeTake(takeId: String, durationSec: Int) async throws -> FinalizeTakeResponse {
        let body = FinalizeTakeRequest(duration_sec: durationSec)
        return try await request(method: "POST", path: "/takes/\(takeId)/finalize", body: body)
    }

    func getTake(id: String) async throws -> Take {
        return try await request(method: "GET", path: "/takes/\(id)")
    }

    // MARK: - Usage

    func getCurrentUsage() async throws -> UsageSummary {
        return try await request(method: "GET", path: "/usage/current")
    }

    // MARK: - Auth

    func exchangeToken(clerkToken: String) async throws -> AuthResponse {
        let body = ExchangeTokenRequest(clerk_token: clerkToken)
        return try await request(method: "POST", path: "/auth/exchange", body: body)
    }

    func getMe() async throws -> MeResponse {
        return try await request(method: "GET", path: "/auth/me")
    }

    // MARK: - Private

    private func request<T: Decodable>(
        method: String,
        path: String,
        body: (some Encodable)? = Optional<EmptyBody>.none
    ) async throws -> T {
        var urlRequest = URLRequest(url: baseURL.appendingPathComponent(path))
        urlRequest.httpMethod = method
        urlRequest.setValue("application/json", forHTTPHeaderField: "Content-Type")

        if let token {
            urlRequest.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }

        if let body {
            urlRequest.httpBody = try JSONEncoder().encode(body)
        }

        let (data, response) = try await URLSession.shared.data(for: urlRequest)

        guard let httpResponse = response as? HTTPURLResponse else {
            throw APIError.invalidResponse
        }

        guard (200...299).contains(httpResponse.statusCode) else {
            if httpResponse.statusCode == 402 {
                let limit = try JSONDecoder().decode(UsageLimitError.self, from: data)
                throw APIError.usageLimitExceeded(limit)
            }
            throw APIError.httpError(httpResponse.statusCode)
        }

        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .iso8601
        return try decoder.decode(T.self, from: data)
    }
}

private struct EmptyBody: Encodable {}
