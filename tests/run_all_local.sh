#!/usr/bin/env bash
# Run the same checks as .github/workflows/ci.yml locally (Chromium job + available WebKit checks).
set -u
cd "$(dirname "$0")/.."
fail=0; pass=0; failed=()
run() { if "$@" >/tmp/pawdays_test.log 2>&1; then pass=$((pass+1)); echo "ok   $*"; else fail=$((fail+1)); failed+=("$*"); echo "FAIL $*"; tail -15 /tmp/pawdays_test.log | sed 's/^/     /'; fi; }
for f in app.js backup.js sw.js config.js; do run node --check "$f"; done
run node tests/test_cloud_pagination.cjs
run node tests/test_email_cooldown.cjs
run node tests/test_image_header.cjs
run node tests/test_calendar_privacy.cjs
run node tests/test_english_dose_copy.cjs
run node tests/test_control_accessibility_audit.cjs
run node tests/audit_frontend_privacy.cjs
run node tests/check_r45b_rainbow_copy.mjs
run node tests/check_r45b_move_back.mjs
run node tests/check_record_review_withdrawn.cjs
run node tests/test_delete_account_plan.mjs
run node tests/test_webpush_crypto.mjs
run node tests/test_sw_push.cjs
run node scripts/sync_claude_market_care.cjs --check
run node scripts/sync_custom_trackers.cjs --check
run node tests/test_custom_trackers_contract.cjs
run node tests/fixtures/claude_p4_choice_contract_cases.cjs
run node tests/check_v25_patch_pglite.mjs
run node tests/check_observations_pglite.mjs
run node tests/check_routines_pglite.mjs
run node tests/check_sharing_pglite.mjs
run node tests/check_routine_transactions_pglite.mjs
run node tests/check_record_archive_pglite.mjs
run node tests/check_offline_ops_pglite.mjs
run node tests/check_pet_groups_pglite.mjs
run node tests/check_safe_deletion_pglite.mjs
run node tests/check_media_diary_index_pglite.mjs
run node tests/check_rls_rollback_script_pglite.mjs
run node tests/check_archive_snapshot_pglite.mjs
run node tests/check_pet_documents_pglite.mjs
run node tests/check_dose_actual_time_pglite.mjs
run node tests/check_observation_photos_pglite.mjs
run node tests/check_patch_rollbacks_pglite.mjs
run node tests/check_role_matrix_pglite.mjs
run node tests/check_web_push_pglite.mjs
run node tests/check_prod_order_v33_v35_v40_v39_pglite.mjs
run node tests/check_document_expiry_pglite.mjs
run node tests/check_v43_v44_pglite.mjs
run node tests/check_v45_pglite.mjs
run node tests/check_r45_pglite.mjs
run node tests/check_v46_pglite.mjs
run node tests/check_family_invites_pglite.mjs
run node tests/check_family_transfer_event_pglite.mjs
run node tests/check_pd103_pglite.mjs
run node tests/test_pd103_mutations.mjs
run python3 tests/test_pd103_concurrency.py
run python3 tests/test_pd103_sitter_ui.py
run node tests/test_pd103_mutations.mjs --ui
run node scripts/check_secrets_and_deps.cjs --self-test
run python3 tests/check_checklist_consistency.py
run node scripts/check_release_consistency.cjs
run python3 scripts/trace_requirements.py
run python3 scripts/check_test_coverage.py
run node scripts/check_release_scope.cjs
run python3 tests/test_settings_sync_note.py
run python3 tests/test_storage_policy_patch.py
run python3 tests/test_a11y_axe.py
run python3 tests/test_r45_memorial_records.py
run python3 tests/test_r45b_rainbow_confirm.py
run python3 tests/test_family_join_with_walk.py
run node tests/test_family_lab.mjs chromium 390
run node tests/test_family_lab.mjs chromium 320
run node tests/test_family_english.mjs chromium 390
run node tests/test_family_english.mjs chromium 320
run python3 tests/test_e3_ui_copy_contrast.py
run python3 tests/test_fab_clear.py
run python3 tests/test_fab_clear.py --en125
run python3 tests/test_fab_clear.py --en
for t in test_english_sentence_leaks test_english_word_breaks test_refused_backup_no_trace test_immersive_qa_20261223 test_local_ui test_mobile_layout test_offline_ui test_offline_pwa_shell test_corrupt_guest_rescue test_install_guidance \
         test_water_drank test_observation_withdraw_undo test_undo_copy_5s test_med_amount_legacy test_r28_fold_fab test_health_scroll_fab test_timestamp_dates test_daily_weight test_daily_weight_cloud test_english_weight_reminders test_locale_numpad_theme test_frontend_handoff test_visual_feedback test_pending_task_color test_memories_calendar test_observations test_diet_brand test_quick_observation_templates test_observation_history_browse test_observations_cloud test_observations_backup test_pet_detail test_record_search test_preferences_and_fund test_grouped_observations test_batch_observations test_care_routines test_brushing_schedules test_reminder_choices_activity test_today_tasks_and_forms test_inline_tasks test_routine_cloud_atomic test_frequency_recovery test_trends_age_axes test_reports_themes test_v262_maintenance test_retention_frontend test_claude_bugfix_20261030 test_guest_pet_delete test_guest_pet_groups test_group_backup test_group_walk_obs test_walk_unfinished_prompt test_group_home_identity test_pet_documents test_archive_backup test_offline_queue test_med_not_today test_fund_categories test_fund_native_keyboard test_video_mobile_numeric test_backup_preferences test_backup_preferences_restore test_custom_trackers_ui test_custom_trackers_backup test_custom_trackers_concurrency test_custom_fund_categories test_fund_pagination test_csv_export test_csv_export_guardrails test_dose_csv_followup test_record_editing test_storage_failclosed test_postsave_reporting test_cloud_mock test_cloud_races test_photo_account_switch \
         test_profile_backup test_mobile_backup_share test_guest_restore test_logout_confirmation test_email_cooldown test_magic_link_in_app \
         test_email_otp_flow test_google_social_auth test_real_indexeddb_restore test_e1_data test_legacy_blob_photos test_integrity_races test_e2_care_correctness \
         test_dose_actual_status test_diary_photo_management test_cloud_photo_delete test_first_run_minimal test_empty_states test_accessibility_basics test_boundary_data test_content_guards test_backup_ungated_drill test_settings_entry test_tabs_memories test_gallery_paging_orphans test_date_inputs test_routine_suggestions test_performance_budget test_legacy_lossless test_dose_conflict_sync test_backup_encryption test_guest_erase_all test_offline_scope test_family_sharing_ui test_observation_photos test_fund_pie_chart test_memorial_mode test_observation_photos_cloud test_memorial_words sweep_all_buttons test_delete_account_ui test_web_push_ui test_retention_cloud test_batch8_features test_record_delete; do
  run python3 "tests/$t.py"
