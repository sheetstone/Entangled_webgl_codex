# 交付与恢复 · 2026-12-13

从 [专辑入口](../README.md) 进入。下文命令均从 studio/ENANTIODROMIA 执行。

## 日常找文件

[Release](../exports/Release/) 用相对符号链接汇总，文件只存一份。它适合本机浏览。给别人拷贝时请复制实际文件，单独携带链接会断开。修改链接中的文件会修改源文件。

| 入口 | 内容 |
|---|---|
| [01_Publish](../exports/Release/01_Publish/) | 完整视频、连续 AAC、标题、说明、章节、可选曲名字幕 |
| [02_Masters](../exports/Release/02_Masters/) | 按 01–08 顺序排列的 48 kHz 立体声 WAV |
| [03_Artwork](../exports/Release/03_Artwork/) | 四版封面、八曲总览及逐曲截图。封面未锁定 |
| [04_Studies](../exports/Release/04_Studies/) | 四组短片及坎离绘本支线 |
| [05_Research](../exports/Release/05_Research/) | 复盘、时间线、四组 stems 与成片检查记录 |

## 唯一交付清单

[plan.json](../exports/youtube01/plan.json) 的 file 指定母带。艺术项目名和曲名分别见下表。各组开头均保留原始录音长度。章节显示整秒向下取整，音频用采样点，视频用累计采样点除以 1600 后四舍五入。

| 章节 | 曲名 | 来源 | BPM 估计 | LUFS-I | dBTP | 事件条数 |
|---|---|---|---:|---:|---:|---:|
| 00:00 乾 | The Open Sky | V4 B · turning01 | 123.720 | -15.00 | -2.43 | 208 |
| 04:19 坤 | The Ground Beneath | V4 B · turning01 | 127.000 | -15.00 | -2.20 | 259 |
| 08:38 震 | The First Knock | A · full02 | 128.000 | -15.06 | -2.30 | 142 |
| 12:58 巽 | The Long Reply | A · full02 | 127.340 | -15.05 | -1.45 | 151 |
| 17:17 坎 | A Finger of Water | A · full02 | 127.007 | -14.99 | -2.23 | 300 |
| 21:36 離 | The Breath I Left | B · full02 | 131.009 | -15.00 | -1.46 | 329 |
| 25:55 艮 | One Stone Higher | B · full01 | 129.341 | -15.85 | -1.45 | 137 |
| 30:14 兌 | How Far a Stone Can Dance | B · full01 | 128.059 | -15.85 | -2.18 | 142 |

来源为各曲同名 report 和 timeline。事件条数按顶层 events 计算，内部回声与五跳不重复计数。不要用 settings.json 的试验 A 覆盖乾坤 B。后六首先查各组 selection.json，再以 candidates.json 的 ID、相对路径和 SHA-256 核对。不要按平台返回顺序推断 A/B。

## 发布与检查

[成片](../exports/youtube01/ENANTIODROMIA_1080p30.mp4) 共 5,543,179,503 字节。H.264 High、BT.709、1920×1080、30 fps、62,218 帧。画面 2073.933333 秒，AAC 2073.949333 秒，差 16 ms。连续音频实测 −15.2 LUFS-I、LRA 7.5 LU、真峰值 −1.3 dBTP。标题的 35 Min 是约数。

[QC](../exports/youtube01/QC.json) 记录完整解码及 2,074 个逐秒样本，暗帧与相邻完全一致样本均为零。它不能排除亚秒级闪烁。成片 SHA-256 为 `5fb9bab063ed9b1483c6e489dcce01b37902dc8047824bde8be609180b0484b2`。

1. 保留原始目录树备份，包括每组 originals、配方、分离声部、全部入选母带、时间线、预览、封面与 youtube01。Git 不包含这些本地大文件。单独备份 Release 不能恢复工程。
2. 恢复完整媒体后运行 `python3 youtube/library.py --verify`。它重建索引，核对成片与原始录音哈希，对提供了母带哈希的报告做附加检查。遇到缺文件或同名冲突会停下。仅有源码时可运行 `python3 -m unittest -v test_pair.py` 检查基础算法。
3. 改文案使用 [listing.txt](../youtube/listing.txt)。重新生成标题和说明时保留八个章节占位符。曲名字幕由 [titles.py](../youtube/titles.py) 单独生成，成片没有烧录文字。
4. 重渲染按 [YouTube 构建说明](../youtube/README.md)。先在独立工作副本中准备新的 youtube01 输出，不要混入旧 segments 或 Album.m4a。分段器会跳过已有片段，打包器也会复用已有音频。换源、换着色器或改帧率都需要新输出。
