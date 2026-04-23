import SwiftUI

struct UpgradeView: View {
    @Environment(\.dismiss) var dismiss

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 24) {
                    Text("Upgrade to Pro")
                        .font(.title)
                        .fontWeight(.bold)

                    // What you get
                    VStack(alignment: .leading, spacing: 16) {
                        FeatureRow(icon: "mic", text: "500 AI-scored takes per month")
                        FeatureRow(icon: "chart.bar", text: "Full progress analytics")
                        FeatureRow(icon: "doc.text", text: "Unlimited briefing extractions")
                        FeatureRow(icon: "person.2", text: "Moderator persona simulator")
                    }
                    .padding()

                    // Price
                    VStack(spacing: 8) {
                        Text("$9.99/month")
                            .font(.title2)
                            .fontWeight(.bold)
                        Text("or $96/year (save 20%)")
                            .font(.subheadline)
                            .foregroundStyle(.secondary)
                    }

                    // Purchase buttons
                    VStack(spacing: 12) {
                        Button {
                            // TODO: StoreKit 2 purchase
                        } label: {
                            Text("Subscribe Monthly — $9.99")
                                .frame(maxWidth: .infinity)
                                .padding()
                                .background(DesignTokens.accent)
                                .foregroundColor(.white)
                                .cornerRadius(12)
                        }

                        Button {
                            // TODO: StoreKit 2 purchase
                        } label: {
                            Text("Subscribe Yearly — $96")
                                .frame(maxWidth: .infinity)
                                .padding()
                                .background(DesignTokens.surfaceColor)
                                .foregroundColor(.white)
                                .cornerRadius(12)
                                .overlay(
                                    RoundedRectangle(cornerRadius: 12)
                                        .stroke(DesignTokens.accent)
                                )
                        }
                    }
                    .padding(.horizontal)

                    Text("Cancel anytime. Restore purchases below.")
                        .font(.caption)
                        .foregroundStyle(.tertiary)
                }
                .padding()
            }
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Close") { dismiss() }
                }
            }
        }
    }
}

struct FeatureRow: View {
    let icon: String
    let text: String

    var body: some View {
        HStack(spacing: 12) {
            Image(systemName: icon)
                .foregroundStyle(DesignTokens.accent)
                .frame(width: 24)
            Text(text)
                .font(.body)
        }
    }
}
