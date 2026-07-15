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
- [OpenCC](https://github.com/BYVoid/OpenCC)：簡轉繁（`pip install opencc`）。faster-whisper 的 `language="zh"` 常會輸出簡體字，即使音訊是繁體腔調發音，**產字幕後一定要跑 `opencc.OpenCC('s2t').convert()`** 才能確保是繁體
- [Aegisub](https://github.com/arch1t3cht/Aegisub)：需要手動微調字幕時間軸時用
- [MoviePy](https://github.com/Zulko/moviepy)：需要用 Python 程式化批量處理時用

## Windows + faster-whisper GPU 加速：環境設置（一次性，裝好後不用重裝）
這台機器（RTX 5070 Ti）**沒有安裝完整 CUDA Toolkit**，只有顯示卡驅動。faster-whisper 底層 ctranslate2 需要 `cublas64_12.dll`、`cudnn64_9.dll` 才能用 GPU，缺這兩個 DLL 會直接報錯退回 CPU（CPU 跑 large-v3 或 medium 會慢非常多，30 分鐘音訊可能要 15~25 分鐘）。

**修復方式（免裝整包 CUDA Toolkit）：**
```bash
pip install nvidia-cublas-cu12 nvidia-cudnn-cu12
```
這兩個 wheel 加起來約 1.2GB，下載會花點時間（實測約 20 分鐘，視網速）。**裝過一次之後會留在 Python site-packages 裡，之後不用再裝**，除非換了 Python 環境或虛擬環境。

裝好後，DLL 路徑不在系統 PATH 裡，**每次執行轉錄前都要手動加進去**（這段不能省略）：
```python
import os, sys
site_pkgs = os.path.join(os.path.dirname(sys.executable), "Lib", "site-packages")
cublas_bin = os.path.join(site_pkgs, "nvidia", "cublas", "bin")
cudnn_bin = os.path.join(site_pkgs, "nvidia", "cudnn", "bin")
os.add_dll_directory(cublas_bin)
os.add_dll_directory(cudnn_bin)
os.environ["PATH"] = cublas_bin + os.pathsep + cudnn_bin + os.pathsep + os.environ["PATH"]
```

**另一個 Windows 專屬地雷**：如果腳本裡有 `print()` 進度訊息且內容含中文字，Windows 主控台預設編碼是 cp950，遇到某些繁體字（例如「鏡」）會直接 `UnicodeEncodeError` 讓腳本中途崩潰。務必在腳本最前面加：
```python
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
```

## yt-dlp 下載注意事項
- `yt-dlp -o "source.mp4" URL` 如果資料夾內已經有同名 `source.mp4`（哪怕是完全不相關的舊測試殘留檔），yt-dlp 會誤判為「已下載」直接跳過。**换新片源前務必先確認舊檔案的時長/大小合理，不合理就 `rm -f` 再重下**，不要相信「has already been downloaded」訊息。
- yt-dlp、ffmpeg 只要系統裝過一次就不用重裝，可用 `yt-dlp --version` / `ffmpeg -version` 快速確認。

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

### 自動產生字幕（中文，含 GPU DLL 設置與簡轉繁，完整可跑版本）
```bash
pip install faster-whisper opencc
python - <<'EOF'
import os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # 避免中文 print 在 Windows cp950 主控台崩潰
site_pkgs = os.path.join(os.path.dirname(sys.executable), "Lib", "site-packages")
cublas_bin = os.path.join(site_pkgs, "nvidia", "cublas", "bin")
cudnn_bin = os.path.join(site_pkgs, "nvidia", "cudnn", "bin")
os.add_dll_directory(cublas_bin)
os.add_dll_directory(cudnn_bin)
os.environ["PATH"] = cublas_bin + os.pathsep + cudnn_bin + os.pathsep + os.environ["PATH"]

from faster_whisper import WhisperModel
import opencc
converter = opencc.OpenCC('s2t')
model = WhisperModel("large-v3", device="cuda", compute_type="float16")
segments, _ = model.transcribe("input.mp4", language="zh", vad_filter=True)
with open("subs.srt", "w", encoding="utf-8") as f:
    for i, s in enumerate(segments, 1):
        def ts(t): h=int(t//3600); m=int(t%3600//60); sec=t%60; return f"{h:02}:{m:02}:{sec:06.3f}".replace(".",",")
        text = converter.convert(s.text.strip())
        f.write(f"{i}\n{ts(s.start)} --> {ts(s.end)}\n{text}\n\n")
EOF
```
**已知限制**：large-v3 對中文的時間戳對齊準確度很高，但偶爾會出現同音異形字誤植（例如「才」被辨識成「饞」），屬於語言模型辨識誤差而非時間軸問題。字幕燒錄前若要求高精確度，建議人工快速掃過 SRT 抓明顯錯字，而非照單全收。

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

## 整點新聞類素材的分段法（比四訊號評分更適合這類固定格式內容）
「整點新聞」這種節目是由多則獨立新聞條目串接而成，**每則都有固定的頭尾結構**，不需要用音量/場景/聲音事件評分，直接抓結構性標記最準：
- **起點**：主播口播帶到這則新聞的前 1~2 秒（畫面切到主播、開始講這則新聞的標題句）
- **終點**：記者署名句，通常是「OO新聞／頻道名 + 記者姓名 + 地名 + 報導」這種固定句型（例如「TVBS新聞高雄報導」「陳其君 廖凌萱 台中報導」）

**做法**：
1. 用 faster-whisper 轉出全片帶時間戳逐字稿（見上方指令）
2. 用 Grep／字串搜尋逐字稿裡的「報導」「綜合報導」等關鍵字，每個命中點的時間戳就是一則新聞的終點
3. 下一個「終點」到下一個新聞開頭之間，即為下一則新聞的起點（同一則新聞若中途換記者/地點會有中間標記，但只要是同一主題延續，仍算同一段，不要在中間切開）
4. 起點前抓 0.3~0.5 秒緩衝、終點後抓 0.3~0.5 秒緩衝，避免切到字首字尾
5. 選片時可搭配主題多樣性（國內／國際／生活消費等分類），不要選 3 段都同類型新聞

## 批量剪 N 段＋依序命名（clip01～clipNN）
使用者指定「剪 N 段」時（N 可以是 3、4 或任意數字），輸出檔名一律用**兩位數零填充依序命名**：`clip01.mp4`、`clip02.mp4`…（或使用者指定的前綴，如 `01.mp4`～`04.mp4`）。編號順序 = 片段在原影片中的時間先後順序。

```bash
# segments 格式：起點秒數 長度秒數（每行一段，依時間順序排列）
i=1
while read -r start dur; do
  ffmpeg -y -ss "$start" -i source.mp4 -t "$dur" \
    -c:v libx264 -preset medium -crf 18 -c:a aac -b:a 192k -pix_fmt yuv420p \
    "$(printf 'clip%02d.mp4' $i)"
  i=$((i+1))
done << 'EOF'
309.5 237.5
546.0 255.0
923.0 118.0
EOF
```
對應的字幕檔與成品檔也跟著同一編號：`clip01.srt` → `clip01_f.mp4`，方便對照。

## 效能優化：全片只轉錄一次，字幕用時間軸平移復用（強烈建議的預設流程）
**不要對剪出來的每個片段再各跑一次 Whisper**。正確流程是：

```
1. 全片（或使用者指定的範圍，如前30分鐘）跑一次 faster-whisper → 主逐字稿 master.srt（帶絕對時間戳）
2. 從主逐字稿判斷分段點（新聞用「報導」署名法、其他內容用四訊號評分）
3. ffmpeg 剪出各片段（此時就已經知道每段的起點 offset）
4. 各片段的 SRT 直接從主逐字稿切出對應時間範圍，時間戳減去該段起點 → clipNN.srt
5. 只對這 N 個片段燒字幕（不重新轉錄）
```

步驟 4 的時間軸平移（純文字處理，毫秒級完成，省掉整輪 GPU 轉錄）：
```python
import re

def slice_srt(master_path, out_path, clip_start, clip_dur):
    """從主 SRT 切出 [clip_start, clip_start+clip_dur) 範圍，時間戳重定基準為片段起點"""
    def parse(ts): h,m,s = ts.replace(",",".").split(":"); return int(h)*3600+int(m)*60+float(s)
    def fmt(t):
        t = max(t, 0)
        h=int(t//3600); m=int(t%3600//60); s=t%60
        return f"{h:02}:{m:02}:{s:06.3f}".replace(".",",")
    clip_end = clip_start + clip_dur
    blocks = open(master_path, encoding="utf-8").read().strip().split("\n\n")
    out, idx = [], 1
    for b in blocks:
        lines = b.split("\n")
        if len(lines) < 3: continue
        m = re.match(r"(\S+) --> (\S+)", lines[1])
        st, en = parse(m.group(1)), parse(m.group(2))
        if en <= clip_start or st >= clip_end: continue   # 完全在範圍外
        # 邊界句：裁切到片段範圍內（若只剩極短殘句 <0.3s 可直接捨棄）
        st2, en2 = max(st, clip_start) - clip_start, min(en, clip_end) - clip_start
        if en2 - st2 < 0.3: continue
        out.append(f"{idx}\n{fmt(st2)} --> {fmt(en2)}\n" + "\n".join(lines[2:]))
        idx += 1
    open(out_path, "w", encoding="utf-8").write("\n\n".join(out) + "\n")

# 範例：與上面批量剪片相同的 segments
for i, (start, dur) in enumerate([(309.5, 237.5), (546.0, 255.0), (923.0, 118.0)], 1):
    slice_srt("master.srt", f"clip{i:02d}.srt", start, dur)
```

**效益**：Whisper 轉錄是整條流程中最貴的 GPU 運算；此法讓轉錄次數固定為 1 次，與片段數無關。剪 4 段就省 4 次轉錄、剪 10 段省 10 次。
**前提**：剪片時 `-ss` 放在 `-i` 前面＋重編碼（如 `-crf 18`），切點才會精確，主逐字稿的時間戳平移後才對得上。若用 `-c copy` 剪片，切點會對齊到最近的關鍵幀，實際起點可能偏移 0~2 秒，字幕會跟著錯位——**用此法時禁止 `-c copy` 剪片**。
**邊界句處理**：切點落在某句字幕中間時，上面的程式會把該句裁切到範圍內；殘句短於 0.3 秒直接捨棄，避免閃字。

## 版權提醒（強制）
- 所有素材（畫面、BGM、音效、字型）先過 `data-verification` 模組確認可商用
- 燒字幕用的中文字型建議 Noto Sans TC（OFL 授權，免費商用）

## 硬體注意
- RTX 5070 Ti（12GB VRAM）：可用 NVENC 硬體編碼加速輸出（`-c:v h264_nvenc`），Whisper large-v3 用 float16 約佔 5GB VRAM
- **目前預設流程（剪片 `-c:v libx264 -crf 18` 與燒字幕）都是走 CPU 軟體編碼**，沒有用到 NVENC。這樣畫質/檔案大小控制較精準，但速度較慢；如果趕時間、片段量大，可把 `-c:v libx264 -preset medium -crf 18` 換成 `-c:v h264_nvenc -preset p5 -cq 18` 用 GPU 加速編碼，畫質略遜於 libx264 但快很多
- faster-whisper 轉錄本身一定要用 GPU（`device="cuda"`），CPU 版（`device="cpu", compute_type="int8"`）即使用較小的 medium 模型，30 分鐘音訊也可能要 15~25 分鐘，GPU 版 large-v3 同樣長度通常幾分鐘內完成

## 每次剪片「需要 vs 不需要」重新執行的項目
**只要裝過一次、之後都不用重做**（除非重灌系統或換 Python 環境）：
- yt-dlp、ffmpeg 安裝
- `pip install faster-whisper opencc nvidia-cublas-cu12 nvidia-cudnn-cu12`
- faster-whisper 模型權重下載（large-v3 約 3GB，快取在 `~/.cache/huggingface/hub`，第一次用某個模型才會下載）
- Noto Sans TC 字型安裝（Windows 內建 Noto 系列字型的話不用另外裝）

**每次處理新片源都要重做**：
- 下載新影片（yt-dlp；注意上面提到的舊檔快取誤判問題）
- 該片源的 faster-whisper 轉錄（**全片只轉一次**，找分段點與產字幕共用同一份主逐字稿，見「效能優化」節）
- 分段點判斷（Grep「報導」關鍵字 + 語意確認）
- ffmpeg 剪片（批量依序命名 clip01～clipNN）
- 各片段 SRT 由主逐字稿時間軸平移切出（不重新轉錄）
- ffmpeg 燒字幕
