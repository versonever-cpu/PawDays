/**
 * Capacitor shell bridge. The Netlify site does not load this file.
 * app.js does not call it yet; publish happens only when a later change
 * explicitly asks. Missing native plugin is reported, not treated as saved.
 */
import { buildClearedSnapshot, buildSnapshot, keepOrReplace } from './snapshot-contract.mjs';

export async function publish(input) {
  const snapshot = buildSnapshot(input);
  const plugin = globalThis.Capacitor?.Plugins?.PawDaysWidget;
  if (!plugin?.writeSnapshot) {
    return { ok: false, reason: 'native-plugin-missing', snapshot };
  }
  const result = await plugin.writeSnapshot({ json: JSON.stringify(snapshot) });
  return { ok: true, result, snapshot };
}

export async function clearWidget(options) {
  const snapshot = buildClearedSnapshot(options);
  const plugin = globalThis.Capacitor?.Plugins?.PawDaysWidget;
  if (!plugin?.writeSnapshot) {
    return { ok: false, reason: 'native-plugin-missing', snapshot };
  }
  const result = await plugin.writeSnapshot({ json: JSON.stringify(snapshot) });
  return { ok: true, result, snapshot };
}

globalThis.PawDaysNative = { publish, clearWidget, buildSnapshot, buildClearedSnapshot, keepOrReplace };
