---
name: cost-control
description: 以「每日 token 用量上限」為基準控管每個專案的 AI 成本。在任何長任務開始前估算 token 成本、任務中追蹤用量、接近上限時降級或暫停。當使用者提到預算、token、成本、用量、或啟動大型任務時使用。
---

# 成本管控模組（Cost Control）

## 目的
每個專案設定每日 token 預算，超過即暫停或降級，避免失控燒錢。

## 設定檔（每個專案根目錄放 `budget.json`）
```json
{
  "project": "steam-game-01",
  "daily_token_limit": 500000,
  "warn_at_percent": 70,
  "hard_stop_at_percent": 95,
  "downgrade_strategy": "switch_to_haiku"
}
```

## 工作流程
1. **任務前估算**：大任務先粗估 token（輸入檔案大小 × 1.3 + 預期輸出），若單一任務就會超過當日剩餘額度 → 先問使用者
2. **任務中追蹤**：每完成一個階段記錄用量到 `usage_log.json`
3. **分級反應**：
   - 70%：提出警告，建議把剩餘工作排到明天
   - 95%：硬停止，只完成收尾與存檔
4. **降級策略**：非關鍵任務（草稿、摘要、批量處理）改用便宜模型（如 Haiku）；關鍵任務（架構決策、除錯）保留高階模型

## 建議工具（安全可靠）
- [ccusage](https://github.com/ryoppippi/ccusage)（開源，分析 Claude Code 本地用量紀錄，npm 安裝）
- Anthropic Console 官方用量儀表板（API 用量最準確來源）
- API 回應中的 `usage` 欄位（`input_tokens` / `output_tokens`）自行累計

## 省錢技巧
- 長文件先摘要再處理，不要整份重複貼
- 重複性任務寫成 script 跑，不要每次都讓 AI 重新推理
- 善用 prompt caching（重複的長 system prompt / 文件）
- 批量任務用 Batch API（半價）

## 輸出
每日結束產出一行摘要：`[專案名] 今日用量 X tokens（上限 Y，佔 Z%），主要花費在：...`

<!-- mobile app test commit: 2026-07-13 -->
