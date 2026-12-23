# QA: medication edit Esc retry cancel

Baseline develop `14da2fd6f727c0d43f18afae537049c3e4371e3e`, Chromium 390/320, fake guest data.

Active medication course instructions edited in two rounds with different new notes; each round: focused Esc (no warning, form stays, nothing saved), blur+Esc shows unsaved-changes warning, Esc again keeps warning, discardDraft closes. Reopen proves change unsaved. Record/localStorage byte-identical, unchanged after same-storage reload.

Finding: Esc while instructions field focused shows no discard warning; blur+Esc required.

WebKit/cloud/real device: NOT_RUN. Overall PARTIAL.
