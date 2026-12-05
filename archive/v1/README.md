# ENTANGLED — Living Network

A small local WebGL prototype for the *ENTANGLED — Nothing Exists Alone* visual album. It builds one deterministic, spatial filament graph and slowly carries the camera through it. The prototype is wordless in the captured image; the playback controls are HTML outside the canvas and are hidden in exports.

## Run locally

Requires Node.js 18+ and a WebGL-capable Chromium browser.

```sh
npm install
npm run dev
```

Open the printed local URL. `npm run build` creates the static browser bundle.

## Determinism and capture

All procedural geometry uses the fixed seed in `config/visual.json`. The page exposes `window.renderAtTime(seconds)`, which sets camera, signal phases, and shader time from the supplied timeline value and renders one frame without reading the wall clock. Interactive preview loops a 60-second study. Capture can target an arbitrary duration:

```sh
npm run render -- --duration 45 --fps 30 --width 1920 --height 1080
```

The capture script writes PNG frames, a provenance manifest, and an MP4 to `exports/`. It requires a locally installed Playwright Chromium and FFmpeg. For a quick browser preview, use `--preview` (640×360, 8 fps, 8 seconds). MP4 is silent unless `--audio path/to/master.wav` is supplied; the script then muxes the original audio stream unchanged when FFmpeg supports it. The default render is silent and does not infer album timing.

## Audio and album timeline

Place a licensed local file under `assets/audio/` (ignored by Git). `config/tracklist.example.json` intentionally has null durations and starts: replace them only after measuring the final mastered album. `config/cues.example.json` is an editable empty cue list. The render pipeline currently accepts an audio file for muxing but offline feature extraction and audio-reactive mappings are not implemented yet. No microphone permission is used.

## Controls

- Pause / play the preview and scrub the 60-second deterministic loop.
- Adjust seed, palette, density and camera speed in `config/visual.json` and source constants.
- Use `window.renderAtTime(seconds)` from the browser console or capture script.

## Prototype status

- Implemented: fixed-seed sparse 3D curve network, cross-lane links, restrained material, depth haze, sparse motes, fixed-time camera and signal placement, browser preview and frame capture path.
- Partial: the junction study has one explicit geometric split/merge with paired traveling signal heads. General graph-wide branch routing and energy-aware splitting remain unimplemented.
- Not implemented: eight track states, offline audio analysis, live audio feature preview, editable cue application, branching signal propagation, camera collision validation, resume checkpoints, stress/memory QA, and full album assembly.
- Export deliverables are only complete after a local browser/FFmpeg render has run and been visually checked. Do not treat unrendered files as proof of a successful film.

See [ART-DIRECTION-NOTES.md](ART-DIRECTION-NOTES.md) for the current visual decisions and tuning points.
