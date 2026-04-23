import Foundation
import SwiftUI

/// Manages authentication state via Clerk iOS SDK.
@MainActor
class AuthManager: ObservableObject {
    @Published var isAuthenticated = false
    @Published var currentUser: UserResponse?

    func signInWithApple() async {
        // TODO: Clerk iOS SDK — Sign in with Apple
        // 1. Call Clerk signIn.create(strategy: .apple)
        // 2. Exchange token with backend: APIClient.shared.exchangeToken(clerkToken)
        // 3. Set isAuthenticated = true
    }

    func signInWithGoogle() async {
        // TODO: Clerk iOS SDK — Sign in with Google
    }

    func signOut() {
        isAuthenticated = false
        currentUser = nil
        // TODO: Clerk signOut
    }

    func restoreSession() async {
        // TODO: Check Clerk session, restore if valid
    }
}
