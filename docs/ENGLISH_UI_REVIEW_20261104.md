# English UI development and review — 2026-11-04

Status: In progress. Full English coverage and native-speaker acceptance have NOT been completed.

## Implemented in this checkpoint
The medication history and dose editor now use English labels, status text, actual/recorded time descriptions, cloud availability copy, validation errors and save feedback when English is selected. User-entered medication names and notes, stored enum values, IDs, timestamps and transaction guards retain their original values.

`node tests/test_english_dose_copy.cjs` passes isolated guest/cloud HTML-generation checks, untranslated-copy detection for the editor, preserved/escaped Chinese input, stable form status values and Traditional Chinese fallback. Syntax, generated tracker consistency and secret/dependency checks pass. These checks do not replace browser layout testing or human review. The previous full CI result applies to the prior CSV checkpoint, not this change.

## Remaining development
Complete all other screens, placeholders, accessibility labels, validation messages, notifications, share/calendar/report copy and empty states. Audit phone widths, 200% text size and keyboard behavior after translation. Preserve canonical category values and all existing records. Avoid automatic translation of arbitrary DOM text or user content.

## Native-speaker acceptance (required, pending)
A real native English speaker must review the implemented build and complete these tasks without translation assistance: create a pet; record observations and weight; edit a dose and distinguish scheduled/given/recorded times; enter a diary and photo; record an activity and expense; review/export records; prepare and restore a synthetic ZIP. Record reviewer identity or agreed pseudonym, native language, English variety, build SHA, date, task outcome, confusing wording and approved replacement. Repeat failed tasks after fixes. Use synthetic data only.

Automated checks and model-written English are not evidence of native-speaker participation. Do not label this requirement passed until a real reviewer has supplied the evidence.
