---
name: web-research
description: 自動到網路搜尋相關且可信的資料。當使用者需要市場調查、技術文件查找、競品分析、遊戲類型研究、YouTube 主題趨勢、或任何「幫我查/找資料」的任務時使用此技能。搜尋結果一律附上來源網址與擷取日期，供 data-verification 模組後續驗證。
---

# 資料搜尋模組（Web Research）

## 目的
自動化搜尋網路資料，並以「可驗證」為前提整理結果。本模組只負責「找」，不負責「判斷真偽」——真偽與版權交給 `data-verification` 模組。

## 工作流程
1. **拆解問題**：把使用者的問題拆成 2-5 個具體搜尋子題。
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
{"topic": "...", "findings": [{"claim": "...", "url": "...", "published": "...", "fetched": "...", "tier": 1}], "status": "unverified"}
```
