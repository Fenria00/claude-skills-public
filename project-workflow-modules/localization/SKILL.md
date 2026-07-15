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

## 二、外語影片（英/日）→ 繁中字幕標準管線

**核心原則：辨識與翻譯分兩步做，不要讓語音模型直接輸出中文。**
Whisper 的內建 translate 模式只能翻成英文；直接指定輸出中文會混雜簡繁、選詞不準。正確做法：

```
步驟1 原文辨識        步驟2 翻譯           步驟3 簡轉繁
EN/JA 語音 → 原文SRT → Claude 翻成中文SRT → OpenCC s2twp → zh-TW SRT
(WhisperX/faster-whisper)  (帶前後文+術語表)    (含台灣用語轉換)
```

### 步驟 1：原文辨識（時間軸準、選詞準）
- 首選 [WhisperX](https://github.com/m-bain/whisperX)：在 faster-whisper 之上加了 VAD 切段與強制對齊，**大幅減少幻覺、字級時間戳更準**，特別適合做字幕
- 選詞精準度技巧：
  - 用 `initial_prompt` 餵入影片主題的專有名詞（遊戲名、人名、術語），辨識時會偏向正確拼法
  - 日文影片可測試日文特化模型 [kotoba-whisper](https://huggingface.co/kotoba-tech/kotoba-whisper-v2.0)（日本團隊以大量日語資料蒸餾，日文錯字率低於原版且更快）
  - 中英日混雜、含 BGM 的影片可測試 [Qwen3-ASR](https://github.com/QwenLM)（2026 年初發布，<cite index="8-1">在多數指標上領先其他開源與商用 ASR，低訊噪比與含背景音樂的場景表現穩定</cite>；1.7B 版你的 12GB VRAM 可跑）
  - 遇到不確定的詞，輸出逐字稿時保留原文括號註記，翻譯階段人工抽查

### 步驟 2：翻譯（不要逐句孤立翻）
- 用 Claude 翻譯，**一次餵整段上下文**（前後各 3-5 句），孤立單句翻譯是選詞不準的主因
- 建立術語表（glossary）：專有名詞、角色名、梗的固定譯法，隨 prompt 一起給
- 字幕規格約束：每行 ≤ 16 個全形字、每段 ≤ 2 行，請翻譯時直接遵守

### 步驟 3：簡體→繁體（台灣化）
- 你提到「先翻簡體再轉繁體」可行，工具用 [OpenCC](https://github.com/BYVoid/OpenCC)（開源標準，各大專案都在用）
- **務必用 `s2twp` 模式**（簡體→台灣正體**含慣用詞轉換**）：「视频→影片」「软件→軟體」「内存→記憶體」，而不是 `s2t` 只換字形
```bash
pip install opencc-python-reimplemented
python -c "from opencc import OpenCC; cc=OpenCC('s2twp'); print(cc.convert('这个视频的软件内存不足'))"
# 輸出：這個影片的軟體記憶體不足
```
- 但若步驟 2 用 Claude 翻譯，可直接要求輸出台灣繁體，OpenCC 作為保險再過一遍統一用詞

### 品質抽查
- 每支影片隨機抽 10 段：對照原文音訊聽一次，錯譯>2 段就整支重跑步驟 2
- 常見錯誤集中在：專有名詞、雙關語、口語縮讀（日文的「じゃん」、英文的「gonna」）——這些加進術語表迭代

## 三、YouTube 在地化
- 字幕：依上述管線產出多語 SRT → 上傳為多語字幕軌（不要燒死在畫面上，保留彈性）
- 標題與描述：YouTube Studio 支援每個語言獨立標題/描述
- 優先順序建議：繁中 → 英文 → 簡中/日文

## 四、翻譯品質控管
- AI 初翻 → 術語表（glossary）統一專有名詞 → 抽查回譯（把譯文翻回原文比對意思）
- 遊戲 UI 翻譯注意長度：英文比中文長約 30%，德文更長，UI 要預留空間
- 文化敏感內容（顏色、手勢、俚語）逐項檢查

## 建議工具
- [gettext / Babel](https://github.com/python-babel/babel)（Python 標準在地化流程）
- Claude API 批次翻譯（配合 cost-control 模組用 Batch API 半價）
- [Noto Fonts](https://fonts.google.com/noto)（全語言字型，OFL）
