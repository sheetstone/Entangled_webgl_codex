# 蓝石归天 · One Blue Stone

This album-local experiment reads the original Sky shader, style 0, seed 1 and the two new performance timelines. No previous album or master is rewritten.

From pair04 with Playwright Chromium, macOS Metal, FFmpeg, and Python:

~~~sh
python3 visual/listen.py
node visual/serve.mjs
~~~

Open the loopback URL printed by the server. The realtime version plays both complete 48 kHz masters in sequence followed by six seconds of Sky, with AAC audio for browser compatibility. The player uses 850k points at 720p. The last button seeks 14 seconds before the turn. Double-click to play or pause. The camera clock runs continuously across both tracks. The album inputs must be available locally under exports/full01 and ../exports/turning01. listen.py requires a fresh Return.m4a path.

~~~sh
node visual/check.mjs
node visual/render.mjs
node visual/render.mjs film
~~~

The outputs live in exports/still01. The 62 second offline edit uses the last 24 s of Mountain, last 32 s of Lake and first 6 s of Sky. The edit has a separate clock so its folds vary from full playback. The abbreviated cut has short fades at the first splice. Lake leads straight into Sky. Neither version loops the music automatically.

82 warped strata open into an oscillating sheet. Stone, Vowels and Horizon affect compression, surface drift and light. Each Skips event in Lake provides five contact times and stereo positions for the blue point cloud and its traveling ripples. The last eleven seconds of Lake deform the same particle IDs into the original Sky coordinates. At the boundary we switch to the original engine. render.mjs compares the uncompressed 1080p canvas with a separate Sky render at 0 and 2 seconds using 1.85 million points. Encoded H.264 frames are lossy. No earlier full-length Sky film was assumed.
