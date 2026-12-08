# ENTANGLED — V2 · Living Field

An experimental branch that renders a procedural universe directly in **native WebGL2 / GLSL ES 3.00**. The field is evaluated mathematically per ray; V2 contains no Three.js dependency, imported meshes, CPU-generated curves, particle scene, or stock background.

The Three.js project is preserved under [`archive/v1/`](archive/v1/) and on the `V1-Three.js` branch. The V2 Git branch is `V2-Living-Field` (Git refs cannot contain spaces or an em dash; its display name is “V2 — Living Field”).

## Run

Requires Node.js 18+, a WebGL2 browser, Python 3 with Pillow for contact-sheet assembly, and FFmpeg for video previews.

```sh
npm install
npm run dev
```

The control panel exposes seed, warp, density, width, brightness, depth haze, camera speed, and resolution scale. `window.renderAtTime(seconds)` renders a deterministic time; `window.setSeed(seed)` changes the procedural world. `H` hides the panel. Preview uses a reduced resolution scale by default; increase it for still captures.

## Math overview

The main field is a jittered 3D Voronoi edge skeleton. At each sample, a 3×3×3 neighborhood of deterministic sites is evaluated; points equidistant from the three nearest sites lie on connected Voronoi edges and share junctions at higher-order ties. Seeded jitter and nested, continuously animated domain warps bend the network into broad cloud-like folds with finer local twists. A secondary finer skeleton is blended into the main field. Each strand receives a seed- and time-dependent width and brightness drift: a narrow ivory core, a broader warm middle, and a very faint wide rim create the bright-center/dark-edge profile. A conservative fixed-step ray integrator adds depth attenuation. The warped distance is approximate, not a mathematically exact SDF, so step lengths are capped.

Three comparison configurations are in [`config/presets.json`](config/presets.json): sparse warped backbone, dense interwoven layers, and directional drift with cross-links. Presets share one palette and differ in the field scale, warp, secondary network, flow and density.

## Exploration deliverables

Generate a same-time seed comparison contact sheet:

```sh
npm run seeds
```

This captures 16 deterministic seeds with the same preset, time and camera framing into `exports/v2-contact/`, then assembles `contact-sheet.png`. Options include `--seeds 17,101,... --preset "B — Interwoven Field" --time 8 --width 640 --height 360`.

The checked-in preset hypotheses were compared at the same seed/time before animation. Seed 101 showed an especially legible, varied network, so the three clips use that same seed to isolate preset behavior. Render three short silent comparisons, one per mathematical preset:

```sh
npm run previews -- --duration 6 --fps 12 --width 640 --height 360 --seed 101
```

Outputs are `exports/v2-previews/A-warped-backbone.mp4`, `B-interwoven-field.mp4`, `C-drift-crosslinks.mp4`, PNG frame sequences, and a render manifest. The 16 seed stills and contact sheet are in `exports/v2-contact/`; matched A/B/C stills for seed 101 are under `exports/v2-config-comparison-final/`.

## Measured preview performance

On this MacBook Pro with Apple M1 Pro, Chromium ANGLE Metal, a 1920×1080 viewport and full-resolution canvas, three exact-time render + PNG readback captures took **8.91 s (0.34 captured frames/s)**. This includes screenshot/readback and automation overhead, not just GPU draw time. Native interactive playback and higher export rates need additional shader optimization; the current rendered animations are intentionally 640×360 at 12 fps. A 1920×1080 still from seed 101 / preset B is saved in `exports/v2-final-1080/`.

## Current limits

- Voronoi triple-distance is a connected edge-skeleton estimator, but its distance is only approximate after domain warping. The ray step is clamped; rare thin-edge misses remain possible.
- The secondary skeleton is a separate seeded network blended into the primary one. It is not globally anchored to the main graph everywhere.
- Local illumination drifts on deterministic spatial phases; V2 does not yet propagate signals through graph adjacency.
- Audio, track states, seamless looping, adaptive quality, resume/checkpoint capture, 1080p performance measurements, and final album export remain future work.
- The 1080p capture rate is slow on this host because the field performs repeated nearest-site searches per ray. Keep 1080p for still review until adaptive field evaluation or a lower-cost field approximation is implemented.
