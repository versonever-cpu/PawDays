package com.pawdays.app

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.widget.RemoteViews

/**
 * 主畫面快速紀錄小工具（Android）。四個按鈕各打開 App 的一張表單，小工具本身不寫入紀錄，也不顯示毛孩資料。
 * 尚未編譯，也沒有在手機上跑過；套件名稱要換成正式的 applicationId。
 */
class QuickLogWidgetProvider : AppWidgetProvider() {
    override fun onUpdate(context: Context, manager: AppWidgetManager, ids: IntArray) {
        val views = RemoteViews(context.packageName, R.layout.quick_log_widget)
        BUTTONS.forEachIndexed { code, (view, key) ->
            val intent = Intent(Intent.ACTION_VIEW, Uri.parse("pawdays://quick/$key"), context, MainActivity::class.java)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP)
            val flags = PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            views.setOnClickPendingIntent(view, PendingIntent.getActivity(context, code, intent, flags))
        }
        ids.forEach { manager.updateAppWidget(it, views) }
    }

    private companion object {
        val BUTTONS = listOf(
            R.id.quick_log to "log",
            R.id.quick_weight to "weight",
            R.id.quick_abnormal to "abnormal",
            R.id.quick_expense to "expense",
        )
    }
}
