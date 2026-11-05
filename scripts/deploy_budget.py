"""Netlify production-deploy budget for PawDays (Free credit-based plan).

Counts commits on main in the current UTC calendar month that changed published
site files (each one triggers a production deploy, 15 credits). Docs/tests-only
commits are skipped by scripts/netlify-ignore.sh and are not counted.

Usage:
  python scripts/deploy_budget.py                 # report this month
  python scripts/deploy_budget.py --pr-ref HEAD   # also: would this PR deploy? fail if over hard cap

Limits: cannot see manual dashboard deploys, bandwidth or request usage, or the
real billing-cycle date. Netlify's billing page is the source of truth.
Requires full git history of origin/main (actions/checkout fetch-depth: 0).
"""
import argparse, datetime, subprocess, sys

MONTHLY_CREDITS = 300          # Netlify Free plan
CREDITS_PER_DEPLOY = 15        # production deploy
TRAFFIC_RESERVE = 60           # bandwidth/requests/buffer, never spent on deploys
HARD_CAP = (MONTHLY_CREDITS - TRAFFIC_RESERVE) // CREDITS_PER_DEPLOY  # 16
PLANNED_CAP = 10               # weekly release windows + emergency slots (see docs/DEPLOY_POLICY.md)
# Production deploys git history cannot infer (made before the skip rule existed, or manual
# dashboard deploys). Add one line per known deploy: 'YYYY-MM': [(date, sha, note), ...].
KNOWN_EXTRA_DEPLOYS = {
    '2026-11': [('2026-11-05', 'cef8330', 'PR #19 skills (docs-only; deployed before skip rule existed)')],
}
SITE_PATHS = ['index.html', 'app.js', 'backup.js', 'style.css', 'config.js',
              'manifest.webmanifest', 'icons', 'netlify.toml']


def git(*args):
    return subprocess.run(['git', *args], check=True, capture_output=True, text=True).stdout.strip()


def changes_site(base, head):
    return bool(git('diff', '--name-only', base, head, '--', *SITE_PATHS))


def month_deploys(main_ref, now):
    start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    commits = git('log', main_ref, '--first-parent', f'--since={start.isoformat()}', '--format=%H %cI %s').splitlines()
    deploys = []
    for line in reversed(commits):
        sha, when, subject = line.split(' ', 2)
        parent = git('rev-parse', f'{sha}^1')
        if changes_site(parent, sha):
            deploys.append((when[:10], sha[:7], subject))
    extra = [d for d in KNOWN_EXTRA_DEPLOYS.get(f'{now:%Y-%m}', []) if d[1] not in {x[1] for x in deploys}]
    return sorted(deploys + extra)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--main-ref', default='origin/main')
    ap.add_argument('--pr-ref')
    a = ap.parse_args()
    now = datetime.datetime.now(datetime.timezone.utc)
    deploys = month_deploys(a.main_ref, now)
    used = len(deploys)
    print(f'{now:%Y-%m} production deploys: {used} '
          f'(~{used * CREDITS_PER_DEPLOY} of {MONTHLY_CREDITS} credits)')
    for d in deploys:
        print('  ', *d)
    print(f'Planned cap {PLANNED_CAP}, hard cap {HARD_CAP} (keeps {TRAFFIC_RESERVE} credits for traffic). '
          f'Remaining before hard cap: {HARD_CAP - used}')
    if a.pr_ref:
        base = git('merge-base', a.main_ref, a.pr_ref)
        if not changes_site(base, a.pr_ref):
            print('This PR changes no published files: merging will NOT deploy (0 credits).')
            return 0
        print(f'This PR changes published files: merging uses 1 production deploy (deploy #{used + 1} this month).')
        if used + 1 > HARD_CAP:
            print('BLOCKED: over the monthly hard cap. Wait for the next billing cycle or get owner approval.')
            return 1
        if used + 1 > PLANNED_CAP:
            print('WARNING: above the planned cap; only merge for data-loss, security or site-down fixes.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
