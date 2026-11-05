import SwiftUI
import WidgetKit

/// Renders strings already chosen by native/widget/snapshot-contract.mjs.
/// Do not sort reminders here. Tapping opens the app; it does not mark a
/// dose or care task complete, because that would skip the app's save path.
struct PawDaysEntry: TimelineEntry {
    let date: Date
    let headline: String
    let subhead: String
    let mediumLines: [String]
    let lockInline: String
    let lockRectangular: String
    let attentionCount: Int?
    let deepLink: String

    init(date: Date, snapshot: WidgetSnapshotStore.Snapshot?, point: WidgetSnapshotStore.TimelinePoint? = nil) {
        self.date = date
        headline = point?.headline ?? snapshot?.home.smallHeadline ?? WidgetSnapshotStore.missingHeadline
        subhead = point?.subhead ?? snapshot?.home.smallSubhead ?? ""
        mediumLines = point?.mediumLines ?? snapshot?.home.mediumLines ?? [headline]
        lockInline = point?.lockScreenInline ?? snapshot?.lockScreen.inline ?? headline
        lockRectangular = point?.lockScreenRectangular ?? snapshot?.lockScreen.rectangular ?? headline
        attentionCount = point?.attentionCount ?? snapshot?.attentionCount
        deepLink = point?.deepLink ?? snapshot?.deepLink ?? "pawdays://today"
    }
}

struct PawDaysProvider: TimelineProvider {
    func placeholder(in context: Context) -> PawDaysEntry {
        PawDaysEntry(date: Date(), snapshot: nil)
    }

    func getSnapshot(in context: Context, completion: @escaping (PawDaysEntry) -> Void) {
        completion(PawDaysEntry(date: Date(), snapshot: WidgetSnapshotStore.load()))
    }

    func getTimeline(in context: Context, completion: @escaping (Timeline<PawDaysEntry>) -> Void) {
        let snapshot = WidgetSnapshotStore.load()
        let formatter = ISO8601DateFormatter()
        formatter.formatOptions = [.withInternetDateTime]
        let entries = (snapshot?.timeline ?? []).compactMap { point -> PawDaysEntry? in
            guard let date = formatter.date(from: point.at) else { return nil }
            return PawDaysEntry(date: date, snapshot: snapshot, point: point)
        }
        let fallback = entries.isEmpty ? [PawDaysEntry(date: Date(), snapshot: snapshot)] : entries
        let next = snapshot.flatMap { formatter.date(from: $0.nextRefreshAt) } ?? Date().addingTimeInterval(15 * 60)
        // .after is a hint. WidgetKit's budget can delay it. Do not blank a
        // stale snapshot while waiting, and do not describe this as realtime.
        // Each entry already carries the JavaScript contract's display strings.
        completion(Timeline(entries: fallback, policy: .after(next)))
    }
}

struct PawDaysWidgetView: View {
    @Environment(\.widgetFamily) private var family
    let entry: PawDaysEntry

    var body: some View {
        Group {
            switch family {
            case .systemMedium:
                VStack(alignment: .leading, spacing: 4) {
                    ForEach(Array(entry.mediumLines.enumerated()), id: \.offset) { _, line in
                        Text(line)
                    }
                }
            case .accessoryInline:
                Text(entry.lockInline)
            case .accessoryRectangular:
                Text(entry.lockRectangular)
            case .accessoryCircular:
                // The round lock-screen slot fits a count, not medicine names.
                // Names stay on the inline and rectangular families.
                Text(entry.attentionCount.map(String.init) ?? "–")
            default:
                VStack(alignment: .leading, spacing: 4) {
                    Text(entry.headline)
                    if !entry.subhead.isEmpty {
                        Text(entry.subhead)
                    }
                }
            }
        }
        .widgetURL(URL(string: entry.deepLink))
    }
}

struct PawDaysTodayWidget: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: WidgetSnapshotStore.widgetKind, provider: PawDaysProvider()) { entry in
            PawDaysWidgetView(entry: entry)
        }
        .configurationDisplayName("毛孩日子")
        .description("顯示目前要提醒的項目；沒有提醒時顯示已陪伴幾天。")
        .supportedFamilies([.systemSmall, .systemMedium, .accessoryInline, .accessoryRectangular, .accessoryCircular])
    }
}

@main
struct PawDaysWidgetBundle: WidgetBundle {
    var body: some Widget {
        PawDaysTodayWidget()
    }
}
