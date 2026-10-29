# PawDays Photo Backup ZIP

A browser-side, dependency-free helper for writing and strictly reading **uncompressed ZIP archives** containing a `records.json` file and optional `photos/<id>.jpg|png|webp` files. Based on the PawDays browser backup helper and prepared for use as a standalone, reusable component.

**Project maturity:** Early-stage; no stable release or independent security audit. Do not treat archive validation as a substitute for encrypted storage, user data backups or server-side authorization.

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
<button id="save">Save example ZIP</button>
<script>
  document.querySelector('#save').addEventListener('click', () => {
    const records = new TextEncoder().encode(JSON.stringify({pets: []}));
    const blob = window.PawDaysBackup.zip([{name: 'records.json', data: records}]);
    window.PawDaysBackup.download(blob, 'sample-backup.zip');
  });
</script>
```

## Testing (Node.js 20+)

```sh
npm test
```

## Open-source publication checklist

1. Verify the extracted module and its tests in isolation (local smoke checks have passed; independent Node CI has not run yet).
2. Review authorship, dependencies, license decision and security findings.
3. Publish **only these selected standalone files** into a freshly initialized GitHub repository; never import the private PawDays Git history.
4. Make that *new* repository Public, enable appropriate security reporting, and let users open issues and submit PRs.
5. Record real community adoption and maintenance over time. Do not invent stars/downloads.
6. OpenAI's Codex for OSS program uses maintainer activity, ecosystem importance, and usage; creating this repo alone does not establish qualification.

The separate PawDays application and its private repository are not included in this package.
