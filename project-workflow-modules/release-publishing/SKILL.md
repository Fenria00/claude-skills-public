---
name: release-publishing
description: 發布與上架自動化。遊戲打包上傳 Steam、影片上傳 YouTube（含標題/描述/標籤/縮圖/排程）、版本號管理與發布檢查清單。當使用者提到上架、發布、上傳、release、打包、部署時使用此技能。
---

# 發布與上架自動化模組（Release & Publishing）

## 目的
把「做完」到「上架」之間的重複性工作自動化，並用檢查清單避免漏東西（這是最容易出包的一步）。

## 一、Steam 上架（遊戲）
- 打包：[PyInstaller](https://github.com/pyinstaller/pyinstaller)（Python 遊戲 → exe）
- 上傳：Valve 官方 **SteamPipe / steamcmd**（[官方文件](https://partner.steamgames.com/doc/sdk/uploading)），寫成 `upload.bat` 一鍵上傳
- 發布前檢查清單：
  - [ ] 版本號更新（語意化版本 v1.2.3，同步打 Git tag）
  - [ ] 全新環境測試安裝（乾淨的 Windows 沙盒/VM）
  - [ ] 商店頁素材齊全（截圖、影片、描述、系統需求）
  - [ ] 所有素材授權證明已歸檔（data-verification 模組產出）
  - [ ] 存檔相容性：舊版存檔在新版能讀

## 二、YouTube 上傳（影片）
- 官方 [YouTube Data API v3](https://developers.google.com/youtube/v3/guides/uploading_a_video)（Google 官方 Python client：`google-api-python-client`）
- 自動化項目：上傳影片、設定標題/描述/標籤/播放清單/縮圖、排程發布時間
- 注意：API 上傳的影片預設會被標為私人直到通過驗證，新專案需在 Google Cloud Console 申請配額
- 發布前檢查清單：
  - [ ] 標題含關鍵字（前 60 字元最重要）
  - [ ] 縮圖 1280x720、字大到手機看得清楚
  - [ ] 章節時間戳記寫進描述
  - [ ] BGM/素材版權已過 data-verification
  - [ ] 結尾畫面與資訊卡設定

## 三、版本與發布紀錄
- 每次發布寫 `CHANGELOG.md`（日期/版本/新增/修正/已知問題）
- GitHub Releases 存每版打包產物，可隨時回滾

## 產出
`release_checklist.md`（勾完才准上）＋ 自動化上傳 script
