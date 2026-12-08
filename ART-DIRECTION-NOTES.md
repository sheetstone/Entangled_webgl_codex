# V2 art-direction notes

## Target character

Use the supplied warm interwoven-energy artwork as a light and motion reference: connected flowing structures, numerous fine companions around a few readable main filaments, amber and bone highlights, deep dark pockets. Keep the field abstract, asymmetrical and spatial. The reference's exact central helix should not become a repeated template.

## Field hypotheses

- **A — Warped Backbone:** broad Voronoi edge skeleton, modest domain warp and sparse emission.
- **B — Interwoven Field:** main and finer edge skeletons with stronger warp and density.
- **C — Drift and Crosslinks:** directional slow shear and medium density with open lateral chambers.

The seed-101 comparisons led to three exploratory animation candidates. A reads as the most sculptural, B gives the busiest web, and C has the strongest directional layering. They remain experiment variants rather than a selected final look. The 16-seed sheet contains both compelling tangled worlds and sparse/overly regular failures; those outliers are useful evidence for the seed controls.

## Tunable values

The controls in `index.html` cover seed, warp amplitude, density, filament width, emission brightness, depth haze, camera speed and render scale. `config/presets.json` holds field lattice scale, secondary-layer strength and directional flow. In `src/shaders/field.frag.glsl`, seeded nested sine swirls create broad cloud folds and finer local twists; `voronoiEdge()` returns distance to the three-nearest-site equality skeleton. The ray integration gives strands a fine bright core, warm middle and broad dim rim, with width and illumination drifting by seed, position and continuous time.

## Status

Native WebGL2 shader compilation and Chromium Metal rendering were confirmed. The V2 contact sheet, matched A/B/C stills, 1080p reference still and three short MP4 previews were generated. The 1080p PNG-readback capture rate was measured at about 0.34 fps on the M1 Pro test host; improve field-query cost before high-resolution animation export.
