import Foundation

#if canImport(Capacitor)
import Capacitor
#endif
#if canImport(WidgetKit)
import WidgetKit
#endif
#if canImport(UserNotifications)
import UserNotifications
#endif

/// Skeleton plugin. It is not registered in an Xcode target yet.
/// writeSnapshot stores the JSON the web shell already rendered.
/// syncLocalNotifications is intentionally unfinished: local scheduling still
/// has to be connected to UNUserNotificationCenter. Remote push stays in the
/// existing web path and is not implemented here.
#if canImport(Capacitor)
@objc(PawDaysWidgetPlugin)
public class PawDaysWidgetPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "PawDaysWidgetPlugin"
    public let jsName = "PawDaysWidget"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "writeSnapshot", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "syncLocalNotifications", returnType: CAPPluginReturnPromise)
    ]

    @objc func writeSnapshot(_ call: CAPPluginCall) {
        guard let json = call.getString("json"), let data = json.data(using: .utf8) else {
            call.reject("缺少快照 JSON")
            return
        }
        guard let incoming = try? JSONDecoder().decode(WidgetSnapshotStore.Snapshot.self, from: data),
              incoming.contractVersion == 1
        else {
            call.reject("小工具快照無法解讀")
            return
        }
        guard let defaults = UserDefaults(suiteName: WidgetSnapshotStore.appGroupId) else {
            call.reject("App Group 尚未設定，沒有寫入小工具")
            return
        }
        let previous = WidgetSnapshotStore.load()
        guard WidgetSnapshotStore.shouldReplace(previous: previous, incoming: incoming) else {
            call.resolve(["ok": true, "kept": "previous", "verifiedOnDevice": false])
            return
        }
        defaults.set(data, forKey: WidgetSnapshotStore.snapshotKey)
        #if canImport(WidgetKit)
        if #available(iOS 14.0, *) {
            WidgetCenter.shared.reloadTimelines(ofKind: WidgetSnapshotStore.widgetKind)
        }
        #endif
        call.resolve(["ok": true, "kept": "incoming", "verifiedOnDevice": false])
    }

    @objc func syncLocalNotifications(_ call: CAPPluginCall) {
        // TODO(PD-09-08): replace pending UNUserNotificationCenter requests
        // with snapshot.localNotifications, capped at 64, without sending doses.
        // A non-nil center would not prove permission, delivery, or Focus behavior.
        #if canImport(UserNotifications)
        _ = UNUserNotificationCenter.current()
        #endif
        call.reject("本機預排尚未接上 UNUserNotificationCenter。這個骨架沒有改網頁推播。")
    }
}
#endif
