---
name: video-editing
description: 製作影片或對現有影片進行剪輯、合併、轉檔、上字幕。當使用者提到剪影片、合併片段、加字幕、轉格式、壓縮影片、抽音軌、YouTube 影片後製時使用此技能。以 FFmpeg 為核心，字幕用 Whisper 自動產生。
---

# 影片剪輯模組（Video Editing）

## 目的
用指令列工具完成剪輯、合併、字幕、轉檔，全流程可寫成 script 重複使用。

## 核心工具（皆為業界標準開源）
- [FFmpeg](https://ffmpeg.org)：剪輯/合併/轉檔/濾鏡的萬用工具
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper)：語音轉字幕（比原版 Whisper 快 4 倍、省 VRAM，12GB VRAM 可跑 large-v3）
- [Aegisub](https://github.com/arch1t3cht/Aegisub)：需要手動微調字幕時間軸時用
- [MoviePy](https://github.com/Zulko/moviepy)：需要用 Python 程式化批量處理時用

## 常用指令備忘

### 合併片段（同編碼直接串接，快且無損）
```bash
ffmpeg -f concat -safe 0 -i list.txt -c copy output.mp4
```

### 合併＋轉場（xfade；不同來源片段先統一像素格式避免變形）
```bash
ffmpeg -i a.mp4 -i b.mp4 -filter_complex \
"[0:v]format=yuv420p[v0];[1:v]format=yuv420p[v1];\
[v0][v1]xfade=transition=fade:duration=1:offset=4[v]" \
-map "[v]" -pix_fmt yuv420p output.mp4
```

### 自動產生字幕（中文）
```bash
pip install faster-whisper
python - <<'EOF'
from faster_whisper import WhisperModel
model = WhisperModel("large-v3", device="cuda", compute_type="float16")
segments, _ = model.transcribe("input.mp4", language="zh")
with open("subs.srt", "w", encoding="utf-8") as f:
    for i, s in enumerate(segments, 1):
        def ts(t): h=int(t//3600); m=int(t%3600//60); sec=t%60; return f"{h:02}:{m:02}:{sec:06.3f}".replace(".",",")
        f.write(f"{i}\n{ts(s.start)} --> {ts(s.end)}\n{s.text.strip()}\n\n")
EOF
```

### 燒錄字幕進影片（硬字幕）
```bash
ffmpeg -i input.mp4 -vf "subtitles=subs.srt:force_style='FontName=Noto Sans TC,FontSize=22'" output.mp4
```

### YouTube 建議輸出規格
```bash
ffmpeg -i input.mp4 -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 192k -pix_fmt yuv420p out.mp4
```

## 精華片段偵測（Highlight Detection）
**禁止只用音量判斷**——音量大可能只是 BGM 高潮或環境噪音，跟「吸引觀眾」關聯很弱。改用**四訊號綜合評分**，每個候選片段打 0-100 分後排序：

### 訊號 1：語意內容（權重 40%，最重要）
- 先用 faster-whisper 把整支影片轉成帶時間戳的逐字稿
- 把逐字稿交給 Claude 評分：找出「笑點、衝突、反轉、金句、情緒高點、關鍵資訊」的時間段
- 這是最接近「人類覺得好看」的判斷方式，務必作為主訊號

### 訊號 2：場景與畫面變化（權重 25%）
- [PySceneDetect](https://github.com/Breakthrough/PySceneDetect)（開源標準工具）偵測鏡頭切換密度——短時間內切換頻繁通常是剪過的重點段落或動作場面
```bash
pip install scenedetect[opencv]
scenedetect -i input.mp4 detect-adaptive list-scenes
```

### 訊號 3：聲音事件（權重 20%）
- 不看音量絕對值，改偵測**事件**：笑聲、驚呼、掌聲、語速突然加快、多人同時說話
- 簡單版：音量「相對變化率」（突然拉高比持續大聲有意義）+ 語音密度（每秒字數）
- 進階版：音訊事件分類模型如 [PANNs](https://github.com/qiuqiangkong/audioset_tagging_cnn)（AudioSet 訓練，可辨識笑聲/掌聲等 527 類聲音）

### 訊號 4：觀眾行為數據（權重 15%，有來源數據時才用）
- 自己頻道的舊影片：YouTube Studio 的「觀眾續看率」曲線峰值＝實證的吸引點
- 直播回放：聊天室訊息密度峰值時間點

### 綜合流程
```
逐字稿(Whisper) ─→ Claude 語意評分 ─┐
場景切換密度(PySceneDetect) ────────┤
聲音事件(相對變化+事件分類) ────────┼→ 加權總分 → 取 Top N 片段
觀眾數據(若有) ─────────────────────┘         → 每段前後各留 1-2 秒緩衝再剪
```
輸出候選清單給使用者確認（時間段 + 各訊號得分 + 該段逐字稿摘要），不要直接剪完才給看。

## 版權提醒（強制）
- 所有素材（畫面、BGM、音效、字型）先過 `data-verification` 模組確認可商用
- 燒字幕用的中文字型建議 Noto Sans TC（OFL 授權，免費商用）

## 硬體注意
- RTX 5070 Ti（12GB VRAM）：可用 NVENC 硬體編碼加速輸出（`-c:v h264_nvenc`），Whisper large-v3 用 float16 約佔 5GB VRAM
