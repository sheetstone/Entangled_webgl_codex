# 杯中一息 · The Glass Between Us

坎，水流尽后，杯脚有一颗坚固的光。离，火最旺时，玻璃中央却生出了空。两个人隔着年月，向同一片花园看去。

74 秒原创叙事小样。中文字幕是写给画面的两封短信，没有录制新旁白。保留两首终版选段的声音。花园、孩子、雪窗、父亲均为 plates.js 用固定种子 23 绘制的剪纸式图层。人物是剪影，镜头与光影承担动作。glass.frag 用旋转曲面轮廓、近似反射和反向纹理映射表现杯子与气泡。吹制与冷却采用叠化，属于诗意省略。

在 pair03 目录运行，需要仓库的 Playwright Chromium、macOS Metal、宋体及 FFmpeg。输入是 exports/full02 中两首 Transformed WAV 和对应的 Water、Fire 时间线。所有产物写入忽略的 exports/glass01，重复执行会更新本试片。

- `node visual/render.mjs` 输出分镜静帧。
- `node visual/render.mjs film` 输出 The-Glass-Between-Us.mp4，1920×1080，24 fps。
- 渲染后可在 pair03 运行 `python3 -m http.server 8088 --bind 127.0.0.1`，打开 http://127.0.0.1:8088/visual/ 逐段查看或关掉字幕。实时版读取短片音轨，以音轨时间驱动 WebGL2。

剪辑点和字幕在 film.js。片中第 0、18、34、45、60 秒依次进入水 56 秒、水末 16 秒、火开头、火 121 秒、火末 14 秒。各段独立淡入 120 ms、淡出 180 ms，未变速。使用原曲采样位置计算 Rim 的水纹、Bubble 的光晕、Radiance 的炉光、Vowels 的吹胀和乐谱弧线的微尘亮度。镜头运动按故事时间编排。
