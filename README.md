# 專案通用 Workflow 模組包

11 個可獨立拆用的功能模組，採用 Claude Skills 標準格式（每個模組一個資料夾 + SKILL.md），可用於 Claude Code、Claude.ai Skills，或直接當作 SOP 文件給任何專案。前 9 個組成一條完整的專案開發協作流程，另外 2 個是獨立的內容產生技能（不掛在流程上，隨時可單獨呼叫）。

## 模組清單

| # | 模組 | 用途 | 核心工具 |
|---|------|------|----------|
| 1 | web-research | 自動搜尋可信資料 | web_search、Playwright、官方 API |
| 2 | data-verification | 驗證安全性/真實性/版權 | VirusTotal、License 檢查 |
| 3 | cost-control | 每日 token 預算控管 | ccusage、Anthropic Console |
| 4 | architecture-planning | 先規劃後建構、ADR 決策紀錄 | Git、pytest、Mermaid |
| 5 | security-monitoring | 監控 CVE 漏洞、套件安全審查 | OSV-Scanner、Trivy、Dependabot |
| 6 | video-editing | 剪輯/合併/轉檔/字幕，含 GPU 轉錄環境設置、簡轉繁、新聞式分段、字幕時間軸復用 | FFmpeg、faster-whisper、OpenCC |
| 7 | release-publishing（補充）| Steam/YouTube 上架自動化 | steamcmd、YouTube Data API |
| 8 | localization（補充）| 多語言在地化擴大市場 | gettext、Noto Fonts |
| 9 | analytics-feedback（補充）| 數據追蹤與迭代決策 | pandas、官方 Analytics API |
| 10 | pixel-art-assets（獨立內容產生）| 產生 2D 像素風遊戲美術素材（角色/圖示/地圖磚），含調色盤控制與 Pygame 用 JSON 中繼資料 | Python、Pillow |
| 11 | ziwei-fortune（獨立內容產生）| 紫微斗數排盤與命盤解讀，輸出 JSON 或文字報告 | Python 排盤邏輯 |

## 典型協作流程

```
新專案啟動
  → architecture-planning（規劃架構與未來擴充）
  → cost-control（設定每日 token 預算）
  → web-research（找資料）→ data-verification（驗證後才使用）
  → 引入任何套件前 → security-monitoring（安全審查）
  → 製作內容（遊戲/影片）→ video-editing（後製）
  → localization（多語言版本）
  → release-publishing（檢查清單 + 自動上架）
  → analytics-feedback(數據回饋) → 回到規劃迭代
```

`pixel-art-assets`、`ziwei-fortune` 不在此流程內，屬於獨立內容產生技能，依需求隨時單獨呼叫（例如流程中「製作內容」階段若需要像素美術素材，可在 video-editing 之外另外呼叫 pixel-art-assets）。

## 使用方式

**Claude Code**：把模組資料夾放進 `~/.claude/skills/`（全域）或專案的 `.claude/skills/`（單一專案），Claude 會依 description 自動觸發。

**單獨拆用**：任一資料夾整個複製到其他專案即可，模組之間僅靠 JSON 介面溝通，無硬性依賴。

## 通用原則（所有模組共同遵守）

1. 未驗證的資料不使用（過 data-verification 才算數）
2. 未審查的套件不安裝（過 security-monitoring 才安裝）
3. 沒有授權證明的素材不上架
4. 每日 token 預算硬上限，超過即停
5. 只用官方 API 與知名大廠/官方開源工具
