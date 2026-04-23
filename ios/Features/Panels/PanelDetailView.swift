import SwiftUI

struct PanelDetailView: View {
    let panel: Panel
    @State private var questions: [Question] = []

    var body: some View {
        List(questions) { question in
            NavigationLink(destination: RecorderView(question: question)) {
                VStack(alignment: .leading, spacing: 4) {
                    Text(question.text)
                        .font(.body)
                    if let best = question.bestScore {
                        HStack(spacing: 12) {
                            ScoreBadge(label: "D", score: best.delivery)
                            ScoreBadge(label: "S", score: best.structure)
                            ScoreBadge(label: "P", score: best.presence)
                            ScoreBadge(label: "R", score: best.recall)
                        }
                        .font(.caption)
                    }
                }
                .padding(.vertical, 4)
            }
        }
        .navigationTitle(panel.name)
        .task {
            await loadQuestions()
        }
    }

    private func loadQuestions() async {
        // TODO: load from API
    }
}

struct ScoreBadge: View {
    let label: String
    let score: Int

    var body: some View {
        HStack(spacing: 2) {
            Text(label)
                .foregroundStyle(.secondary)
            Text("\(score)")
                .foregroundStyle(scoreColor)
                .fontWeight(.medium)
        }
    }

    private var scoreColor: Color {
        if score >= 85 { return DesignTokens.success }
        if score >= 70 { return DesignTokens.warning }
        return DesignTokens.danger
    }
}
