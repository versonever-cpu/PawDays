# PawDays engineering status — 2026-10-27

## Completed and verified
- Private repository `versonever-cpu/PawDays` contains extracted, editable source files (not just the original ZIP).
- Local Chromium smoke tests passed for pet creation, diary, health, medication, fund totals, guest persistence, account modal, and walk cancellation.
- Cross-pet walk timer confusion is guarded against in `app.js`.
- GitHub Actions workflows are installed: `ci.yml` performs syntax/browser tests and verifies the deployment output whitelist; import workflow successfully unpacked source.
- `netlify.toml` builds only eight approved browser files into `dist/`; SQL, ZIP, docs and tests are excluded from public hosting.
- `AGENTS.md` documents guardrails and autonomous development rules for Codex.

## Not yet verified / do not claim complete
- GitHub Actions CI result for the latest commit: workflow is configured, but green run status not independently obtained.
- Existing Netlify site `cosmic-fairy-b02808` is still a manually deployed site until the owner authorizes GitHub linking.
- Supabase live Email magic-link login, cross-device persistence, two-account RLS, private photo access, and Storage cleanup.
- iOS native notifications, TestFlight, paid lifetime unlock, Apple purchases and subscriptions.

## External action blocking automatic production updates
On existing Netlify site, authorize connection to private GitHub repository `versonever-cpu/PawDays` (branch `main`) under:
Project configuration → Developer settings → Continuous deployment → Repository → Link repository.

The Git connection will deploy commits automatically to the existing site. Do not grant unnecessarily broad GitHub repository permissions.

## Security notes
- Supabase publishable key in `config.js` is designed for public clients. Never add service_role, `sb_secret_`, database credentials, or API bearer tokens to this repository.
- All live end-to-end acceptance tests must use disposable test pets and records. No real vet reports until backups, exports, deletion and RLS are validated.
- Public website users should be treated as beta testers, not production healthcare-record customers.

## Recommended next tasks
1. Link Netlify project to GitHub; confirm initial site deploy serves the current account dialog and the corrected walk timer.
2. Set Supabase Auth HTTPS redirect allow-list to the actual Netlify site.
3. Verify two distinct users cannot read each other's rows or images.
4. Improve photo backup/restore and account/data deletion before wider beta access.
