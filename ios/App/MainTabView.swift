import SwiftUI

struct MainTabView: View {
    var body: some View {
        TabView {
            PanelListView()
                .tabItem {
                    Label("Panels", systemImage: "rectangle.stack")
                }

            DashboardView()
                .tabItem {
                    Label("Dashboard", systemImage: "chart.bar")
                }

            SettingsView()
                .tabItem {
                    Label("Settings", systemImage: "gear")
                }
        }
        .tint(DesignTokens.accent)
    }
}

struct SettingsView: View {
    @EnvironmentObject var authManager: AuthManager

    var body: some View {
        NavigationStack {
            List {
                Section("Account") {
                    Text(authManager.currentUser?.email ?? "—")
                    Text("Plan: \(authManager.currentUser?.plan ?? "free")")
                }
                Section("Usage") {
                    Text("Takes this month: —")
                }
                Section {
                    Button("Upgrade to Pro") {}
                        .foregroundColor(DesignTokens.accent)
                    Button("Sign Out", role: .destructive) {
                        authManager.signOut()
                    }
                }
            }
            .navigationTitle("Settings")
        }
    }
}
