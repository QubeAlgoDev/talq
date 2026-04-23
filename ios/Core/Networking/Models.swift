import Foundation

// MARK: - Panel

struct Panel: Identifiable, Codable {
    let id: String
    let name: String
    let event: String?
    let createdAt: Date
    let questionsCount: Int

    enum CodingKeys: String, CodingKey {
        case id, name, event
        case createdAt = "created_at"
        case questionsCount = "questions_count"
    }
}

struct CreatePanelRequest: Encodable {
    let name: String
    let event: String?
}

// MARK: - Question

struct Question: Identifiable, Codable {
    let id: String
    let panelId: String
    let position: Int
    let text: String
    let reference: String?
    var bestScore: Scores?

    enum CodingKeys: String, CodingKey {
        case id, position, text, reference
        case panelId = "panel_id"
        case bestScore = "best_score"
    }
}

// MARK: - Take

struct Take: Identifiable, Codable {
    let id: String
    let questionId: String
    let status: String
    let durationSec: Int?
    let transcriptText: String?
    let audioUrl: String?
    let scores: Scores?
    let feedback: String?
    let coachingCues: [String]?
    let modelUsed: String?
    let createdAt: Date

    enum CodingKeys: String, CodingKey {
        case id, status, scores, feedback
        case questionId = "question_id"
        case durationSec = "duration_sec"
        case transcriptText = "transcript_text"
        case audioUrl = "audio_url"
        case coachingCues = "coaching_cues"
        case modelUsed = "model_used"
        case createdAt = "created_at"
    }
}

struct Scores: Codable {
    let delivery: Int
    let structure: Int
    let presence: Int
    let recall: Int
}

struct TakeResult {
    let scores: Scores
    let feedback: String
    let coachingCues: [String]
}

// MARK: - Takes flow

struct UploadURLResponse: Codable {
    let uploadUrl: String
    let takeId: String

    enum CodingKeys: String, CodingKey {
        case uploadUrl = "upload_url"
        case takeId = "take_id"
    }
}

struct FinalizeTakeRequest: Encodable {
    let duration_sec: Int
}

struct FinalizeTakeResponse: Codable {
    let takeId: String
    let status: String

    enum CodingKeys: String, CodingKey {
        case takeId = "take_id"
        case status
    }
}

// MARK: - Auth

struct ExchangeTokenRequest: Encodable {
    let clerk_token: String
}

struct AuthResponse: Codable {
    let user: UserResponse
    let token: String
}

struct MeResponse: Codable {
    let user: UserResponse
    let plan: String
    let usage: UsageSummary
}

struct UserResponse: Codable {
    let id: String
    let email: String
    let plan: String
}

// MARK: - Usage

struct UsageSummary: Codable {
    let plan: String
    let takesUsed: Int
    let takesIncluded: Int
    let takesRemaining: Int
    let dailyUsed: Int
    let dailyCap: Int

    enum CodingKeys: String, CodingKey {
        case plan
        case takesUsed = "takes_used"
        case takesIncluded = "takes_included"
        case takesRemaining = "takes_remaining"
        case dailyUsed = "daily_used"
        case dailyCap = "daily_cap"
    }
}

struct UsageLimitError: Codable {
    let title: String
    let detail: String
    let resetAt: String

    enum CodingKeys: String, CodingKey {
        case title, detail
        case resetAt = "reset_at"
    }
}

// MARK: - Errors

enum APIError: Error {
    case invalidResponse
    case httpError(Int)
    case usageLimitExceeded(UsageLimitError)
}
