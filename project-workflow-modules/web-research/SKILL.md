---
name: web-research
description: 自動到網路搜尋相關且可信的資料。當使用者需要市場調查、技術文件查找、競品分析、遊戲類型研究、YouTube 主題趨勢、或任何「幫我查/找資料」的任務時使用此技能。搜尋結果一律附上來源網址與擷取日期，供 data-verification 模組後續驗證。
---

# 資料搜尋模組（Web Research）

## 目的
自動化搜尋網路資料，並以「可驗證」為前提整理結果。本模組只負責「找」，不負責「判斷真偽」——真偽與版權交給 `data-verification` 模組。

## 時效性規則（強制，違反視為失敗）
使用者要求「今天/本週/最新/最熱門」時：
1. **先確認今天日期**（用系統時間或 `user_time_v0`，不要憑記憶假設年份）
2. **搜尋關鍵字必帶時間詞**：例如 `meme 影片 本週`、`trending memes this week`，禁止用不帶時間的裸關鍵字（會撈到多年前的舊文）
3. **結果逐筆檢查發布日期**：發布日期超出使用者要求範圍（如要「今天」卻是去年的文章）→ 直接剔除，不得列入
4. **無日期的結果視為過期**，除非能從內文確認時間
5. 若過濾後結果不足，回報「符合時間範圍的結果只有 N 筆」，而不是拿舊資料充數

## 熱門程度判斷（不要只信搜尋排名）
搜尋引擎排名 ≠ 熱門度（SEO 好的舊文章常排很前面）。判斷「現在熱門」請用平台原生訊號：
- **YouTube**：發燒影片頁（`youtube.com/feed/trending`）、或比較「觀看數 ÷ 發布天數」（日均觀看）而非總觀看數
- **Google Trends**（`trends.google.com`）：查關鍵字近 7 天/24 小時的搜尋熱度曲線
- **Reddit**：subreddit 以 `top → past week` 排序（如 r/memes），upvote 數即時反映熱度
- **Know Your Meme**（knowyourmeme.com/memes/trending）：meme 專門的熱門追蹤站
- **X/Twitter 趨勢、TikTok Creative Center**：短影音熱點
- 交叉原則：至少兩個平台同時在燒的題材才算「熱門」，單一平台可能只是同溫層

## 工作流程
1. **拆解問題**：把使用者的問題拆成 2-5 個具體搜尋子題（含時間詞）。
2. **來源分級搜尋**（優先順序由高到低）：
   - 一級：官方文件、官方部落格、政府/學術網站、原始論文
   - 二級：知名媒體、大型技術社群（Stack Overflow、GitHub 官方 repo）
   - 三級：論壇、個人部落格、社群貼文（僅作線索，不作結論依據）
3. **交叉比對**：重要事實至少找 2 個獨立來源。
4. **輸出格式**：每筆資料必附 `來源URL / 發布日期 / 擷取日期 / 來源等級`。

## 建議工具（安全可靠）
- Claude 內建 `web_search` / `web_fetch`（首選）
- [Playwright](https://github.com/microsoft/playwright)（微軟官方，需要爬取動態網頁時）
- RSS：Google News RSS、官方網站 RSS（免費、穩定）
- API 類：各平台官方 API 優先（YouTube Data API、Steam Web API），避免非官方爬蟲

## 禁止事項
- 不繞過付費牆、登入牆、robots.txt
- 不使用來路不明的爬蟲套件（先用 security-monitoring 模組檢查套件安全性）
- 搜尋結果未經 data-verification 模組驗證前，標註為「未驗證」

## 交接介面（給其他模組）
輸出統一 JSON：
```json
{"topic": "...", "time_range_requested": "2026-07-15 當日", "findings": [{"claim": "...", "url": "...", "published": "...", "fetched": "...", "tier": 1, "popularity_evidence": "Reddit r/memes 本週 top 3, 45k upvotes"}], "status": "unverified"}
```
