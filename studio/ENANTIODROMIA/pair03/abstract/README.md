# 坎离 · 一息之隙 / The Hollow

48 秒抽象双联试片。坎的横向折叠向中心收束，离从同一处空白向上舒展。512 条闭合纤维各采样 2048 次，共享一个连续变化的角度场。内缘附近的点自然聚光，中心的暗处由曲线绕行产生。顶点着色器用固定整数散列选择纤维疏密、离散程度和微尘，时间连续。半浮点纹理累加后按多级采样散射。

影片前 24 秒取自水的最后 24 秒，后 24 秒取自火的开头，两段各自淡入 120 ms、淡出 180 ms。镜头与收束时间由片段决定。原曲时间线里的 Rim、Bubble、Vowels、Radiance 分别影响内缘波纹、空隙尺度、褶皱幅度、局部光强。剪辑版使用相对片长的时间轴，不能直接套用到两首全长。

在 pair03 运行，需现有 exports/full02 的两首终版 WAV 和时间线、Playwright Chromium、Metal 和 FFmpeg。仅更新 exports/breath02。

- `node abstract/render.mjs` 输出 12 张静帧。
- `node abstract/render.mjs film` 输出 The-Hollow.mp4，1080p 24 fps。
- `python3 abstract/contact.py` 从成片取样制作 Frames.jpg，并读取乾坤和震巽现有 Contact.jpg 制作 Triptych.jpg。需要 Pillow。
