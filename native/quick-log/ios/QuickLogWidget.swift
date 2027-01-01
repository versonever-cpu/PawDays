import SwiftUI
import WidgetKit

/// 主畫面快速紀錄小工具（iPhone）。每個按鈕打開 App 的一張表單；小工具不寫入紀錄，也不顯示毛孩資料。
/// 尚未編譯。加進 PR #24 的 Widget 擴充時，把 PawDaysQuickLogWidget() 放進 PawDaysWidgetBundle 的 body。
struct QuickLogEntry: TimelineEntry { let date: Date }

struct QuickLogProvider: TimelineProvider {
    func placeholder(in context: Context) -> QuickLogEntry { QuickLogEntry(date: Date()) }
    func getSnapshot(in context: Context, completion: @escaping (QuickLogEntry) -> Void) { completion(QuickLogEntry(date: Date())) }
    func getTimeline(in context: Context, completion: @escaping (Timeline<QuickLogEntry>) -> Void) {
        completion(Timeline(entries: [QuickLogEntry(date: Date())], policy: .never))
    }
}

struct QuickLogView: View {
    @Environment(\.widgetFamily) private var family
    private let items = [("記一筆", "square.and.pencil", "log"), ("體重", "scalemass", "weight"),
                         ("異常", "exclamationmark.triangle", "abnormal"), ("支出", "dollarsign.circle", "expense")]

    var body: some View {
        if family == .systemMedium {
            HStack(spacing: 8) {
                ForEach(items, id: \.2) { title, symbol, key in
                    if let url = URL(string: "pawdays://quick/\(key)") {
                        Link(destination: url) { cell(title, symbol) }
                    }
                }
            }
        } else {
            // The small size keeps one large target.
            cell("記一筆", "square.and.pencil").widgetURL(URL(string: "pawdays://quick/log"))
        }
    }

    private func cell(_ title: String, _ symbol: String) -> some View {
        VStack(spacing: 6) {
            Image(systemName: symbol).font(.title2)
            Text(title).font(.subheadline.bold()).lineLimit(1).minimumScaleFactor(0.8)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .background(Color.primary.opacity(0.07), in: RoundedRectangle(cornerRadius: 14))
    }
}

struct PawDaysQuickLogWidget: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: "PawDaysQuickLog", provider: QuickLogProvider()) { _ in
            if #available(iOS 17.0, *) {
                QuickLogView().containerBackground(.background, for: .widget)
            } else {
                QuickLogView().padding()
            }
        }
        .configurationDisplayName("快速紀錄")
        .description("按一下打開 PawDays 的對應表單。")
        .supportedFamilies([.systemSmall, .systemMedium])
    }
}
