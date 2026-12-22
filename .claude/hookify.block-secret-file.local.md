---
name: block-secret-in-file
enabled: true
event: file
action: block
conditions:
  - field: content
    operator: regex_match
    pattern: sb_secret_[A-Za-z0-9_-]{8,}|sk_live_[A-Za-z0-9]{8,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|service_role.{0,4}eyJ
---

🔐 偵測到疑似私密金鑰（sb_secret_、service_role、sk_live_、ghp_、AKIA、私鑰）。已阻擋寫入檔案，避免被提交。請改用環境變數或雲端環境的 network secret。
