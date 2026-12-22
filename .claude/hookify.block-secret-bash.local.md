---
name: block-secret-in-command
enabled: true
event: bash
action: block
pattern: sb_secret_[A-Za-z0-9_-]{8,}|sk_live_[A-Za-z0-9]{8,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|service_role.{0,4}eyJ
---

🔐 指令中含疑似私密金鑰。已阻擋執行，避免金鑰被寫入檔案或提交。
