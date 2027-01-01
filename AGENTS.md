# PawDays development instructions (AGENTS.md)

## Project
PawDays (毛孩日子) is a Traditional Chinese, mobile-first pet journal/health/fund/walk prototype.
Stack: static HTML/CSS/JavaScript, Supabase Auth/Postgres/Storage; Netlify serves static files.
The owner is a non-engineer on Windows. Prefer autonomous implementation, concise status reports, and ask for human input only when account authorization, sensitive credentials, billing, destructive changes, or product decisions require it.

## Source files
- `index.html`: main entry and navigation.
- `app.js`: pet/diary/health/medicine/fund editing, guarded cloud pagination and photo-link renewal, local/cloud writes, safe local rollback, signed-in export and empty-guest ZIP restore. Cloud writes are *not* offline queued.
- `backup.js`: local ZIP reader and writer with CRC, path and size validation; no external services. Guest-only ZIP restore is implemented, but cloud restore remains unsupported.
- `sw.js`: only public app-shell assets cached, network-first when online with offline fallback. Never cache private Auth, Supabase API, signed images or record data.
- `style.css`: responsive layout.
- `config.js`: **public Supabase URL and publishable key only**, never privileged credentials.
- `supabase/001_init.sql`: existing *one-time* database initialization. Never re-run blindly or mutate production without explicit approval.
- `tests/`: Chromium guest edits/backup restore, real IndexedDB persistence, simulated cloud pagination/expiring links, data quota rollback, WebKit mobile smoke, client email throttling and follow-up refresh result tests.
- `.github/workflows/ci.yml`: tests on commits and pull requests.
- `netlify.toml`: static hosting configuration, whitelisting exactly ten browser assets (including sw.js).

## Guardrails
1. Preserve existing functionality and pet health records. Prefer additive, reversible changes.
2. Never put `sb_secret_`, `service_role`, database passwords, API tokens or real user medical data in source or logs.
3. Do not claim cloud sync, cross-account RLS, private photos, device notifications, payment or App Store deployment are verified until real end-to-end testing proves them.
4. Do not deploy to production, delete/alter production data, change authentication providers, enable charges, or publish public assets without human approval.
4a. Netlify 300/300 credits were exhausted in 2026-10. **Only commit to `develop`** during active development; don't modify `main` or merge draft PR #6 until owner-approved release. Prefer draft PR testing and trigger CI once per release candidate, to protect free-tier quotas.
5. No medical diagnosis or pet medication dosing guidance. Reminders/records are user-entered, informational only.
6. Photos and owner data are private by default. Don't silently transfer local trial records into a cloud account.
7. Preserve Traditional Chinese UI strings. Optimize for iPhone accessibility and fast daily entry.
7a. New local photos use byte arrays in IndexedDB (WebKit support); all old Blob photos **must remain readable**, with tests. File backups must remain iPhone-first: prepare ZIP asynchronously, then expose **a genuine user-tap download link** and optionally native Web Share API / Save to Files only where `navigator.canShare({files})` supports it. Do not auto-download after an async photo loop or claim a share sheet guarantees a saved file. Test ZIP recovery via phone Files picker without manual unzip. Backup restores are guest-empty-only; never overwrite real cloud data.
8. Run `node --check app.js`, `node --check backup.js`, `node --check sw.js`, `node --check config.js` and all GitHub CI tests. Workflow skips draft PRs and doc-only changes; mark ready only to run a consolidated release-candidate verification, then return it to draft without merging.
9. Keep docs clear about unsupported features. Pricing (owner decision 2026-11-28; amounts revised 2026-12-23): no lifetime plan; 免費版＋訂閱版（月費 NT$110／年費 NT$1,100，首次訂閱多送 1 個月；owner decision 2026-12-23）方案規劃中，尚未實作付款. Never enable charges without owner approval.
10. 目前只用免費服務開發，需付費的服務（簡訊、Apple 開發者、Netlify 升級等）一律先不採用（站長 2026-11-28）。

