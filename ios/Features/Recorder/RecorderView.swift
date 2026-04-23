import SwiftUI

struct RecorderView: View {
    let question: Question
    @StateObject private var recorder = AudioRecorder()
    @State private var takeResult: TakeResult?

    var body: some View {
        VStack(spacing: 24) {
            // Question text
            Text(question.text)
                .font(.title3)
                .multilineTextAlignment(.center)
                .padding()

            Spacer()

            // Timer
            Text(recorder.formattedDuration)
                .font(.system(size: 48, weight: .light, design: .monospaced))
                .foregroundStyle(recorder.isRecording ? DesignTokens.danger : .primary)

            // Record button
            Button {
                if recorder.isRecording {
                    Task { await stopAndScore() }
                } else {
                    recorder.startRecording()
                }
            } label: {
                Circle()
                    .fill(recorder.isRecording ? DesignTokens.danger : DesignTokens.accent)
                    .frame(width: 80, height: 80)
                    .overlay {
                        if recorder.isRecording {
                            RoundedRectangle(cornerRadius: 4)
                                .fill(.white)
                                .frame(width: 28, height: 28)
                        } else {
                            Circle()
                                .fill(.white)
                                .frame(width: 28, height: 28)
                        }
                    }
            }

            Spacer()

            // Results
            if let result = takeResult {
                TakeResultCard(result: result)
            }
        }
        .navigationTitle("Record")
        .navigationBarTitleDisplayMode(.inline)
    }

    private func stopAndScore() async {
        guard let audioURL = recorder.stopRecording() else { return }
        // TODO: upload to S3, finalize, poll for results
    }
}

struct TakeResultCard: View {
    let result: TakeResult

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack(spacing: 16) {
                ScoreBadge(label: "Delivery", score: result.scores.delivery)
                ScoreBadge(label: "Structure", score: result.scores.structure)
                ScoreBadge(label: "Presence", score: result.scores.presence)
                ScoreBadge(label: "Recall", score: result.scores.recall)
            }
            Text(result.feedback)
                .font(.callout)
                .foregroundStyle(.secondary)
            ForEach(result.coachingCues, id: \.self) { cue in
                Label(cue, systemImage: "lightbulb")
                    .font(.caption)
                    .foregroundStyle(DesignTokens.accent)
            }
        }
        .padding()
        .background(DesignTokens.surfaceColor)
        .cornerRadius(12)
        .padding(.horizontal)
    }
}
