import Foundation

/// App Group contract. These strings must match native/widget/snapshot-contract.mjs.
/// group.app.pawdays.shared is a placeholder. It is not registered in an Apple
/// Developer account in this round, and this file has not been compiled on a Mac.
enum WidgetSnapshotStore {
    static let appGroupId = "group.app.pawdays.shared"
    static let snapshotKey = "pawdays.widget.snapshot.v1"
    static let widgetKind = "PawDaysTodayWidget"
    static let missingHeadline = "請開啟 PawDays"

    struct Home: Decodable {
        let smallHeadline: String
        let smallSubhead: String
        let mediumLines: [String]
    }

    struct LockScreen: Decodable {
        let style: String
        let inline: String
        let rectangular: String
    }

    struct TimelinePoint: Decodable {
        let at: String
        let headline: String
        let subhead: String
        let attentionCount: Int
        let medicationNames: [String]
        let mediumLines: [String]
        let lockScreenInline: String
        let lockScreenRectangular: String
        let deepLink: String
    }

    struct Privacy: Decodable {
        let cleared: Bool
        let reason: String?
    }

    struct Snapshot: Decodable {
        let contractVersion: Int
        let revision: Int
        let generatedAt: String
        let staleAllowed: Bool
        let mode: String
        let headline: String
        let subhead: String
        let attentionCount: Int
        let medicationNames: [String]
        let companionshipDays: Int?
        let home: Home
        let lockScreen: LockScreen
        let timeline: [TimelinePoint]
        let nextRefreshAt: String
        let reloadPolicy: String
        let deepLink: String
        let privacy: Privacy
    }

    /// Reads the latest snapshot. A missing or unreadable value shows the
    /// empty prompt. An old generatedAt is still shown: contract v1 keeps the
    /// previous payload until a newer revision is written.
    static func load() -> Snapshot? {
        guard let defaults = UserDefaults(suiteName: appGroupId),
              let data = defaults.data(forKey: snapshotKey),
              let snapshot = try? JSONDecoder().decode(Snapshot.self, from: data),
              snapshot.contractVersion == 1,
              snapshot.staleAllowed == true
        else { return nil }
        return snapshot
    }

    /// Same rule as keepOrReplace in the JavaScript contract.
    static func shouldReplace(previous: Snapshot?, incoming: Snapshot) -> Bool {
        guard let previous else { return true }
        if incoming.revision > previous.revision { return true }
        if incoming.revision == previous.revision && incoming.privacy.cleared && !previous.privacy.cleared {
            return true
        }
        return false
    }
}