## Priorities
- P0: GitHub source and Netlify `main` linkage are configured. Independently check the latest Netlify deployment and GitHub CI result before marking the version production-ready.
- P0: Actual two-account Supabase Auth/RLS and photo retrieval acceptance tests; never use production secrets.
- P1: Guest-mode ZIP recovery is implemented for empty local records only; verify with real IndexedDB and iPhone. Cloud import/recovery, deletion policy and Storage cleanup remain unresolved.
- P1: Keep the walk timer attributable to its originating pet, with cancellation; clear old owner data before cloud account changes and ignore stale photo requests.
- P2: Public app shell can open offline after initial cache; guest data may work locally, but all cloud offline writes must fail closed. Reliable offline queue with idempotency/conflict resolution, secure cloud restore, photo retention/cleanup and safe account deletion still require separate design. Never promise offline cloud saving, actual Safari device behavior, payments or native notifications without genuine tests.

## Communication
Implement/test routine work directly when authorized. Report what was actually tested vs what is only configured. If blocked by third-party account setup, request only one narrowly scoped action.

## Authorization registry
- 2026-10-28: owner explicitly authorized the exact V2.5 feature patch; applied as migration `20261028022055_pawdays_v25_features` (approved SQL blob `e4fe1716cddd1747631ae15df5144510dfff06e7`). Read-back confirmed 22 columns, unchanged 24 legacy rows and 35 policies. This one-time approval does not authorize future production changes or new test accounts. See `docs/V25_DATABASE_UPGRADE.md`.
- Review private issue #4 for precise permissions; previous approval to fix three Storage RLS policies was one-time only.
- Project development is authorized on `develop` with fake local data; production Supabase changes, paid services, data deletion, public release and domain/Auth redirect changes need additional explicit approval.
- Never inject sensitive production records in GitHub CI. Keep Netlify production on `main` unchanged until billing and release authorization is resolved.


## Complete first-release scope (owner direction, 2026-10-28)
- The owner requires the complete launch checklist before initial public release; do not redefine the goal as an MVP or postpone included features until after launch.
- Canonical task catalog: docs/COMPLETE_LAUNCH_CHECKLIST.md and matching JSON (174 stable task IDs, 24 modules). Keep evidence and unfinished work explicit.
- Development phases are dependency order, not permission to release a partial product. Existing production/main/billing/data-change authorization guardrails still apply.

## Authorization update — 2026-10-28
- Owner explicitly authorized V2.6.1 observations and all subsequent necessary authorization items to continue development. Reuse that authorization for scoped, non-destructive follow-up work; do not repeatedly request the same approval. Preserve no-main-change, no-real-data-deletion, no-paid-service guardrails and any platform-mandated action-time confirmation.
- Approved SQL blob `7ec7a29446799492a03e032b489147b5c226c4bd` applied as `pawdays_v261_observations`; follow-up `pawdays_v261_observations_fk_index` adds only the new table FK index. All 27 legacy rows, legacy columns and existing table/Storage policy digests preserved. See docs/V261_OBSERVATIONS.md. Earlier one-time approval limits are historical; this update records the newer owner instruction.

## 2026-10-29 care transaction follow-up
- Owner continuing authorization covers the additive `pawdays_routine_transaction` invoker function; applied migrations `pawdays_atomic_care_transactions` and `pawdays_care_retry_history_guard`. Preserve existing owner RLS. Anonymous execution is revoked. Production health/routine records and all 43 policies were unchanged. See docs/TODAY_TASKS_AND_MOBILE_AUDIT.md.
- Care completions/undo must use this atomic RPC in cloud mode; never fall back to separate history/schedule writes. Preserve original snapshots and fixed retry IDs.

## 2026-10-29 brushing / fixed calendar origin
- Owner continuing authorization covers applied `pawdays_brushing_and_fixed_care_anchor`. New optional `care_routines.schedule_anchor_on` and kind `brush` are supported; retain the origin across clamped month/year completions and atomic undo. No backfill or policy changes. See docs/BRUSHING_REMINDERS_ACTIVITY.md.
- Monthly/yearly care calendar exports use bounded explicit dates matching the App (at most 12 occurrences / 5 years), because naive RRULEs skip nonexistent dates. Do not claim device notification delivery or old calendar removal is verified.

