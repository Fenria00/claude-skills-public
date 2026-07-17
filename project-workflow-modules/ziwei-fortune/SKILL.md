---
name: ziwei-fortune
description: 紫微斗數排盤與算命解讀。輸入國曆生日、出生時間(時鐘時間)、性別即可排盤,產出整體命數解說、十二宮論述、十年大限、指定流年運勢、命盤注意事項,輸出 JSON(供網頁/APP)或文字報告。只要使用者提到紫微斗數、排盤、算命、命盤、大限、流年、看命宮、生辰八字論命,或提供生日想了解命運/性格/運勢,就使用本 skill。也適用於為算命網站/APP 產生後端資料。
---

# 紫微斗數算命 Skill

## 架構原則(重要)

**確定性引擎 + 結構化知識庫 + 組合式解讀。** 排盤與論斷取材一律來自程式與 JSON 知識庫,Claude 只做文字潤飾與口語化,**不得自行發明星曜位置、四化或論斷**。相同命盤必須產出一致的基礎論述(多用戶一致性保證)。

## 準確度依據

- 排盤引擎經 **7,700+ 組**隨機與邊界日期(1940–2025)與 iztro 開源引擎(多個線上免費排盤網站後端)交叉驗證,**100% 通過**
- 雜曜 27 星(鸞喜姚刑哭虛孤寡咸池華蓋等)1,000 盤驗證 100%;另與獨立中州派引擎 fortel-ziweidoushu 比對 562 盤,排除文獻明載派別差異(換年法、戊庚壬四化)後結構 100% 一致
- 廟旺利陷 12,000 筆、命主身主/大限四化/流年四化/小限各 600 組命盤驗證,**100% 通過**
- 派別:三合派通行(四化通行表、立春換年、閏月月中分割法)。詳見 VALIDATION.md

## 使用流程

### 1. 收集輸入
必要:國曆生日(YYYY-M-D)、出生時間(HH:MM,不知分鐘可只問時段)、性別。
- 23:00 後出生會自動以隔日子時排盤(已內建,無需詢問早晚子時)
- 只知農曆生日時,先用 lunar-python 轉國曆再輸入
- 使用者不知確切時辰時,告知時辰影響命宮位置,建議先確認;若堅持,可用正午 12:00 排並註明僅供參考

### 2. 執行排盤+解讀
```bash
cd scripts
# 文字報告(對話中直接呈現用)
python fortune.py --date 1995-8-16 --time 14:30 --gender 女 --year 2026

# JSON(網頁/APP 後端用)
python fortune.py --date 1995-8-16 --time 14:30 --gender 女 --year 2026 --format json
```

### 3. 呈現結果
文字模式輸出已含:基本盤、命宮總論、格局、十二年大限、流年、注意事項、免責聲明。
Claude 潤飾時:
- 可將條列文字改寫為流暢段落、依使用者提問聚焦特定宮位
- 保留所有「注意事項」與結尾免責聲明,不可刪除
- 健康(疾厄)、財務(財帛)相關論述保持保守措辭,不得給出醫療/投資指示
- 不預測具體事件與時點死期,論「傾向與課題」不論「必然」

## JSON 輸出結構(前端契約)

```
{
  "input":   { solar_date, time, gender, note_zi_hour },
  "chart":   { lunar, year_ganzhi, five_element_ju, ming_branch, shen_branch,
               ming_zhu, shen_zhu, palaces: [12宮 x {branch, stem, name, is_ming,
               is_shen, major_stars[{name,brightness,hua}], minor_stars[...],
               decadal{start,end}}] },
  "overall": { ming_reading, shen_note, ju_note, patterns[], all_palaces[12] },
  "decades": [12 x { ages, palace_branch, gong_gan, base_palace, summary, sihua_themes[] }],
  "yearly":  { year, ganzhi, nominal_age, liunian_ming, liunian_sihua,
               xiaoxian, current_decade, reading, note },
  "advice":  [{ reason, advice }],
  "disclaimer", "meta"
}
```
網頁/APP 直接以此 JSON 渲染命盤十二宮格與各區塊即可;`scripts/fortune.py` 的 `run()` 函式可直接被 Flask/FastAPI 包成 endpoint。

## 檔案

- `scripts/ziwei_engine.py` — 排盤引擎(命身宮/宮干/五行局/28星+27雜曜/四化/大限/小限/流年/三方四正/時鐘轉時辰)
- `scripts/brightness.json` — 廟旺利陷表(24星 x 12支)
- `scripts/fortune.py` — 排盤+解讀主程式(CLI 與 `run()` API)
- `scripts/validate.py` — 與 iztro 交叉驗證框架(`python validate.py 1000`;需 `pip install py-iztro`)
- `scripts/coverage_check.py` — 知識庫覆蓋率檢查(新增內容後必跑)
- `knowledge/stars.json` — 十四主星本質/亮度修飾/24種雙星組合
- `knowledge/interpret_kb.json` — 十二宮領域/四化論述/吉煞星/注意事項規則/八大格局/免責聲明

## 擴充規範

新增解讀內容一律改 JSON 知識庫,不改程式邏輯;改完必跑 `coverage_check.py`。新增安星規則(如雜曜)必須同步在 `validate.py` 加入與 iztro 的比對項,通過後才可上線。派別選擇(四化表/閏月/換年)已固定,不可混用其他派別的單條規則。

## 常見查詢對應

| 使用者問法 | 做法 |
|---|---|
| 「幫我算命/看命盤」 | 完整報告(不帶 --year) |
| 「我今年/明年運勢」 | 帶 --year,聚焦 yearly 區塊 |
| 「我 40 歲之後如何」 | 從 decades 找對應大限論述 |
| 「我適合什麼工作」 | 聚焦官祿宮 + 命宮星性 keywords |
| 「感情婚姻如何」 | 聚焦夫妻宮論述 + 相關 advice |
| 「要注意什麼」 | advice 區塊為主 |
