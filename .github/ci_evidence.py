"""Diagnostic only, never merge: run this shard's share of the browser-smoke commands and list every red one instead of stopping at the first."""
import json,os,subprocess,sys,time
i,n=int(sys.argv[1]),int(sys.argv[2]);bad=[]
for k,c in enumerate(json.load(open(sys.argv[3] if len(sys.argv)>3 else '.github/ci_evidence.json'))):
    if k%n!=i:continue
    t=time.time()
    try:r=subprocess.run(['bash','-e','-o','pipefail','-c',c],capture_output=True,text=True,timeout=1500);rc,o=r.returncode,r.stdout+r.stderr
    except subprocess.TimeoutExpired as e:rc,o=124,'timeout'
    print(f'RESULT {rc} {round(time.time()-t)}s {c[:150]!r}',flush=True)
    if rc:bad.append(c);print('\n'.join('  | '+l for l in o.splitlines()[-60:]),flush=True)
print('RED',len(bad));sys.exit(bool(bad))
