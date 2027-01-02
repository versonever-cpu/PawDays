# 測試覆蓋矩陣（自動產生，PD-23-03）

由 `python3 scripts/check_test_coverage.py --write` 產生；請勿手改。
「Chromium／WebKit」都是電腦上的模擬瀏覽器，**不是 iPhone 實機證據**；實機驗收另列於 PD-23-04。PGlite 是本機模擬資料庫，不是正式 Supabase。

共 181 個測試檔；CI 執行 181 個，其中 111 個也在 WebKit（Safari 引擎）執行；只在本機執行 0 個。

| 測試 | 類型 | CI | CI WebKit | 本機腳本 |
|---|---|---|---|---|
| check_archive_snapshot_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_checklist_consistency.py | 靜態／Node | ✅ | 不適用 | ✅ |
| check_document_expiry_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_dose_actual_time_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_family_invites_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_family_transfer_event_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_media_diary_index_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_observation_photos_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_observations_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_offline_ops_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_patch_rollbacks_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_pd103_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_pet_documents_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_pet_groups_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_pet_profile_keys_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | — |
| check_prod_order_v33_v35_v40_v39_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_r45_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_r45b_move_back.mjs | 靜態／Node | ✅ | 不適用 | ✅ |
| check_r45b_rainbow_copy.mjs | 靜態／Node | ✅ | 不適用 | ✅ |
| check_record_archive_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_record_review_withdrawn.cjs | 靜態／Node | ✅ | 不適用 | ✅ |
| check_rls_rollback_script_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_role_matrix_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_routine_transactions_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_routines_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_safe_deletion_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_sharing_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_v25_patch_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_v43_v44_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_v45_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_v46_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| check_web_push_pglite.mjs | PGlite 資料庫 | ✅ | 不適用 | ✅ |
| test_a11y_axe.py | 瀏覽器 | ✅ | — | ✅ |
| test_accessibility_basics.py | 瀏覽器 | ✅ | ✅ | — |
| test_archive_backup.py | 瀏覽器 | ✅ | ✅ | — |
| test_backup_encryption.py | 瀏覽器 | ✅ | ✅ | — |
| test_backup_preferences.py | 瀏覽器 | ✅ | ✅ | — |
| test_backup_preferences_restore.py | 瀏覽器 | ✅ | ✅ | — |
| test_backup_ungated_drill.py | 瀏覽器 | ✅ | ✅ | — |
| test_batch8_features.py | 瀏覽器 | ✅ | ✅ | — |
| test_batch_observations.py | 瀏覽器 | ✅ | ✅ | — |
| test_boundary_data.py | 瀏覽器 | ✅ | ✅ | — |
| test_brushing_schedules.py | 瀏覽器 | ✅ | ✅ | — |
| test_calendar_privacy.cjs | 靜態／Node | ✅ | 不適用 | ✅ |
| test_care_routines.py | 瀏覽器 | ✅ | ✅ | — |
| test_claude_bugfix_20261030.py | 瀏覽器 | ✅ | ✅ | — |
| test_cloud_mock.py | 瀏覽器 | ✅ | — | — |
| test_cloud_pagination.cjs | 靜態／Node | ✅ | 不適用 | ✅ |
| test_cloud_photo_delete.py | 瀏覽器 | ✅ | ✅ | — |
| test_cloud_races.py | 瀏覽器 | ✅ | — | — |
| test_content_guards.py | 瀏覽器 | ✅ | ✅ | — |
| test_control_accessibility_audit.cjs | 靜態／Node | ✅ | 不適用 | ✅ |
| test_corrupt_guest_rescue.py | 瀏覽器 | ✅ | — | — |
| test_csv_export.py | 瀏覽器 | ✅ | ✅ | — |
| test_csv_export_guardrails.py | 瀏覽器 | ✅ | ✅ | — |
| test_custom_fund_categories.py | 瀏覽器 | ✅ | ✅ | — |
| test_custom_trackers_backup.py | 瀏覽器 | ✅ | ✅ | — |
| test_custom_trackers_concurrency.py | 瀏覽器 | ✅ | ✅ | — |
| test_custom_trackers_contract.cjs | 靜態／Node | ✅ | 不適用 | ✅ |
| test_custom_trackers_ui.py | 瀏覽器 | ✅ | ✅ | — |
| test_daily_weight.py | 瀏覽器 | ✅ | ✅ | ✅ |
| test_daily_weight_cloud.py | 瀏覽器 | ✅ | ✅ | ✅ |
| test_date_inputs.py | 瀏覽器 | ✅ | ✅ | — |
| test_delete_account_plan.mjs | 靜態／Node | ✅ | 不適用 | ✅ |
| test_delete_account_ui.py | 瀏覽器 | ✅ | — | — |
| test_diary_photo_management.py | 瀏覽器 | ✅ | ✅ | — |
| test_diet_brand.py | 瀏覽器 | ✅ | ✅ | — |
| test_dose_actual_status.py | 瀏覽器 | ✅ | ✅ | — |
| test_dose_conflict_sync.py | 瀏覽器 | ✅ | ✅ | — |
| test_dose_csv_followup.py | 瀏覽器 | ✅ | ✅ | — |
| test_e1_data.py | 瀏覽器 | ✅ | ✅ | — |
| test_e2_care_correctness.py | 瀏覽器 | ✅ | ✅ | — |
| test_e3_ui_copy_contrast.py | 瀏覽器 | ✅ | ✅ | ✅ |
| test_email_cooldown.cjs | 靜態／Node | ✅ | 不適用 | ✅ |
| test_email_cooldown.py | 瀏覽器 | ✅ | — | — |
| test_email_otp_flow.py | 瀏覽器 | ✅ | ✅ | — |
| test_empty_states.py | 瀏覽器 | ✅ | ✅ | — |
| test_english_dose_copy.cjs | 靜態／Node | ✅ | 不適用 | ✅ |
| test_english_sentence_leaks.py | 瀏覽器 | ✅ | ✅ | — |
| test_english_weight_reminders.py | 瀏覽器 | ✅ | ✅ | — |
| test_english_word_breaks.py | 瀏覽器 | ✅ | ✅ | — |
| test_fab_clear.py | 瀏覽器 | ✅ | ✅ | ✅ |
| test_family_english.mjs | 靜態／Node | ✅ | 不適用 | ✅ |
| test_family_join_with_walk.py | 瀏覽器 | ✅ | ✅ | ✅ |
| test_family_lab.mjs | 靜態／Node | ✅ | 不適用 | ✅ |
| test_family_sharing_ui.py | 瀏覽器 | ✅ | ✅ | — |
| test_first_run_minimal.py | 瀏覽器 | ✅ | ✅ | — |
| test_frequency_recovery.py | 瀏覽器 | ✅ | ✅ | — |
| test_frontend_handoff.py | 瀏覽器 | ✅ | ✅ | — |
| test_fund_categories.py | 瀏覽器 | ✅ | ✅ | — |
| test_fund_native_keyboard.py | 瀏覽器 | ✅ | ✅ | — |
| test_fund_pagination.py | 瀏覽器 | ✅ | ✅ | — |
| test_fund_pie_chart.py | 瀏覽器 | ✅ | ✅ | — |
| test_gallery_paging_orphans.py | 瀏覽器 | ✅ | ✅ | — |
| test_google_social_auth.py | 瀏覽器 | ✅ | ✅ | — |
| test_group_backup.py | 瀏覽器 | ✅ | ✅ | — |
| test_group_home_identity.py | 瀏覽器 | ✅ | ✅ | — |
| test_group_walk_obs.py | 瀏覽器 | ✅ | ✅ | — |
| test_grouped_observations.py | 瀏覽器 | ✅ | ✅ | — |
| test_guest_erase_all.py | 瀏覽器 | ✅ | ✅ | — |
| test_guest_pet_delete.py | 瀏覽器 | ✅ | ✅ | — |
| test_guest_pet_groups.py | 瀏覽器 | ✅ | ✅ | — |
| test_guest_restore.py | 瀏覽器 | ✅ | — | — |
| test_health_scroll_fab.py | 瀏覽器 | ✅ | ✅ | — |
| test_image_header.cjs | 靜態／Node | ✅ | 不適用 | ✅ |
| test_immersive_qa_20261223.py | 瀏覽器 | ✅ | — | — |
| test_inline_tasks.py | 瀏覽器 | ✅ | ✅ | — |
| test_install_guidance.py | 瀏覽器 | ✅ | — | — |
| test_integrity_races.py | 瀏覽器 | ✅ | ✅ | — |
| test_legacy_blob_photos.py | 瀏覽器 | ✅ | — | — |
| test_legacy_lossless.py | 瀏覽器 | ✅ | ✅ | — |
| test_local_ui.py | 瀏覽器 | ✅ | — | — |
| test_locale_numpad_theme.py | 瀏覽器 | ✅ | ✅ | — |
| test_logout_confirmation.py | 瀏覽器 | ✅ | — | — |
| test_magic_link_in_app.py | 瀏覽器 | ✅ | ✅ | — |
| test_med_amount_legacy.py | 瀏覽器 | ✅ | ✅ | — |
| test_med_not_today.py | 瀏覽器 | ✅ | ✅ | — |
| test_memorial_mode.py | 瀏覽器 | ✅ | ✅ | — |
| test_memorial_words.py | 瀏覽器 | ✅ | ✅ | — |
| test_memories_calendar.py | 瀏覽器 | ✅ | ✅ | — |
| test_mobile_backup_share.py | 瀏覽器 | ✅ | — | — |
| test_mobile_layout.py | 瀏覽器 | ✅ | — | — |
| test_observation_history_browse.py | 瀏覽器 | ✅ | ✅ | — |
| test_observation_photos.py | 瀏覽器 | ✅ | ✅ | — |
| test_observation_photos_cloud.py | 瀏覽器 | ✅ | — | — |
| test_observation_withdraw_undo.py | 瀏覽器 | ✅ | ✅ | — |
| test_observations.py | 瀏覽器 | ✅ | ✅ | — |
| test_observations_backup.py | 瀏覽器 | ✅ | ✅ | — |
| test_observations_cloud.py | 瀏覽器 | ✅ | ✅ | — |
| test_offline_pwa_shell.py | 瀏覽器 | ✅ | ✅ | — |
| test_offline_queue.py | 瀏覽器 | ✅ | ✅ | — |
| test_offline_scope.py | 瀏覽器 | ✅ | ✅ | — |
| test_offline_ui.py | 瀏覽器 | ✅ | — | — |
| test_pd103_concurrency.py | 瀏覽器 | ✅ | — | ✅ |
| test_pd103_mutations.mjs | 靜態／Node | ✅ | 不適用 | ✅ |
| test_pd103_sitter_ui.py | 瀏覽器 | ✅ | ✅ | ✅ |
| test_pending_task_color.py | 瀏覽器 | ✅ | ✅ | — |
| test_performance_budget.py | 瀏覽器 | ✅ | ✅ | — |
| test_pet_detail.py | 瀏覽器 | ✅ | ✅ | — |
| test_pet_documents.py | 瀏覽器 | ✅ | ✅ | — |
| test_photo_account_switch.py | 瀏覽器 | ✅ | — | — |
| test_postsave_reporting.py | 瀏覽器 | ✅ | — | — |
| test_preferences_and_fund.py | 瀏覽器 | ✅ | ✅ | — |
| test_profile_backup.py | 瀏覽器 | ✅ | — | — |
| test_quick_observation_templates.py | 瀏覽器 | ✅ | ✅ | — |
| test_r28_fold_fab.py | 瀏覽器 | ✅ | ✅ | — |
| test_r45_memorial_records.py | 瀏覽器 | ✅ | — | ✅ |
| test_r45b_rainbow_confirm.py | 瀏覽器 | ✅ | — | ✅ |
| test_real_indexeddb_restore.py | 瀏覽器 | ✅ | ✅ | — |
| test_record_delete.py | 瀏覽器 | ✅ | ✅ | — |
| test_record_editing.py | 瀏覽器 | ✅ | — | — |
| test_record_search.py | 瀏覽器 | ✅ | ✅ | — |
| test_refused_backup_no_trace.py | 瀏覽器 | ✅ | ✅ | — |
| test_reminder_choices_activity.py | 瀏覽器 | ✅ | ✅ | — |
| test_reports_themes.py | 瀏覽器 | ✅ | ✅ | — |
| test_retention_cloud.py | 瀏覽器 | ✅ | ✅ | — |
| test_retention_frontend.py | 瀏覽器 | ✅ | ✅ | — |
| test_routine_cloud_atomic.py | 瀏覽器 | ✅ | ✅ | — |
| test_routine_suggestions.py | 瀏覽器 | ✅ | ✅ | — |
| test_settings_entry.py | 瀏覽器 | ✅ | ✅ | — |
| test_settings_sync_note.py | 瀏覽器 | ✅ | ✅ | ✅ |
| test_storage_failclosed.py | 瀏覽器 | ✅ | — | — |
| test_storage_policy_patch.py | 瀏覽器 | ✅ | — | ✅ |
| test_sw_push.cjs | 靜態／Node | ✅ | 不適用 | ✅ |
| test_tabs_memories.py | 瀏覽器 | ✅ | ✅ | — |
| test_timestamp_dates.py | 瀏覽器 | ✅ | ✅ | — |
| test_today_tasks_and_forms.py | 瀏覽器 | ✅ | ✅ | — |
| test_trends_age_axes.py | 瀏覽器 | ✅ | ✅ | — |
| test_undo_copy_5s.py | 瀏覽器 | ✅ | ✅ | — |
| test_v252_cloud_flows.py | 瀏覽器 | ✅ | ✅ | ✅ |
| test_v252_mobile_flows.py | 瀏覽器 | ✅ | ✅ | ✅ |
| test_v25_cloud_schema.py | 瀏覽器 | ✅ | ✅ | ✅ |
| test_v25_features.py | 瀏覽器 | ✅ | ✅ | ✅ |
| test_v262_maintenance.py | 瀏覽器 | ✅ | ✅ | — |
| test_video_mobile_numeric.py | 瀏覽器 | ✅ | ✅ | — |
| test_visual_feedback.py | 瀏覽器 | ✅ | ✅ | — |
| test_walk_unfinished_prompt.py | 瀏覽器 | ✅ | ✅ | — |
| test_water_drank.py | 瀏覽器 | ✅ | ✅ | — |
| test_web_push_ui.py | 瀏覽器 | ✅ | ✅ | — |
| test_webkit_smoke.py | 瀏覽器 | ✅ | ✅ | ✅ |
| test_webpush_crypto.mjs | 靜態／Node | ✅ | 不適用 | ✅ |
