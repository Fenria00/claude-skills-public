---
name: analytics-feedback
description: 數據分析與回饋循環。追蹤 Steam 銷售/評論/願望單與 YouTube 觀看/留存/CTR 等指標，把數據轉成下一步行動建議。當使用者提到成效、數據、分析、銷量、觀看數、評論回饋、要不要繼續做時使用此技能。
---

# 數據分析與回饋模組（Analytics & Feedback）

## 為什麼補這個模組
做遊戲和經營頻道都是「迭代生意」：沒有數據回饋的迭代等於盲猜。這個模組把散在各平台的數據集中、並轉成具體行動。

## 一、資料來源（全用官方管道）
- **Steam**：Steamworks 後台（銷量、退款率、願望單轉換率）、[Steam Web API](https://steamcommunity.com/dev)（評論抓取）
- **YouTube**：[YouTube Analytics API](https://developers.google.com/youtube/analytics)（觀看、CTR、平均觀看時長、流量來源）
- 自建：SQLite 一顆資料庫存所有歷史數據（免架伺服器、好備份）

## 二、關鍵指標與行動門檻（範例，可調）

### YouTube
| 指標 | 警戒線 | 行動 |
|---|---|---|
| 縮圖點擊率 CTR | < 3% | 換縮圖/標題重發測試 |
| 30 秒留存 | < 60% | 開頭重剪，前 10 秒放最強內容 |
| 平均觀看比例 | < 35% | 縮短影片長度或調整節奏 |

### Steam
| 指標 | 警戒線 | 行動 |
|---|---|---|
| 願望單→購買轉換 | < 10%（首週） | 檢討定價/首發折扣 |
| 好評率 | < 80% | 彙整負評關鍵字，排修補優先序 |
| 退款率 | > 10% | 檢查前 2 小時遊戲體驗（退款窗口內） |

## 三、評論情緒分析
- 用 Claude 批量摘要評論（配合 cost-control：Batch API + Haiku）
- 產出：Top 5 抱怨點、Top 5 讚賞點、各附原始評論連結
- 每週一份 `weekly_report.md`：數據變化 + 建議行動 3 條以內（太多條等於沒有優先序）

## 四、實驗紀錄
每次改動（換縮圖、改價格、改開頭）記一筆：`日期 / 改了什麼 / 假設 / 一週後結果`。避免同時改多個變因。

## 建議工具
- Python + [pandas](https://github.com/pandas-dev/pandas) + SQLite（分析與儲存）
- GitHub Actions 排程每日自動拉數據（免費額度足夠）
