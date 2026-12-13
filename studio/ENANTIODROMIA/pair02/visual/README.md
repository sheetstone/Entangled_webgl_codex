# 叩与应 · The Infinite Room

A visual study for the full A arrangements. Thunder and Wind share a displaced sheet with 768 × 512 cells and four excitation sites. Thunder buckles radially into layers of black mineral and gold. Wind folds along a traveling wave, with 36 separate threads trailing a vermilion seed. The seed is a screen-space emblem, shaded separately from the 3D material. During a vocal exchange the mineral picks up cool highlights and the fabric gains warm threads.

## Listening map

- Thunder 02:42–03:07. The exchange begins around 02:45 and the strike around 03:04.
- Wind 01:13–01:32. The exchange at 01:15.58 gathers the threads. A strike passes through the silk at 01:28.78.
- Wind final ten seconds into Thunder first eight. The last and first knocks use the same 210 ms source gesture. A quiet gold contour joins their frames. This is an editorial loop for this pair only.

The timelines are read at absolute sample times. For every network transfer with amplitude a and elapsed time u ≥ 0, the excitation is a × exp(−1.7u) × (1 − exp(−18u)). Each receiving site also oscillates at its note frequency divided by 196, translating a G3 tone to a visible cycle per second. Air, vowel cloud and exchange envelopes follow the performance durations. This is a visual interpretation of the score, not a physical model of the recorded wavefront. The camera and material also move between notes. No external imagery or added effects audio.

## Run

From studio/ENANTIODROMIA/pair02 with exports/full02 present, use Node with workspace Playwright, Chromium, FFmpeg, ffprobe and Python Pillow. WebGL2 and EXT_color_buffer_float are required. The offline renderer uses ANGLE Metal.

```sh
PORT=5188 node visual/serve.mjs
```

Open the printed loopback URL. Music loads paused at the excerpt. Scrub either song to hear it in full. Select one of six seeds and use the two jump buttons. Wind ends by loading Thunder at zero. Streaming between separate files can pause briefly. Use The-Reply.mp4 for the rendered transition.

### Rebuild in a new exports/echo01 output location

```sh
node visual/check.mjs
node visual/render.mjs
python3 visual/sheet.py
node visual/render.mjs Thunder,162,4,25 Wind,73,3,19 Wind,249.07866666666666,3,10 Thunder,0,4,8
python3 visual/reel.py
```

Arguments are track, start seconds, seed, duration and optional width. Seeds.jpg compares different times and seeds. Contact.jpg samples the final reel. The renderer compares the theoretical end frame of Wind against the opening of Thunder as two 640-pixel JPEGs. The last encoded Wind frame is one frame before that endpoint. Offline output is 24 fps. The [YouTube build](../../youtube/README.md) renders both complete tracks.
