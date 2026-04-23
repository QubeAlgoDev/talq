import StoreKit

/// Manages StoreKit 2 subscriptions and RevenueCat integration.
@MainActor
class BillingManager: ObservableObject {
    @Published var currentPlan: String = "free"
    @Published var isProUser: Bool = false

    static let proMonthlyProductID = "com.talq.pro.monthly"
    static let proAnnualProductID = "com.talq.pro.annual"
    static let boosterProductID = "com.talq.booster.500"

    func loadProducts() async {
        do {
            let products = try await Product.products(for: [
                Self.proMonthlyProductID,
                Self.proAnnualProductID,
                Self.boosterProductID,
            ])
            // TODO: Update UI with product info
        } catch {
            // Product loading failed
        }
    }

    func purchase(_ productID: String) async throws {
        guard let product = try await Product.products(for: [productID]).first else {
            return
        }

        let result = try await product.purchase()
        switch result {
        case .success(let verification):
            let transaction = try verification.payloadValue
            await transaction.finish()
            // TODO: Report to RevenueCat, update backend
            isProUser = true
            currentPlan = "pro"

        case .pending:
            break // Waiting for approval (e.g., Ask to Buy)

        case .userCancelled:
            break

        @unknown default:
            break
        }
    }

    func restorePurchases() async {
        // StoreKit 2 automatically syncs — check Transaction.currentEntitlements
        for await result in Transaction.currentEntitlements {
            if case .verified(let transaction) = result {
                if transaction.productID.contains("pro") {
                    isProUser = true
                    currentPlan = "pro"
                }
            }
        }
    }
}
