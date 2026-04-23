import SwiftUI

struct OnboardingView: View {
    @EnvironmentObject var authManager: AuthManager

    var body: some View {
        VStack(spacing: 32) {
            Spacer()

            VStack(spacing: 12) {
                Text("Talq")
                    .font(.system(size: 48, weight: .bold))
                Text("AI practice studio for\nhigh-stakes speaking")
                    .font(.title3)
                    .multilineTextAlignment(.center)
                    .foregroundStyle(.secondary)
            }

            Spacer()

            VStack(spacing: 12) {
                // Sign in with Apple (required by App Store)
                Button {
                    Task { await authManager.signInWithApple() }
                } label: {
                    HStack {
                        Image(systemName: "apple.logo")
                        Text("Continue with Apple")
                    }
                    .frame(maxWidth: .infinity)
                    .padding()
                    .background(.white)
                    .foregroundColor(.black)
                    .cornerRadius(12)
                }

                // Sign in with Google
                Button {
                    Task { await authManager.signInWithGoogle() }
                } label: {
                    HStack {
                        Text("Continue with Google")
                    }
                    .frame(maxWidth: .infinity)
                    .padding()
                    .background(DesignTokens.surfaceColor)
                    .foregroundColor(.white)
                    .cornerRadius(12)
                    .overlay(
                        RoundedRectangle(cornerRadius: 12)
                            .stroke(Color.gray.opacity(0.3))
                    )
                }
            }
            .padding(.horizontal, 32)
            .padding(.bottom, 40)
        }
    }
}