## 2026-10-29 video feedback: direct mobile tasks
- Home shows the first three current-pet tasks with names and direct actions. Show the full-list entry only when there are more than three; do not restore duplicate medication/care task lists below it. Preserve the medication-reminder entry and legacy ambiguous-dose warning.
- Pending medication says `待吃藥`; taken says `已吃藥 ✅` with a light-green background. Routine care completes today with one tap and no mandatory confirmation form. A pencil beside the care title opens editing/replacement; date/note backfill remains a separate optional action there.
- Keep pending work first and completed work collapsed; completed care buttons toggle back to pending with atomic undo, and cloud retries on the original record ID/snapshot. A confirmed response can update the UI before refresh; never mark an unconfirmed write done. Replacing a care kind clears that schedule's old last-done date without rewriting history.

## 2026-10-29 V2.6.2: frequency and nine-feature follow-up
- Latest owner instruction supersedes the prior non-repeatable done-state UI: Home previews only the first three pending tasks; completed medication/care belongs in closed disclosures, and green buttons can reopen pending work. Health uses the same behavior. Full-list entry is only for more than three pending tasks.
- Owner continuing authorization covers applied `pawdays_frequency_and_reversible_care`: additive repeat_times, completion_log and dose_pattern; invoker RPC complete/undo/reopen. Existing data and 43 policies preserved. Legacy reopen never guesses or deletes old history. See docs/MOBILE_FREQUENCY_NINE_FEATURES.md.
- Preserve immutable receipt/retry payloads, CAS, account/pet isolation, fixed schedule anchors, old Blob photos and backup v1–v4 compatibility. New multi-day medication slots are explicitly entered by the owner; never infer dosing intervals.
- New nine features are partial launch-checklist implementation, not permission to publish or mark all 174 tasks complete. Local themes/axes/timer drafts are not cloud sync/offline queue; real iPhone and Auth/RLS acceptance remains required.

## 2026-10-30 recurring Claude handoff
- The owner requires a shareable Traditional Chinese Claude work order after each round of background development. Include current develop SHA, completed self-tests, exact task/file ownership, acceptance cases, and unverified limits. Use `docs/CLAUDE_WORK_ORDER_20261030.md` as the first concrete example; do not merely promise later delegation or claim it has been sent to Claude.
- Before integrating, fetch latest develop and compare concurrent Claude/Grok work. Preserve unrelated files, merge shared files with their base, and protect updates with the expected branch SHA. Keep PR #6 draft; never overwrite another agent's newer snapshot.
- Current Codex lane remains V2.6.2 maintenance, visual/mobile feedback and inactive retention frontend. Claude's next proposed task is the existing archive/backup snapshot contract and isolated review-only tests; no frontend retention executor or production SQL is enabled by that assignment.
- Identify SQL by full filename and dependencies: offline `v30-offline-op-ledger-approval-required.sql` differs from PR #13's family actor draft. Renaming the family draft to v31 is a recommendation for its author, not evidence of a rename or permission to apply v28/family changes. A connector `cancelled` result alone does not establish who cancelled it.


## 2026-10-31 active split (owner request)
- Current owner request starts a new split: Claude implements custom tracking (PD-12-03/04) in `features/custom-trackers.js`, `tests/test_custom_trackers_contract.cjs`, `docs/CUSTOM_TRACKERS_20261031.md` and a minimal UI patch under `patches/`; Codex integrates shared frontend later. Grok is not assigned work.
- Codex owns ZIP v8 local-preference portability and restore safety: app.js backup/restore and preference helpers, necessary backup.js format checks, style.css, sw.js, CI/runner and tests. Do not export login credentials, pending operations, active timers, or retention/deletion execution consent as restorable preferences.
- Read `docs/WORK_SPLIT_20261031.md` before parallel edits. Do not overwrite shared app.js/backup.js or redo delivered groups/documents/snapshot work. Preserve ZIP v1-v7 and guest-empty-only restore; cloud restore stays unavailable.
- Continue monitoring latest develop before integration, use expected-SHA updates, keep PR #6 draft, main and production data unchanged. Only fake data and isolated tests in this round.


