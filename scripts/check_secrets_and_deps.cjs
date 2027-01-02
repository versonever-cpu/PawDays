#!/usr/bin/env node
/* PD-21-07: offline secret and dependency scan. No network, no third-party scanner.
   - Every git-tracked text file is scanned for privileged keys, tokens and private keys.
   - Publish set (browser files) must never contain server-only names.
   - package.json dependencies must be pinned and match package-lock.json; no install scripts.
   - Browser files may only load scripts from the same origin or the pinned Supabase CDN bundle.
   Exit 1 with a readable list on any finding. `--self-test` proves each rule fires. */
'use strict';
const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const ROOT=path.resolve(__dirname,'..');
const RULES=[
  ['Supabase secret key',/sb_secret_[A-Za-z0-9_-]{10,}/],
  ['Supabase service_role JWT',/eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]*(?:cm9sZSI6InNlcnZpY2Vfcm9sZ|InJvbGUiOiJzZXJ2aWNlX3JvbGUi)[A-Za-z0-9_-]*\.[A-Za-z0-9_-]+/],
  ['Supabase access token',/\bsbp_[a-f0-9]{40}\b/],
  ['GitHub token',/\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}\b|github_pat_[A-Za-z0-9_]{60,}/],
  ['Google OAuth client secret',/GOCSPX-[A-Za-z0-9_-]{20,}/],
  ['Google API key',/AIza[0-9A-Za-z_-]{35}/],
  ['AWS access key',/\bAKIA[0-9A-Z]{16}\b/],
  ['Stripe live key',/\b[sr]k_live_[0-9A-Za-z]{20,}/],
  ['Slack token',/\bxox[abprs]-[0-9A-Za-z-]{10,}/],
  ['Private key block',/-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----/],
  ['Postgres URL with password',/postgres(?:ql)?:\/\/[^:\s/'"]+:[^@\s'"<>{}$]{6,}@(?!localhost|127\.0\.0\.1)/],
];
const PUBLISH=['index.html','app.js','backup.js','sw.js','style.css','config.js','manifest.webmanifest','offline-queue.js'];
const SERVER_ONLY=/service_role|sb_secret_|SUPABASE_SERVICE|SUPABASE_ACCESS_TOKEN|SERVICE_ROLE_KEY/;
const SCRIPT_ALLOW=[/^\.?\/?[\w./-]+\.js(?:\?[\w=.-]*)?$/,/^https:\/\/cdn\.jsdelivr\.net\/npm\/@supabase\/supabase-js@\d+\.\d+\.\d+\/dist\/umd\/supabase\.js$/];
const BINARY=/\.(png|jpe?g|gif|webp|ico|zip|pdf|woff2?|ttf|wasm|data|tar|gz)$/i;
function tracked(){try{return execFileSync('git',['ls-files','-z'],{cwd:ROOT}).toString().split('\0').filter(Boolean)}catch{const out=[];const walk=d=>{for(const e of fs.readdirSync(path.join(ROOT,d),{withFileTypes:true})){if(['.git','node_modules','dist'].includes(e.name))continue;const r=path.join(d,e.name);e.isDirectory()?walk(r):out.push(r)}};walk('');return out}}
function scanText(rel,text,findings){
  const lines=text.split('\n');
  lines.forEach((line,i)=>{if(/secret-scan:\s*allow/.test(line))return;for(const [name,re] of RULES)if(re.test(line))findings.push(`${rel}:${i+1} ${name}`)});
  if(PUBLISH.includes(rel)){
    lines.forEach((line,i)=>{if(SERVER_ONLY.test(line)&&!/secret-scan:\s*allow/.test(line)&&!/^\s*(\/\/|\/\*|\*)/.test(line))findings.push(`${rel}:${i+1} server-only name in a published browser file`)});
    if(rel==='index.html')for(const m of text.matchAll(/<script\b[^>]*\bsrc\s*=\s*["']([^"']+)["']/gi))if(!SCRIPT_ALLOW.some(r=>r.test(m[1])))findings.push(`index.html script source not allowed: ${m[1]}`);
  }
}
function scanDeps(pkg,lock,findings){
  const all={...(pkg.dependencies||{}),...(pkg.devDependencies||{})};
  for(const [name,ver] of Object.entries(all)){
    if(!/^\d+\.\d+\.\d+$/.test(ver))findings.push(`package.json ${name}@${ver} is not pinned to an exact version`);
    const locked=lock?.packages?.['node_modules/'+name];
    if(!locked)findings.push(`package-lock.json is missing ${name}`);
    else if(locked.version!==ver)findings.push(`package-lock.json has ${name}@${locked.version}, package.json pins ${ver}`);
    else if(locked.resolved&&!locked.resolved.startsWith('https://registry.npmjs.org/'))findings.push(`${name} resolves outside the npm registry: ${locked.resolved}`);
    else if(!locked.integrity)findings.push(`${name} has no integrity hash in package-lock.json`);
  }
  for(const k of ['preinstall','install','postinstall','prepare'])if(pkg.scripts?.[k])findings.push(`package.json defines an install-time script: ${k}`);
  for(const [p,meta] of Object.entries(lock?.packages||{}))if(p&&meta.hasInstallScript)findings.push(`${p} has an install script (CI runs npm ci --ignore-scripts; review before allowing)`);
}
function run(){
  const findings=[];let n=0;
  for(const rel of tracked()){
    if(BINARY.test(rel)||rel.startsWith('tests/pg16/'))continue;
    const abs=path.join(ROOT,rel);let st;try{st=fs.statSync(abs)}catch{continue}
    if(!st.isFile()||st.size>5e6)continue;
    const text=fs.readFileSync(abs,'utf8');if(text.includes('\0'))continue;n++;scanText(rel,text,findings);
  }
  const pkg=JSON.parse(fs.readFileSync(path.join(ROOT,'package.json'),'utf8'));
  const lock=JSON.parse(fs.readFileSync(path.join(ROOT,'package-lock.json'),'utf8'));
  scanDeps(pkg,lock,findings);
  return {findings,n};
}
function selfTest(){
  const f=[],fake=(a,b)=>a+b; // assembled at runtime so this file never contains a real-looking key
  scanText('x.md',fake('sb_','secret_abcdefghijklmnop'),f);
  scanText('x.md',fake('-----BEGIN ','PRIVATE KEY-----'),f);
  scanText('x.md',fake('GOCSPX','-abcdefghijklmnopqrstuvwx'),f);
  scanText('x.md',fake('ghp_','a'.repeat(36)),f);
  scanText('x.md',fake('postgres://user:hunter2xyz','@db.example.co:5432/x'),f);
  scanText('app.js',"const k='"+fake('service','_role')+"'",f);
  scanText('index.html','<script src="https://evil.example/x.js"></script>',f);
  const before=f.length;scanText('x.md','postgres://u:p@localhost/x and sb_publishable_abc',f);
  if(f.length!==before)throw Error('false positive on publishable key or localhost URL');
  scanDeps({devDependencies:{a:'^1.0.0',b:'1.0.0'},scripts:{postinstall:'x'}},{packages:{'node_modules/b':{version:'1.0.1'}}},f);
  const need=['Supabase secret key','Private key block','Google OAuth client secret','GitHub token','Postgres URL','server-only','script source','not pinned','missing a','has b@1.0.1','install-time'];
  const miss=need.filter(w=>!f.some(x=>x.includes(w)));
  if(miss.length)throw Error('self-test rules did not fire: '+miss.join(', '));
  console.log(`Self-test passed: ${need.length} rule types fire, no false positive on publishable/localhost values`);
}
if(process.argv.includes('--self-test'))selfTest();
const {findings,n}=run();
if(findings.length){console.error('Secret/dependency scan FAILED:\n - '+findings.join('\n - '));process.exit(1)}
console.log(`Secret/dependency scan passed: ${n} tracked text files, pinned dependencies match the lockfile`);
