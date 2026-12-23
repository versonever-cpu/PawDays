# QA: water delete-confirm cancel (Esc / backdrop)

Item 50. Distinct from PR #109 (取消 button path): this item uses Esc
and backdrop click on the water withdraw confirmation
(`form[data-form=observationDelete]`, 260 mL, status=more).

- Esc: closes confirmation, record kept, storage byte-identical, reload OK.
- FINDING: backdrop click does NOT dismiss (baseline `backdrop` action
  is a no-op); confirmation stays, record kept, Esc then closes.

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium
390/320, fake guest data only, no product code changed.
WebKit / cloud / real device: NOT_RUN.
