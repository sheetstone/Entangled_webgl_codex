# EMERGENCE · The Mathematics of Being

**Music for the Body. Art for the Mind.** 八曲连续训练专辑。2026-12-14 选定 Full 05 音频与 Prism 初版，已准备本地发布包。尚未核实 YouTube 上线状态。

## 交付

- [01 发布](exports/Release/01_Publish/) · [初版成片](exports/prism-film/EMERGENCE-1080p30.mp4) · [发布包](exports/EMERGENCE-YouTube-Kit.zip) · [上传清单](exports/youtube-prism/Upload.md)
- [02 母带与试听](exports/Release/02_Masters/) · [03 乐谱与分轨](exports/Release/03_Scores/) · [04 技术检查](exports/Release/04_QA/)
- [研究复盘](docs/RESEARCH.md) · [Notion 研究档案](https://app.notion.com/p/436ed2d6eb1281818608f585dbc1015b) · [最初交接](EMERGENCE_CODEX_AV_HANDOVER.md)

成片 33:39，1920 × 1080，30 fps，60,561 帧。H.264 视频、48 kHz AAC 立体声。发布包不含视频。章节按成片交叠中点取最近整秒。

## 制作路径

| 用途 | 工程与记录 |
| --- | --- |
| 原始录音 | originals/ 本地保留，使用 [来源清单](config/sources.json) 和 `python3 -B inventory.py` 校验 |
| 音频原型 | [早期交接与运行入口](PROJECT.md) · [实验代码](lab/) · [本地试听实验](exports/Studies/01_Audio/) |
| 编曲与连续母带 | [production](production/) · [八曲参数与复现顺序](experiments/FULL05.md) · [实测](experiments/FULL05_QA.json) |
| 定稿画面 | [原生 WebGL2 研究](visual/prism/README.md) · [Prism Film 渲染与校验](visual/prism/film/README.md) |
| 视觉备选 | [Veil](visual/prism/veil/README.md) · [Opal](visual/prism/opal/README.md) · [本地对照](exports/Studies/02_Visual/) |
| 发布物 | [排版与打包脚本](youtube/package.mjs) · [英文](youtube/listing.txt) · [中文](youtube/zh.txt) |

## 本地恢复

原始音频、导出和缓存不进 Git。另行备份 originals/ 和 exports/ 的实际文件。Release 和 Studies 是相对链接目录，不能单独当备份。从专辑目录执行 `python3 -B youtube/organize.py` 可重建已有文件的入口，缺项会列出。保留 full05 与 prism-film 原路径，渲染分段用于断点续作。

在独立工作副本中备好原片、Playwright、Chrome 和 FFmpeg 后，运行 `node youtube/package.mjs` 生成文案、缩略图和字幕，再运行 `(cd exports/youtube-prism && zip -q ../EMERGENCE-YouTube-Kit.zip *.txt *.jpg *.md *.srt)` 打包。重建会写入同名发布物。
