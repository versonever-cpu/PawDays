"""Regression guard for PawDays private-photo Storage policies.

Runs without database credentials. Live SQL is checked by Supabase advisor and
read-only policy inspection before the patch is applied.
"""
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
PATCH = BASE / "supabase" / "patches" / "fix-private-photo-policies-approval-required.sql"
sql = PATCH.read_text(encoding="utf-8")
assert sql.lower().count("create policy pawdays_file_") == 3, "Expected read, insert and delete policies"
assert sql.count("storage.foldername(storage.objects.name)") == 6, "Always qualify outer object path"
assert "storage.foldername(p.name)" not in sql, "Do not derive object path from a pet's name"
assert "bucket_id = 'pawdays-private'" in sql, "Policies must be private-bucket scoped"
assert sql.lower().count("p.owner_id = (select auth.uid())") == 3, "Keep ownership checks"
assert sql.lower().count("begin;") == 1 and sql.lower().count("commit;") == 1, "Make policy replacements atomic"
print("PawDays private-photo policy patch static checks passed (not applied to Supabase)")
