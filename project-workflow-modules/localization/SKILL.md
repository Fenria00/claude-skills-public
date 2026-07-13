---
name: localization
description: 多語言在地化。遊戲文字翻譯（Steam 多語言商店頁與遊戲內文字）、YouTube 標題/描述/字幕多語言版本，擴大國際市場觸及。當使用者提到翻譯、多語言、在地化、國際化、英文版、日文版時使用此技能。
---

# 多語言在地化模組（Localization）

## 為什麼補這個模組
- Steam 上英文市場約佔 4 成、簡中約 3 成，只出繁中版等於放棄 8 成以上市場
- YouTube 支援多語言標題/描述/字幕，同一支影片可吃多個語言圈流量，是零成本擴大收益的槓桿

## 一、遊戲在地化
- **架構先行**（配合 architecture-planning）：文字不寫死在程式碼裡，全部抽到語言檔
  ```
  locales/
  ├── zh-TW.json
  ├── zh-CN.json
  ├── en.json
  └── ja.json
  ```
  程式內用 key 取字：`t("menu.start")`
- 標準格式可用 gettext（`.po` 檔）或簡單 JSON
- 字型注意：一套字型要涵蓋所有目標語言字元（Noto 系列全語言覆蓋、OFL 免費商用）
- Steam 商店頁：後台原生支援每個語言獨立的描述與截圖

## 二、YouTube 在地化
- 字幕：faster-whisper 產原文 SRT → AI 翻譯成目標語言 SRT → 上傳為多語字幕軌（不要燒死在畫面上，保留彈性）
- 標題與描述：YouTube Studio 支援每個語言獨立標題/描述
- 優先順序建議：繁中 → 英文 → 簡中/日文

## 三、翻譯品質控管
- AI 初翻 → 術語表（glossary）統一專有名詞 → 抽查回譯（把譯文翻回原文比對意思）
- 遊戲 UI 翻譯注意長度：英文比中文長約 30%，德文更長，UI 要預留空間
- 文化敏感內容（顏色、手勢、俚語）逐項檢查

## 建議工具
- [gettext / Babel](https://github.com/python-babel/babel)（Python 標準在地化流程）
- Claude API 批次翻譯（配合 cost-control 模組用 Batch API 半價）
- [Noto Fonts](https://fonts.google.com/noto)（全語言字型，OFL）
