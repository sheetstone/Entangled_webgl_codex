# EMERGENCE · Flow 02

[旋律版](../exports/flow02/Flow.m4a) · [纯回声](../exports/flow02/Echo.m4a) · [原曲](../exports/flow02/Original.m4a)

与 [Memory 01](MEMORY01.md) 相同的 8 段 64 拍素材。每四拍估计一次低频起音相位，平滑得到局部拍点。在整拍或半拍读取早 1、2、3、4、6 或 8 拍的伴奏。原速正放，保留目标音及其前三个上方谐波附近的频带。Flow 用 80% 回声幅度，加入柔和拨奏。两版均保留原曲，主唱强时跳过或减弱回应，底鼓附近闪避。

第三首的落点间隔为三个八分音符。第五首的句长按 1、2、3、5、8、5、3、1 演变。第六首把三音动机节奏压缩一半。第八首呼应第一首的轮廓，只用自身录音。

每首三版 WAV 响度相差至多 0.01 LU。下表为新增声部相对原曲的整段 RMS（dB）。独奏保留混音电平。节拍和音组来自估计，仍需耳听稀疏段落和人声残留。

| 曲目 | 回应数 | Echo | Flow |
|---|---:|---:|---:|
| Between Twelve Notes | 30 | -25.44 | -23.94 |
| Perfect Imperfection | 22 | -31.7 | -29.32 |
| The Geometry of Rhythm | 23 | -28.91 | -26.79 |
| Numbers Beneath the Skin | 35 | -25.98 | -23.8 |
| The Shape of Growth | 28 | -24.71 | -23.71 |
| Infinite Within | 35 | -26.58 | -24.63 |
| Beautiful Disorder | 23 | -30.17 | -26.66 |
| Emergence | 28 | -27.93 | -25.87 |

在专辑目录运行 `python3 -B lab/serve.py --flow` 可打开 [试听台](http://127.0.0.1:4193/)。全新构建先按 Memory 01 完成 grid.py 和 voices.py，再执行 `python3 -B inventory.py` 与 `python3 -B lab/flow.py`。已有 exports/flow02 会阻止覆盖。score.json 保存采样位置、节拍、原声位置与音高，qa.json 记录实测结果。
