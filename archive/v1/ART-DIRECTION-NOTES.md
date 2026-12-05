# Art direction notes

## Current study

The first pass uses thin warm-gray strands against charcoal, with a slow axial camera and a sparse dust layer. Nine spatial lanes contain imperfect curves, parent-like continuations and occasional cross-lane bridges. Filament opacity stays low and a slow bounded envelope changes its visibility. Signal points trace interpolated locations on those curves.

## Watch for

- The regular lane scaffolding can read too much like a tunnel if links become too evenly spaced. Break this rhythm by adjusting lane offsets, branch bends, and link selection.
- Point pulses can feel like stars instead of signals if too many are bright at once. Keep `signalCount` low and reduce shader alpha before increasing glow.
- Thin tube strands may feel synthetic at small display sizes. Increase tube radius slightly only after checking a 1080p frame.
- Fog should preserve dark space; do not increase density to solve weak depth separation.

## Main controls

`config/visual.json` holds seed, base palette, lane and branch counts, camera speed, signal count and capture defaults. Filament opacity, curve shape and camera path range are currently in `src/main.ts` and GLSL materials in `src/shaders/`.
