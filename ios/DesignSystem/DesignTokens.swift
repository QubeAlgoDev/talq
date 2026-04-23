import SwiftUI

/// Design tokens matching design-tokens.json at the repo root.
/// Generated via style-dictionary in CI (manual sync for now).
enum DesignTokens {
    // Colors
    static let bg = Color(hex: "#0f1117")
    static let surface = Color(hex: "#1a1d28")
    static let accent = Color(hex: "#4f8ef7")
    static let success = Color(hex: "#4ade80")
    static let warning = Color(hex: "#f59e0b")
    static let danger = Color(hex: "#f87171")
    static let purple = Color(hex: "#a78bfa")

    // For backgrounds (non-ShapeStyle)
    static let surfaceColor = Color(hex: "#1a1d28")

    // Radii
    static let radiusSm: CGFloat = 6
    static let radiusMd: CGFloat = 10
    static let radiusLg: CGFloat = 14
    static let radiusXl: CGFloat = 22

    // Spacing
    static let spaceXs: CGFloat = 4
    static let spaceSm: CGFloat = 8
    static let spaceMd: CGFloat = 12
    static let spaceLg: CGFloat = 16
    static let spaceXl: CGFloat = 24
    static let space2Xl: CGFloat = 40
}

extension Color {
    init(hex: String) {
        let hex = hex.trimmingCharacters(in: CharacterSet(charactersIn: "#"))
        let scanner = Scanner(string: hex)
        var rgbValue: UInt64 = 0
        scanner.scanHexInt64(&rgbValue)

        let r = Double((rgbValue & 0xFF0000) >> 16) / 255.0
        let g = Double((rgbValue & 0x00FF00) >> 8) / 255.0
        let b = Double(rgbValue & 0x0000FF) / 255.0

        self.init(red: r, green: g, blue: b)
    }
}
