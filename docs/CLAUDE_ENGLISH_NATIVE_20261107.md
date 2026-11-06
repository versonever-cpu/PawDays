# English-native layer (Claude, 2026-11-07)

## What it does
When the app language is **English** (`currentLocale()==='en'`), every screen is shown in natural US English, even where the app source still has Chinese copy. When the language is anything else, the layer does nothing and restores any text it changed.

- Source: `features/english-native.js` (engine, core terms, rules) and `features/english-native-strings.js` (≈1,600 long-tail messages: validation, sign-in, backup/restore, retention, custom trackers, voice studio, record summary, documents). The browser copy lives at the very end of `app.js` between
  `/* BEGIN GENERATED CLAUDE ENGLISH NATIVE … */` and `/* END GENERATED CLAUDE ENGLISH NATIVE */`.
  Edit the feature files, then run `node scripts/sync_english_native.cjs` (`--check` to verify).
- Covers: visible text, `aria-label`, `placeholder`, `title`, `alt`, `<option>` text, toasts, empty states, validation messages, `alert/confirm/prompt`, canvas text (lost-pet poster, cards) and `navigator.share` title/text.
- Never touches: what the user typed (inputs, textareas, contenteditable), stored records, pet names, language autonyms, `[data-no-translate]`.
- GPT's `LOCALES.en` / `uiCopy(zh,en)` strings stay the source of truth; the layer only fills gaps. Three `LOCALES.en` notes are overridden at run time because the app is now fully English (`locale.note`, `locale.saved`, `locale.partial`).

## Formats (en-US)
| Chinese source | English |
|---|---|
| `2026-11-05`, `2026/11/5` | Nov 5, 2026 |
| `11/12（四）` | Thu, Nov 12 |
| `20:30`, `下午3:20` | 8:30 PM, 3:20 PM |
| `NT$12345` | NT$12,345 (currency stays TWD) |
| `1 項` / `3 項` | 1 item / 3 items |
| `小橘 的文件` | 小橘’s documents |

## Terms
Home · Memories · Health · Activity · Care fund (GPT's tab names) · Gotcha day (收編日) · Pet sitter card (照護交接卡) · Vet visit prep (看診準備包) · Health check sheet (健康評估表) · Poop & pee (黃金與泉水) · Rainbow Bridge date (奔向彩虹的日子).

## Tests (fake data only)
- `tests/fixtures/claude_english_cases.py` — chained from `tests/fixtures/claude_insights_cases.py`, so it runs in CI on Chromium and WebKit (`PAWDAYS_BROWSER`). Checks: block in sync; no Chinese UI copy on the 5 tabs and 8 common sheets; en-US dates, 12-hour time, NT$ separators, plurals; stored data and typed text unchanged; confirm() and canvas in English; switching back to 繁體中文 restores everything.
- `tests/manual/english_coverage_audit.py` — manual crawler: opens every tab, control and sheet one level deep, submits empty forms and lists any leftover Chinese. Last run: 1,156 → 0 leftover strings (user data excluded).

## Not done / owner decisions
1. In English mode, a diary or health record saved with an empty note still stores the **Chinese default note** (e.g. 今天很開心, 就醫). Lists show it in English; the edit box shows the stored Chinese. Fixing it means changing the save logic (app.js, outside this lane).
2. Currency is NT$ only; no USD option.
3. Downloaded CSV headers and file names are still Chinese.
4. Static check of every Chinese string literal in app.js: 2,635 literals, about 2,200 translate as written; the rest are sentence fragments joined at run time (most of those are covered by the run-time rules). Strings built from fragments on rarely used screens may still show partly in Chinese.
5. Not verified: iPhone Safari on a real device, review by a native English speaker.
6. Existing tests that run the app in English and looked for Chinese text were updated in place to accept either language (`tests/test_backup_preferences_restore.py`).
