"""PD-17 storage/RLS draft is review-only. No database connection and no apply."""
from pathlib import Path
import re
sql = Path(__file__).resolve().parents[1].joinpath('supabase/patches/documents-draft-approval-required.sql').read_text(encoding='utf-8')
code = re.sub(r'/\*.*?\*/', '', sql, flags=re.S)
code = re.sub(r'--.*?$', '', code, flags=re.M)
assert '不得套用' in sql and 'DRAFT ONLY' in sql
assert 'service_role' not in sql and 'sb_secret_' not in sql
assert 'PD-13' in sql and 'pet_members' in sql
assert 'pet_members' not in code, 'household membership must stay commented until PD-13 is applied'
assert not re.search(r'\bto\s+(anon|public)\b', code, re.I)
assert 'drop policy' not in code.lower()
assert 'pawdays_file_' not in code
assert code.lower().count('begin;') == 1 and code.lower().count('commit;') == 1
assert len(re.findall(r'create policy pawdays_document_', code, flags=re.I)) == 7
assert "bucket_id = 'pawdays-private'" in code
assert "(storage.foldername(storage.objects.name))[2] = 'documents'" in code
assert code.count("(storage.foldername(storage.objects.name))") == 6
assert "visibility = 'owner'" in code
assert 'enable row level security' in code.lower()
assert 'revoke all on public.pet_documents from public, anon' in code
assert "storage_path !~* 'https?://'" in code
assert 'update storage.buckets' not in code.lower()
print('PD-17 document policy draft is owner-only and not applied')