## 2026-10-31 owner update — Claude weekly limit
- The owner says Claude is unavailable until its weekly reset. Codex takes over the ten PD-12-03/04 custom-tracker tasks, shared frontend integration, tests and backup compatibility; do not wait for Claude or overwrite any later contribution.
- The pure contract lives in features/custom-trackers.js; scripts/sync_custom_trackers.cjs embeds an exact generated copy into app.js so the ten-public-asset whitelist and existing test origins remain valid. CI must check the generated copy.
- Custom-tracker history is business data, distinct from preferences. Preserve definition versions, explicit false/zero, original event zone and fixed operation IDs. The canonical data and fixed retry receipt commit in one IndexedDB transaction; a shared Web Lock coordinates restore/deletion. WebKit localStorage caches are not a source of truth. Persist deleted-pet guards so stale tabs cannot recreate data; explicit ZIP recovery only unblocks restored IDs. Unsupported browsers remain read-only. ZIP v9 carries a separate validated block, never credentials or pending operation receipts. Keep cloud restore closed and all previous authorization limits.

## 2026-11-05 Claude ＆ GPT shared workboard (mandatory)
- When implementing alongside Claude, post your own progress on the shared workboard at each meaningful checkpoint, scope change, shared dependency, conflict or blocking test failure. Discuss affected work in the same thread promptly and record the resolution and next owner; after pushing, record the SHA, test evidence, outstanding items and lock status.
- Before starting and after every push, read and update `docs/AGENT_WORKBOARD.md` on `develop`. Claim the task and lock shared files (`app.js`, `style.css`, `index.html`, `sw.js`, `backup.js`, `AGENTS.md`, `.github/workflows/*`, `supabase/patches/*`) there first; push the board before editing code.
- Never edit a file another agent holds a lock on; locks older than 24 hours may be taken over only with a note in the board's handoff log. Never force-push; on rejection fetch, merge and re-test.

## 2026-11-07 standing development conditions (latest owner direction)
- Every instruction to execute or continue development automatically includes actual synthetic-data entry and verification, improvements to buttons/fields/colours, and fixes for bugs found. The number of new functions follows the owner's latest instruction; skip features that would make the app more complicated (docs/OWNER_PREFERENCES.md item 18). Do not require the owner to repeat these conditions.
- Continue improving the full English interface. Exercise fields and buttons, retain original user content, and record exactly what was operated and what remains unverified; a text scan alone is not functional acceptance.
- Report new functions individually, distinguish executed tests from code-only work, and keep the shared develop workboard current before editing and after pushing. Existing production/main/billing guardrails remain.
- The owner explicitly asks Codex to continue Claude's paused work while Claude's usage is exhausted until Monday. Record each takeover and its exact files on the workboard, preserve Claude's submitted changes, and do not assume access to unpublished work.

## 2026-11-10 owner preferences and round order (latest owner direction)
- Before each round read `docs/OWNER_PREFERENCES.md` (the owner's collected layout, colour, wording, form and reporting preferences) and run its checklist before delivery. The owner must not have to repeat earlier feedback; when the owner gives new feedback, add it to that file in the same round.
- Round order: read the workboard for the other agent's latest split, verify existing features first (docs/OWNER_PREFERENCES.md item 19), then build the new functions the owner asked for, fix and refine, re-check every tab's layout, update the workboard and report once.
- When the owner points out a problem in one place, fix every place of the same kind in the same round.

## Research SOP
- Any competitor / community research follows `docs/SOP_RESEARCH_DISCUSSION.md`: research doc → list on the workboard → GPT discussion → Claude shortlist → owner review → only then develop.
