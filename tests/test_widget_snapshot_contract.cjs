/**
 * Local contract check for the Capacitor widget skeleton.
 * Intentionally not added to ci.yml or tests/run_all_local.sh.
 */
const { spawnSync } = require('node:child_process');
const path = require('node:path');

const script = path.join(__dirname, '..', 'native', 'widget', 'check-widget-contract.mjs');
const result = spawnSync(process.execPath, [script], { stdio: 'inherit' });
process.exit(result.status === null ? 1 : result.status);