done
for extra in tests/test_v25*.py; do [ -e "$extra" ] && run python3 "$extra"; done
if [ "${WEBKIT:-0}" = 1 ]; then
  run python3 tests/test_webkit_smoke.py
  # 需要 WebKitGTK 的 WebKitWebDriver（Debian/Ubuntu：webkit2gtk-driver 與 xvfb）
  for w in 390 320; do run node tests/test_family_lab.mjs webkit $w; run node tests/test_family_english.mjs webkit $w; done
  for t in test_english_sentence_leaks test_english_word_breaks test_refused_backup_no_trace test_english_weight_reminders test_quick_observation_templates test_diet_brand test_csv_export test_csv_export_guardrails test_dose_csv_followup test_custom_fund_categories test_fund_native_keyboard test_video_mobile_numeric test_backup_preferences test_backup_preferences_restore test_observation_history_browse test_fund_pagination test_real_indexeddb_restore test_e1_data test_offline_pwa_shell test_integrity_races test_e2_care_correctness test_magic_link_in_app test_email_otp_flow test_google_social_auth test_memories_calendar test_observations test_observations_cloud test_observations_backup test_frequency_recovery test_trends_age_axes test_reports_themes test_locale_numpad_theme test_frontend_handoff test_visual_feedback test_pending_task_color test_v262_maintenance test_retention_frontend test_dose_actual_status test_diary_photo_management test_cloud_photo_delete test_first_run_minimal test_empty_states test_accessibility_basics test_boundary_data test_content_guards test_backup_ungated_drill test_settings_entry test_tabs_memories test_gallery_paging_orphans test_date_inputs test_routine_suggestions test_performance_budget test_legacy_lossless test_dose_conflict_sync test_backup_encryption test_guest_erase_all test_offline_scope test_family_sharing_ui test_observation_photos test_fund_pie_chart test_memorial_mode; do
    run env PAWDAYS_BROWSER=webkit python3 "tests/$t.py"
  done
  run env PAWDAYS_BROWSER=webkit python3 tests/test_pd103_sitter_ui.py
  for extra in tests/test_daily_weight*.py; do [ -e "$extra" ] && run env PAWDAYS_BROWSER=webkit python3 "$extra"; done
  for extra in tests/test_v25*.py; do [ -e "$extra" ] && run env PAWDAYS_BROWSER=webkit python3 "$extra"; done
  run env PAWDAYS_BROWSER=webkit python3 tests/test_e3_ui_copy_contrast.py
fi
echo "passed=$pass failed=$fail"; for f in "${failed[@]}"; do echo "  - $f"; done
[ "$fail" = 0 ]

