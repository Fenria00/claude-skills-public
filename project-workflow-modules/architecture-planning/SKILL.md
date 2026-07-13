---
name: architecture-planning
description: 在建構任何功能之前先做架構規劃，考量未來擴充、調整、維護與除錯的方便性。當使用者要開新專案、加新功能、重構、或說「幫我規劃/設計架構」時使用。先規劃、後寫碼，不跳過此步驟。
---

# 功能架構規劃模組（Architecture Planning）

## 目的
寫任何程式碼之前，先產出一份「可擴充、好維護、好除錯」的設計文件。

## 工作流程
1. **需求釐清**：現在要什麼？三個月後可能加什麼？（例：遊戲現在單機，未來要不要排行榜/成就/DLC？頻道現在中文，未來要不要多語言？）
2. **模組切分**：每個功能一個模組，模組之間用清楚的介面（函式簽名 / JSON 格式）溝通，禁止互相直接改對方內部
3. **產出 ADR（架構決策紀錄）**：每個重要決策寫一份短文件存進 `docs/adr/`：
   ```
   # ADR-001: 選用 Pygame 而非 Godot
   日期 / 背景 / 決策 / 理由 / 代價 / 未來若要換的遷移路徑
   ```
4. **除錯友善設計**（強制）：
   - 統一 logging（Python 用內建 `logging`，分 DEBUG/INFO/ERROR 等級，輸出到檔案）
   - 設定與程式碼分離（config 檔，不寫死在程式裡）
   - 每個模組附最小可執行測試（`pytest`）
5. **版本控制**：Git + GitHub，功能分支開發，main 保持可運行

## 設計原則
- **先簡單後複雜**：先做能跑的最小版本（MVP），再迭代
- **依賴越少越好**：每加一個第三方套件都是未來的維護與資安負擔（引入前過 security-monitoring 模組）
- **可替換性**：外部服務（AI API、YouTube API、Steam SDK）包一層自己的介面，未來換供應商只改一個檔案

## 建議工具（安全可靠）
- Git / [GitHub](https://github.com)（版本控制）
- [pytest](https://github.com/pytest-dev/pytest)（測試）
- [Mermaid](https://github.com/mermaid-js/mermaid)（架構圖，Markdown 內直接畫）
- ADR 範本：[adr.github.io](https://adr.github.io/)

## 產出物
`docs/architecture.md`（模組圖＋介面定義）＋ `docs/adr/`（決策紀錄）＋ `docs/roadmap.md`（未來功能清單與優先序）
