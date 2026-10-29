# PawDays Photo Backup ZIP — Open-source candidate (unreleased)

A browser-side, dependency-free helper for writing and strictly reading **uncompressed ZIP archives** containing a `records.json` file and optional `photos/<id>.jpg|png|webp` files. Extracted unchanged from the PawDays private development branch for a proposed separate open-source repository.

**Status:** staged in a PRIVATE branch. This is **not published, released, adopted by users, or production-security audited**. Do not claim eligibility or adoption in any application until a separate public project really exists.

## Features / constraints

- Browser global `window.PawDaysBackup`: `zip(entries)`, `readZip(bytes)`, and `download(blob, filename)`.
- Writes UTF-8 file names in non-compressed ZIP format (STORE).
- Reader requires `records.json`; only also permits `photos/[A-Za-z0-9-]{1,128}.(jpg|png|webp)`.
- Reader checks archive framing, duplicate names, entry size, CRC-32, and traversal paths, and rejects compression/encryption.
- Reader limits include 60 MiB maximum archive and 52 MiB maximum decompressed contents. These checks do not replace a complete security audit.
- No Supabase URL, API credential, Google OAuth configuration, real customer data, or production assets are included in this extracted candidate.

## Browser example

```html
<script src="backup.js"></script>
<script>
  const records = new TextEncoder().encode(JSON.stringify({pets: []}));
  const blob = window.PawDaysBackup.zip([{name: 'records.json', data: records}]);
  window.PawDaysBackup.download(blob, 'sample-backup.zip');
</script>
```

## Testing (Node.js 20+)

```sh
node test.mjs
```

## Open-source publication checklist

1. Verify the extracted module and its tests in isolation.
2. Review authorship, dependencies, license decision and security findings.
3. Publish **only these selected standalone files** into a freshly initialized GitHub repository; never import the private PawDays Git history.
4. Make that *new* repository Public, enable appropriate security reporting, and let users open issues and submit PRs.
5. Record real community adoption and maintenance over time. Do not invent stars/downloads.
6. OpenAI's Codex for OSS program uses maintainer activity, ecosystem importance, and usage; creating this repo alone does not establish qualification.

PawDays itself remains private.
