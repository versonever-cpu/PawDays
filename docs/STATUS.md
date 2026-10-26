# PawDays engineering status — 2026-10-27

## Completed and verified
- Private repository `versonever-cpu/PawDays` contains extracted, editable source files (not just the original ZIP).
- Local Chromium smoke tests passed for pet creation, diary, health, medication, fund totals, guest persistence, account modal, and walk cancellation.
- Cross-pet walk timer confusion is guarded against in `app.js`.
- When moving from guest to a cloud account, or switching cloud users, in-memory records/photos are cleared before any network load; stale asynchronous table and signed-photo responses are ignored.
- GitHub Actions workflows are installed: `ci.yml` performs syntax/browser tests and verifies the deployment output whitelist; import workflow successfully unpacked source.
- `netlify.toml` builds only eight approved browser files into `dist/`; SQL, ZIP, docs and tests are excluded from public hosting.
- `AGENTS.md` documents guardrails and autonomous development rules for Codex.

## Not yet verified / do not claim complete
- GitHub Actions CI result for the latest commit: workflow is configured, but green run status not independently obtained.
- Netlify site `cosmic-fairy-b02808` is now linked to GitHub `main`. The owner supplied screenshots showing a Published deployment for commit `9c4a751` at 02:50 Asia/Taipei. Later commits must still be verified on Netlify.
- Supabase live Email magic-link login, cross-device persistence, two-account RLS, private photo access, and Storage cleanup.
- iOS native notifications, TestFlight, paid lifetime unlock, Apple purchases and subscriptions.

## Deployment state
GitHub integration has been authorized for the existing Netlify project. Do not confuse a screenshot of a successful earlier deployment with live verification of the latest commit. The Netlify project is still in private/test mode. CI and external deployed behavior must be independently verified before production usage.

## Security notes
- Supabase publishable key in `config.js` is designed for public clients. Never add service_role, `sb_secret_`, database credentials, or API bearer tokens to this repository.
- All live end-to-end acceptance tests must use disposable test pets and records. No real vet reports until backups, exports, deletion and RLS are validated.
- Public website users should be treated as beta testers, not production healthcare-record customers.

## Recommended next tasks
1. Confirm the latest Netlify site deploy corresponds to the current GitHub SHA, with the account dialog and updated privacy guards.
2. Set Supabase Auth HTTPS redirect allow-list to the actual Netlify site.
3. Verify two distinct users cannot read each other's rows or images.
4. Improve photo backup/restore and account/data deletion before wider beta access.
