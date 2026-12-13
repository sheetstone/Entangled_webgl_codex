# ENANTIODROMIA · 1080p30 publication build

Run from studio/ENANTIODROMIA on the Metal render host with Node, Playwright Chromium, Python, NumPy and FFmpeg. All generated files are local to exports/youtube01. For a different cut or modified inputs use a new output directory throughout. Render resumes by skipping closed numbered segments. Do not mix segments across revisions.

~~~sh
python3 youtube/plan.py
node youtube/probe.mjs
caffeinate -i node youtube/render.mjs
python3 youtube/package.py mux
python3 youtube/titles.py
python3 youtube/verify.py
~~~

The plan reads duration in samples from the finished stereo WAVs, with a shared 48 kHz clock and 1600 samples per frame. Video boundaries are rounded on the cumulative timeline. Audio uses the eight complete masters at unity gain in sequence, encoded once to AAC. No time stretching, title cards, extra Sky audio, automated upload, or added crossfades. The optional SRT identifies each track for six seconds. The text file with chapter links uses whole seconds rounded down.

Native WebGL2 at 1920 × 1080 and 30 distinct samples per second. High profile AVC, Rec.709, hardware WebCodecs target 21 Mb/s. Frame order and count are checked at encoding before atomically committing each group of up to 150 frames. FFmpeg assigns constant timestamps, writes chapters and relocates the MP4 index for streaming. The verification script checks the decoded audio and video and examines one frame per second for black or repeated samples.

- Sky and Ground use Turning 01 with the original membrane and tide presets, seeds 1 and 2.
- Thunder and Wind use full02, original room seeds 4 and 3.
- Water and Fire use full02. The Hollow uses each full song's score time. Its shader clock is offset to preserve the 24-second hinge of the study at the actual track boundary. The preview-only fade is removed.
- Mountain and Lake use full01 and their continuous player clock. The last eleven seconds converge on Sky. The video stops at the end of Lake so replay starts with Sky.

Manifest, audio, timed titles, release copy, chapter metadata, reference frames and checks live alongside the MP4. The numbered .h264 files are intermediate streams, not delivery files.
