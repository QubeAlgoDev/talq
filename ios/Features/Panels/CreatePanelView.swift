import SwiftUI

struct CreatePanelView: View {
    @Environment(\.dismiss) var dismiss
    @State private var name = ""
    @State private var event = ""
    let onCreated: (Panel) -> Void

    var body: some View {
        NavigationStack {
            Form {
                Section("Panel Details") {
                    TextField("Panel name", text: $name)
                    TextField("Event (optional)", text: $event)
                }
            }
            .navigationTitle("New Panel")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Cancel") { dismiss() }
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Create") {
                        Task { await createPanel() }
                    }
                    .disabled(name.isEmpty)
                }
            }
        }
    }

    private func createPanel() async {
        do {
            let panel = try await APIClient.shared.createPanel(
                name: name,
                event: event.isEmpty ? nil : event
            )
            onCreated(panel)
            dismiss()
        } catch {
            // TODO: handle error
        }
    }
}
