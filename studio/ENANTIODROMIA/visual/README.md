# 返 · Return 01

From studio/ENANTIODROMIA run the following with Node 22 and the existing local Turning 01 WAVs and timeline JSON. The player uses a loopback-only server with byte ranges. Open the printed URL in a WebGL2 browser. Playback starts paused four seconds before the first turn. The audio scrubber covers each full track. Use the two buttons for the first and second turns, then select a form and seed. Double-click the image to toggle playback.

```sh
PORT=5187 node visual/serve.mjs
```

Three surface families share nine populations and a closed seed. The field value follows the score's cubic arc except during Phase return, where the same half-cosine as turning.py controls the spread. The magnitude of the mean of nine complex unit phasors controls small contractions and glints. The common carrier cancels. This is a standard phase coherence statistic. Surface design and the reciprocal population are artistic choices. The 7.6% counterflow expands as the primary sheet contracts. Vocal and Organism events modulate edge displacement and breathing. No audio FFT or camera footage.

The UI uses 850k points at 720p. The captures use 1.85 million per frame, 1080p at 24 fps. Point sprites accumulate into RGBA16F, then a multiscale glow is sampled from its mip chain. Requires float render targets and additive float blending. Offline Chromium uses ANGLE Metal. These commands need workspace Playwright, Chromium, FFmpeg, ffprobe and Pillow. Use a fresh exports/world01 for video renders. No argument produces 12 seed stills. The reel trims and fades the three music excerpts at the edit points. The source files stay intact.

```sh
node visual/check.mjs
node visual/render.mjs
node visual/render.mjs Sky,135,0,1,17,1920,1850000 Ground,74,1,2,16,1920,1850000 Sky,222,2,1,14,1920,1850000
python3 visual/contact.py
python3 visual/reel.py
```

See shots.json for track, absolute seconds, form, seed and duration. The three-row Contact.jpg is sampled from the finished videos. Full album rendering uses the [YouTube build](../youtube/README.md).
