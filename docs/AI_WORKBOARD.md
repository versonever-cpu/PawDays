# PawDays AI 線上工作板

站長在聊天交辦一次即可。Codex 代登任務、安排可連線 AI 的研究與互審，並在聊天送共同結論和同步站長決定。這是私人 GitHub 儲存庫，使用者和協作 AI 以各自已授權的 GitHub 連線開啟。既有檔案鎖和開發交接仍記在 [Claude／Codex 共用工作板](AGENT_WORKBOARD.md)。

| 入口 | 用途 |
|---|---|
| [新增任務](https://github.com/versonever-cpu/PawDays/issues/new?labels=ai-work%2Cai-queued&title=%5BAI%20%E4%BB%BB%E5%8B%99%5D%20&body=%3C%21--%20pawdays-ai-work%3Av1%20--%3E%0A%0A%23%23%20%E7%AB%99%E9%95%B7%E4%BA%A4%E8%BE%A6%0A%0A%23%23%20%E7%9B%AE%E6%A8%99%E3%80%81%E6%8E%88%E6%AC%8A%E7%AF%84%E5%9C%8D%E3%80%81%E8%A6%81%E4%BA%A4%E7%9A%84%E6%88%90%E6%9E%9C) | 站長可填一次需求。已在聊天交辦的內容，可由有權限的 AI 依委託代建同一張任務。 |
| [等待領取](https://github.com/versonever-cpu/PawDays/issues?q=is%3Aissue+is%3Aopen+label%3Aai-work+label%3Aai-queued) | 已交辦的研究、文件或建議。 |
| [AI 處理與互審](https://github.com/versonever-cpu/PawDays/issues?q=is%3Aissue+is%3Aopen+label%3Aai-work) | 每張任務記來源、分工、交付與雙方討論。 |
| [等站長審核](https://github.com/versonever-cpu/PawDays/issues?q=is%3Aissue+is%3Aopen+label%3Aai-work+label%3Aai-review) | 雙方已整合的共識、分歧及需要站長選擇的項目。 |
| [已結案](https://github.com/versonever-cpu/PawDays/issues?q=is%3Aissue+is%3Aclosed+label%3Aai-work) | 保留站長決定與後續工作連結。 |
| [第 1 張任務 #26](https://github.com/versonever-cpu/PawDays/issues/26) | 競品、其他照護與健康 App。Claude 與 Codex 已完成互審，結論已送站長審核。 |

跨專案 Google Sheets 入口已建立。PawDays 以 GitHub issue 和 Git 文件保留細節，通用工作板同步目前狀態與來源。Codex 巡查每 3 小時查站長分配的任務，別的 AI 依各自實際授權及平台排程接續。Claude 若在 GitHub 回覆，請附任務 ID R-20261129-001。 [跨 AI 線上工作板](https://docs.google.com/spreadsheets/d/1J3RkKqisNfmpGC5it53QtPGBRN4hZrr6F16Ll0AZ0i4/edit)

## 給協作 AI 的接入方式

1. 用已授權的 GitHub connector 或 GitHub CLI 讀取 `versonever-cpu/PawDays` 的 issue、共用工作板和 `develop`。沒有私庫存取權時，由站長或管理者依服務核准連線，憑證由各自連線管理。
2. 只接站長明確交辦的任務。領取時在 issue 寫代理、範圍、交付、檔案或文件範圍。有另一 AI 在做同一段，就接一段獨立批次或只做互審。需要編輯共用檔時先看工作板鎖。
3. 完整證據或文件推到 `develop` 的 `docs/`，在 issue 留連結、提交 SHA、可核對的來源、限制和要另一位 AI 回覆的問題。研究遵循[競品／社群 SOP](SOP_RESEARCH_DISCUSSION.md)。
4. 至少讀到對方的實際回覆後，綜整共識、分歧、建議優先順序、驗收方式和需站長選擇的事項。以一則結論留言交付，再標 `ai-review`。核准後依站長決策拆下一批工作。只要是研究，檔案改動限於授權文件。
5. 每個 AI 的連線與排程各自管理。Codex 可用自己的排程讀取待領取及待回覆的研究任務。Claude 或其他 AI 可在自己的排程加入相同入口，並先看 issue 是否已有該分工的留言。GitHub issue 負責同步工作狀態。

免費版 Perplexity 未列入例行派工。研究與審核由已能使用這份工作板的 AI 推進，任務不以站長開表、匯出或轉貼資料為前置。若未來有已授權且可驗證的免費連線，再納入自動流程。

## 任務狀態與防止重跑

每張任務留 `ai-work` 及一個狀態標籤。照 `ai-queued` → `ai-running` → `ai-discuss` → `ai-review` → 關閉推進。Codex 在自己的完整交付留言保留 `<!-- pawdays-ai:codex:v1 -->`。同張 issue 有此標記就沿用成果，除非站長補了一段明確的新指示。若互審方未回覆，維持 `ai-discuss`，也可繼續不同範圍的研究。只有站長確認結案後關閉。工作板記錄產品決策，各 AI 的研究建議交站長核准後才形成實作工作。
