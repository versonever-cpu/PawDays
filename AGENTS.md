# PawDays development instructions (AGENTS.md)

## Project
PawDays (毛孩日子) is a Traditional Chinese, mobile-first pet journal/health/fund/walk prototype.
Stack: static HTML/CSS/JavaScript, Supabase Auth/Postgres/Storage; Netlify serves static files.
The owner is a non-engineer on Windows. Prefer autonomous implementation, concise status reports, and ask for human input only when account authorization, sensitive credentials, billing, destructive changes, or product decisions require it.

## Source files
- `index.html`: main entry and navigation.
- `app.js`: all user-facing interactions, pet editing, local/cloud persistence and private ZIP export orchestration.
- `backup.js`: local ZIP reader and writer with CRC, path and size validation; no external services. Guest-only ZIP restore is implemented, but cloud restore remains unsupported.
- `style.css`: responsive layout.
- `config.js`: **public Supabase URL and publishable key only**, never privileged credentials.
- `supabase/001_init.sql`: existing *one-time* database initialization. Never re-run blindly or mutate production without explicit approval.
- `tests/test_local_ui.py`: Playwright smoke tests.
- `.github/workflows/ci.yml`: tests on commits and pull requests.
- `netlify.toml`: static hosting configuration, whitelisting exactly nine browser assets.

## Guardrails
1. Preserve existing functionality and pet health records. Prefer additive, reversible changes.
2. Never put `sb_secret_`, `service_role`, database passwords, API tokens or real user medical data in source or logs.
3. Do not claim cloud sync, cross-account RLS, private photos, device notifications, payment or App Store deployment are verified until real end-to-end testing proves them.
4. Do not deploy to production, delete/alter production data, change authentication providers, enable charges, or publish public assets without human approval.
4a. Netlify 300/300 credits were exhausted in 2026-10. **Only commit to `develop`** during active development; don't modify `main` or merge draft PR #6 until owner-approved release. Prefer draft PR testing and trigger CI once per release candidate, to protect free-tier quotas.
5. No medical diagnosis or pet medication dosing guidance. Reminders/records are user-entered, informational only.
6. Photos and owner data are private by default. Don't silently transfer local trial records into a cloud account.
7. Preserve Traditional Chinese UI strings. Optimize for iPhone accessibility and fast daily entry.
8. Run `node --check app.js`, `node --check config.js`, and `python tests/test_local_ui.py` (with Playwright and Chromium installed) after changes.
9. Keep docs clear about unsupported features, especially the unimplemented NT$490 lifetime purchase.

## Priorities
- P0: GitHub source and Netlify `main` linkage are configured. Independently check the latest Netlify deployment and GitHub CI result before marking the version production-ready.
- P0: Actual two-account Supabase Auth/RLS and photo retrieval acceptance tests; never use production secrets.
- P1: Guest-mode ZIP recovery is implemented for empty local records only; verify with real IndexedDB and iPhone. Cloud import/recovery, deletion policy and Storage cleanup remain unresolved.
- P1: Keep the walk timer attributable to its originating pet, with cancellation; clear old owner data before cloud account changes and ignore stale photo requests.
- P2: Offline write queue and error recovery; native iOS path and subscription/store policy only after data safety is verified.

## Communication
Implement/test routine work directly when authorized. Report what was actually tested vs what is only configured. If blocked by third-party account setup, request only one narrowly scoped action.
