# EMERGENCE · 完整编曲 05

[整张连续版](../exports/full05/EMERGENCE%20-%20Continuous.m4a) · [单曲母带](../exports/full05/WAV/) · [单曲试听](../exports/full05/Listen/) · [MIDI 与事件谱](../exports/full05/MIDI.zip) · [测量数据](FULL05_QA.json)

## 听觉路线

这一版用三个动作串起八首歌。乐器轮流领唱，让听众在换音区之后仍能辨认动机。进入原唱密集的段落时给主唱让位。终曲让不同歌曲的动机第一次在同一句里对话。

1. **越过十二扇窗**。颤音琴的音程由簧管向反方向回答。后段把同一个音程形状带进别的和声。
2. **两滴水的距离**。相近频率间的差逐句收拢，低弦把长音托在上行旋律下面。
3. **三问五答**。木琴和颤音琴轮换三点与五点节奏，密集段落让两个节奏叠合。
4. **同一口呼吸**。三个相位振子的同步程度决定主旋律迟几格进来，原曲底鼓保持不变。
5. **雨后三音**。枝尖、根系、雨林三段沿用原试听分轨。新写的前奏从三个音开始，尾部再把它缩短。
6. **一粒无穷**。同一动机在三个音区以不同速度展开。原手稿严格减半，外围变奏允许低声部拉宽到 1.5 倍。
7. **偏离的星**。复用原手稿的 Lorenz 轨迹选择五音句的最高音和丝弦亮度。
8. **众声成河**。声部借用彼此的起拍。尾声的高音引用第五首 G、降 B、D、C、A，低声部用第一首的反向音程回答。

## 母带实测

章节为连续试听版交接中点，时长为未交叠的单曲秒数。事件只计新增音符。响度为 LUFS-I，峰值为 dBTP。

| 章节 | 曲名 | 秒 | 段 | 音符 | WAV 响度 | WAV 峰值 | AAC 峰值 |
|---|---|---:|---:|---:|---:|---:|---:|
| 00:00 | Between Twelve Notes | 254.799 | 9 | 236 | -15.1 | -1.8 | -1.8 |
| 04:13 | Perfect Imperfection | 253.999 | 10 | 237 | -14.8 | -1.8 | -1.9 |
| 08:22 | The Geometry of Rhythm | 253.999 | 10 | 347 | -14.4 | -1.8 | -1.8 |
| 12:32 | Numbers Beneath the Skin | 254.079 | 10 | 268 | -15.2 | -1.8 | -1.8 |
| 16:42 | The Shape of Growth | 253.119 | 9 | 282 | -14.4 | -1.8 | -1.8 |
| 20:51 | Infinite Within | 254.159 | 10 | 286 | -14.0 | -2.4 | -2.5 |
| 25:01 | Beautiful Disorder | 254.479 | 10 | 312 | -14.6 | -1.8 | -1.8 |
| 29:11 | Emergence | 269.439 | 10 | 266 | -14.3 | -1.8 | -1.8 |

连续版共 2018.686 秒。WAV 为 -15.1 LUFS、-1.8 dBTP。AAC 为 -15.1 LUFS、-1.6 dBTP。交接使用相邻歌曲的估计拍点，按尾音选择交叠长度和淡变中点。未改变单曲速度，交接前后仍有原曲的速度变化和动态起伏。

## 单曲内的入口

- **01** 00:05 seed, 00:25 mirror, 00:50 01, 01:28 bass, 01:53 answer, 02:26 air, 02:47 canon, 03:23 summit, 03:52 home
- **02** 00:07 seed, 00:27 bass, 00:56 air, 01:21 answer, 01:48 mirror, 02:04 02, 02:45 air, 03:04 canon, 03:33 summit, 03:57 home
- **03** 00:06 seed, 00:30 answer, 00:57 bass, 01:19 canon, 01:49 air, 02:10 mirror, 02:38 summit, 03:04 03, 03:40 answer, 03:59 home
- **04** 00:04 air, 00:21 seed, 00:46 bass, 01:13 mirror, 01:44 04, 02:24 answer, 02:45 air, 03:08 canon, 03:43 summit, 04:02 home
- **05** 00:07 seed, 00:26 bass, 00:49 answer, 01:15 05a, 01:54 05b, 02:28 air, 02:46 05c, 03:24 summit, 03:53 home
- **06** 00:07 seed, 00:27 mirror, 00:57 canon, 01:22 bass, 01:45 air, 02:13 answer, 02:42 seed, 02:55 06, 03:33 summit, 03:58 home
- **07** 00:05 air, 00:25 seed, 00:47 answer, 01:17 bass, 01:48 mirror, 02:16 air, 02:38 canon, 03:15 07, 03:48 summit, 04:06 home
- **08** 00:04 seed, 00:24 bass, 00:52 mirror, 01:19 answer, 01:49 air, 02:11 canon, 02:49 08, 03:24 summit, 03:54 reprise, 04:16 home

## 复现与边界

从专辑目录运行。用 config/sources.json 校验本地原曲。先按照 Memory 01、Chamber 04 笔记生成手稿分轨。正式输出目录为 exports/full05，保留当前版本时请在独立的新副本中重建。需要 Python、NumPy 和 FFmpeg，人声分析使用本机已有的 MLX 环境和 mel-roformer-zfturbo-vocals-v1-mlx。没有调用 ACE。

```sh
python3 -B inventory.py
python3 -B production/map_song.py
"../../../Music video compose/.venv-audio/bin/python" -B production/vocals.py "../../../Music video compose/.audio-models"
python3 -B production/render.py
python3 -B production/continuous.py
python3 -B production/audit.py
python3 -B production/report.py
python3 -B production/player.py
```

[试听台](http://127.0.0.1:4196/) 用本机 WAV 播放。每首编号目录中的 Instruments.wav 是新增乐器总和，Lower、Middle、Upper 为实际使用的分轨。还原单曲时把 Instruments.wav 与 48 kHz 原曲解码结果相加，再应用 qa.json 的 gain（dB）。Sum.wav 是未衰减的浮点中间文件，峰值可能高于 0 dBTP。请使用 WAV 目录里的 24 位母带播放。

事件以 score.json 的 sample 和 frames 为准，单位为 48 kHz 样本。原手稿保留局部拍号索引，新增事件使用全曲拍点。MIDI 保存声部与速度图，音色、混响、歌声闪避和微小的双频差保留在音频渲染中。估计人声只参与入点选择和增益控制，原始立体声全程保留。节拍、和弦和声部空间来自自动估计与编曲规则，未逐音人工听校。技术检查包含源文件校验、十段手稿逐样本比对、分轨重建、响度、峰值、解码时长及章节时间。
