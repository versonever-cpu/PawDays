/**
 * Copy the existing public web shell into the Capacitor www folder.
 * The copy is local to the shell. It does not change Netlify's ten-asset list,
 * index.html in the repo root, or sw.js.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const repoRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const widgetDir = path.join(repoRoot, 'native/widget');
const files = [
  'index.html',
  'app.js',
  'backup.js',
  'sw.js',
  'style.css',
  'config.js',
  'manifest.webmanifest'
];
const icons = ['icon-192.png', 'icon-512.png', 'apple-touch-icon.png'];
const bridgeFiles = ['pawdays-widget-bridge.js', 'snapshot-contract.mjs'];

function destFromArgs(argv) {
  const flag = argv.indexOf('--dest');
  if (flag === -1) return path.join(repoRoot, 'native/capacitor/www');
  const value = argv[flag + 1];
  if (!value) throw new Error('sync-web 缺少 --dest 路徑');
  return path.resolve(value);
}

function assertNoSecret(text, label) {
  // Match a real secret assignment, not a denylist that only names the prefix.
  if (/sb_secret_[A-Za-z0-9]|service_role\s*[:=]|BEGIN PRIVATE KEY/.test(text)) {
    throw new Error(`${label} 含特權密鑰，已停止複製`);
  }
}

function copyFile(from, to) {
  const text = fs.readFileSync(from);
  if (!from.endsWith('.png')) assertNoSecret(text.toString('utf8'), path.basename(from));
  fs.mkdirSync(path.dirname(to), { recursive: true });
  fs.writeFileSync(to, text);
}

const dest = destFromArgs(process.argv.slice(2));
fs.mkdirSync(dest, { recursive: true });

for (const fileName of files) copyFile(path.join(repoRoot, fileName), path.join(dest, fileName));
for (const icon of icons) copyFile(path.join(repoRoot, 'icons', icon), path.join(dest, 'icons', icon));
for (const fileName of bridgeFiles) copyFile(path.join(widgetDir, fileName), path.join(dest, fileName));

const indexPath = path.join(dest, 'index.html');
let html = fs.readFileSync(indexPath, 'utf8');
const snippet = '  <!-- PawDays Capacitor shell: widget bridge. Not part of the Netlify ten-asset site. -->\n  <script type="module" src="pawdays-widget-bridge.js"></script>\n';
if (!html.includes('pawdays-widget-bridge.js')) {
  if (!html.includes('</body>')) throw new Error('首頁複本找不到 </body>');
  html = html.replace('</body>', `${snippet}</body>`);
  fs.writeFileSync(indexPath, html);
}

console.log(`已把網頁殼複製到 ${dest}`);
console.log('這只是本機殼的複本。網站首頁、sw.js 與 Netlify 清單都沒有改。');
