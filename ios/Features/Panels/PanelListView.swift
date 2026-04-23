import SwiftUI

struct PanelListView: View {
    @State private var panels: [Panel] = []
    @State private var showCreatePanel = false

    var body: some View {
        NavigationStack {
            List(panels) { panel in
                NavigationLink(destination: PanelDetailView(panel: panel)) {
                    VStack(alignment: .leading, spacing: 4) {
                        Text(panel.name)
                            .font(.headline)
                        if let event = panel.event {
                            Text(event)
                                .font(.subheadline)
                                .foregroundStyle(.secondary)
                        }
                        Text("\(panel.questionsCount) questions")
                            .font(.caption)
                            .foregroundStyle(.tertiary)
                    }
                    .padding(.vertical, 4)
                }
            }
            .navigationTitle("Panels")
            .toolbar {
                Button {
                    showCreatePanel = true
                } label: {
                    Image(systemName: "plus")
                }
            }
            .sheet(isPresented: $showCreatePanel) {
                CreatePanelView { newPanel in
                    panels.insert(newPanel, at: 0)
                }
            }
            .task {
                await loadPanels()
            }
        }
    }

    private func loadPanels() async {
        do {
            panels = try await APIClient.shared.listPanels()
        } catch {
            // TODO: handle error
        }
    }
}
