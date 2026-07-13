---
name: data-verification
description: 驗證 web-research 模組（或任何來源）找回的資料是否安全、內容真實、以及使用上是否有版權問題。當資料要被寫進程式、放進遊戲、放進影片、或作為決策依據前，一律先經過此技能。
---

# 資料驗證模組（Data Verification）

## 目的
三道關卡：**安全性 → 真實性 → 版權**。三關都過才標記 `verified`。

## 第一關：安全性
- 檢查來源網域是否為釣魚/仿冒站（比對官方網域、查 WHOIS 註冊時間，剛註冊的網域高度可疑）
- 下載的檔案/程式碼：先掃描再使用
  - [VirusTotal](https://www.virustotal.com)（網址與檔案信譽查詢）
  - 程式碼套件交給 `security-monitoring` 模組掃描
- 縮網址一律展開後再判斷

## 第二關：真實性
- 重要事實需 ≥2 個獨立來源交叉印證（不能是互相轉載的同一篇）
- 檢查發布日期：資訊是否過時（特別是 API 文件、價格、政策）
- 數字類資料回溯到原始出處（官方財報、官方公告、論文原文）
- 有爭議或無法印證 → 標記 `disputed`，並列出矛盾點

## 第三關：版權與授權
- **程式碼**：確認 License（MIT/Apache-2.0/BSD 可商用；GPL 系列注意衍生作品開源義務；無 License = 不可用）
- **圖片/音樂/字型**：確認授權條款（CC0、CC-BY 需標註、CC-NC 不可商用）
  - 可商用素材來源：Pixabay、Pexels、Freesound（CC0 篩選）、Google Fonts（OFL）
- **影片素材**：他人影片內容未授權不得剪輯上傳 YouTube（會吃版權申訴）；「合理使用」不可假設成立
- **遊戲上架 Steam**：所有素材需保留授權證明（截圖授權頁面＋存檔日期）

## 輸出格式
```json
{"claim": "...", "safety": "pass", "truth": "pass|disputed", "license": "MIT|CC0|...", "commercial_use": true, "evidence": ["url1", "url2"], "status": "verified"}
```

## 原則
無法驗證 = 不使用。寧可少用一筆資料，不冒法律與安全風險。
