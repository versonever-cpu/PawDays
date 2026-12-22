"""Launch checklist consistency (my lane: 清單／交接／STATUS 一致性覆核).
Checks COMPLETE_LAUNCH_CHECKLIST.md and .json agree, statuses are from the allowed set,
a box is ticked only for 已驗收完成, task_count is right, and every repo path cited as
evidence actually exists on this branch (paths on other unmerged branches are reported, not hidden)."""
from pathlib import Path
import json,re,sys
ROOT=Path(__file__).resolve().parents[1]
md=(ROOT/'docs/COMPLETE_LAUNCH_CHECKLIST.md').read_text(encoding='utf-8')
data=json.loads((ROOT/'docs/COMPLETE_LAUNCH_CHECKLIST.json').read_text(encoding='utf-8'))
items=[]
def walk(o):
 if isinstance(o,dict):
  if str(o.get('id','')).startswith('PD-') and 'status' in o: items.append(o)
  for v in o.values(): walk(v)
 elif isinstance(o,list):
  for v in o: walk(v)
walk(data)
errors=[];warnings=[]
allowed=set(data['status_values'])
mdrows=re.findall(r'- \[( |x)\] \*\*(PD-\d\d-\d\d)｜([^*]+)\*\*\n  - 狀態：([^；\n]+)',md)
byid={i['id']:i for i in items}
if len(byid)!=len(items): errors.append('duplicate ids in json')
if data.get('task_count')!=len(items): errors.append(f"task_count {data.get('task_count')} != {len(items)} items")
if len(mdrows)!=len(items): errors.append(f'md has {len(mdrows)} items, json has {len(items)}')
for box,pid,title,status in mdrows:
 j=byid.get(pid)
 if not j: errors.append(f'{pid}: in md, missing in json');continue
 if j['title']!=title.strip(): errors.append(f'{pid}: title differs md={title!r} json={j["title"]!r}')
 if j['status']!=status.strip(): errors.append(f'{pid}: status differs md={status!r} json={j["status"]!r}')
 if status.strip() not in allowed: errors.append(f'{pid}: status {status!r} not in status_values')
 if (box=='x')!=(status.strip()=='已驗收完成'): errors.append(f'{pid}: checkbox [{box}] inconsistent with status {status!r}')
for pid in sorted(set(byid)-{r[1] for r in mdrows}): errors.append(f'{pid}: in json, missing in md')
# Evidence paths that should exist in this checkout.
pat=re.compile(r'(?<![\w/.-])((?:docs|tests|supabase/patches|features)/[\w./\-一-鿿]+?\.(?:md|py|mjs|cjs|sql|js|json))')
cited=set()
for i in items:
 for e in i.get('evidence',[]): cited.update(pat.findall(e))
for m in re.findall(r'\]\(([^)#\s]+\.md)\)',md): cited.add('docs/'+m if '/' not in m else m)
for m in pat.findall(md): cited.add(m)
missing=sorted(p for p in cited if not (ROOT/p).exists())
if len(cited)<20: errors.append(f'only {len(cited)} evidence paths parsed; parser likely broken')
for p in missing: warnings.append(f'cited path not in this branch: {p}')
# Relative links inside docs (STATUS, handoff, lane docs) must resolve.
for f in (ROOT/'docs').glob('*.md'):
 for link in re.findall(r'\]\(([^)#\s:]+)(?:#[^)]*)?\)',f.read_text(encoding='utf-8')):
  if not (f.parent/link).exists(): errors.append(f'broken link in docs/{f.name}: {link}')
for w in warnings: print('WARN',w)
for e in errors: print('FAIL',e)
print(f'{len(items)} items checked, {len(cited)} cited paths, {len(errors)} errors, {len(warnings)} missing evidence paths')
sys.exit(1 if errors else 0)
