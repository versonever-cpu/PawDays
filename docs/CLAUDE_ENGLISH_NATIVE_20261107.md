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

## Update 11/07 evening (owner request: one-word moods, unlocked currency, US$ label)
- **Mood notes are one word.** happy → *Happy*, calm → *Calm*, playful → *Playful*, tired → *Tired*, other → *Everyday*, photo only → *📷 Memory*.
  Notes saved earlier with the “… Moment” wording still read back: in English they show as the new word (screen and edit box), in 繁體中文 as the Chinese default.
- **Currency is no longer locked.** *Savings goal* always offers NT$ / US$. When the fund already has records, picking the other currency shows a notice,
  and saving asks to confirm: nothing is converted at an exchange rate — every logged amount and the goal keep their numbers under the new currency.
  Cancel leaves everything as it was. (There is no exchange-rate source; converting would need one.)
- **US$ everywhere.** US-dollar amounts read `US$12.50` in both languages (no bare `$`), so they can’t be confused with NT$.

## Update 11/07 (owner request: Happiness Moment, all-English UI, US dollars)
- **Default notes.** When a note is left empty, the app fills one in. In English mode it is now saved in English:
  happy → *Happiness Moment*, calm → *Calm Moment*, playful → *Playful Moment*, tired → *Sleepy Moment*, other → *Everyday Moment*,
  photo only → *📷 Photo Memory*; health kinds → *Vet visit / Weight / Vaccine / Test / Other / Health record*; fund → *Expense / Deposit*;
  routine-care completions → `Routine care | …`; group shared expenses → `Group “…” shared expense …`.
  An older Chinese default opens in English in the edit box (and the English default reads in Chinese in 繁體中文 mode). Notes the owner typed are never changed.
  Table: `DEFAULT_NOTES` in app.js (`defaultNote()`, `noteForLocale()`).
- **US dollars.** Each pet’s fund has one currency: NT$ (default for every existing pet) or US$. Stored as `pets.profile_details.currency`
  — no new column, no SQL. Set it in *Savings goal* (no longer locked — see the evening update above).
  US$ amounts accept cents (`amount_minor` is still the smallest unit). Display: `US$12.50` in both languages (evening update). Never converted.
  Record review and the monthly budget follow the pet’s currency. A pet group whose members use different currencies can’t split a shared expense.
  Cloud accounts need the existing `profile_details` column (already used by emergency info); shared (family) pets can’t change it.
- **Coverage.** The run-time layer now also handles lines that mix English and Chinese pieces (observation summaries, vet summary, medication date ranges,
  “X logged.” toasts). The audit (`tests/manual/english_coverage_audit.py`) now also fills and submits every form and includes a US$ pet: 461 controls, 0 Chinese strings left.

## Not done / owner decisions
1. ~~Chinese default notes in English mode~~ — done 11/07 (see above).
2. ~~NT$ only~~ — US$ added 11/07 (per pet, no conversion, no exchange rates).
3. CSV column headers are English field names and file names follow the language; category names saved in records (e.g. 醫療) stay as stored in the file but show in English on screen.
4. Static check of every Chinese string literal in app.js: 2,635 literals, about 2,200 translate as written; the rest are sentence fragments joined at run time (most of those are covered by the run-time rules). Strings built from fragments on rarely used screens may still show partly in Chinese.
5. Not verified: iPhone Safari on a real device, review by a native English speaker.
6. Existing tests that run the app in English and looked for Chinese text were updated in place to accept either language (`tests/test_backup_preferences_restore.py`).
