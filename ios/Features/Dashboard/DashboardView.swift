import SwiftUI

struct DashboardView: View {
    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 20) {
                    // Usage card
                    UsageCard()

                    // Recent takes
                    VStack(alignment: .leading, spacing: 12) {
                        Text("Recent Takes")
                            .font(.headline)
                        Text("Complete a take to see your scores here.")
                            .font(.callout)
                            .foregroundStyle(.secondary)
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding()
                }
                .padding()
            }
            .navigationTitle("Dashboard")
        }
    }
}

struct UsageCard: View {
    var body: some View {
        VStack(spacing: 8) {
            HStack {
                Text("This Month")
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
                Spacer()
                Text("Free Trial")
                    .font(.caption)
                    .padding(.horizontal, 8)
                    .padding(.vertical, 4)
                    .background(DesignTokens.accent.opacity(0.2))
                    .foregroundStyle(DesignTokens.accent)
                    .cornerRadius(6)
            }

            ProgressView(value: 0.0)
                .tint(DesignTokens.accent)

            HStack {
                Text("0 / 20 takes")
                    .font(.caption)
                    .foregroundStyle(.secondary)
                Spacer()
            }
        }
        .padding()
        .background(DesignTokens.surfaceColor)
        .cornerRadius(12)
    }
}
