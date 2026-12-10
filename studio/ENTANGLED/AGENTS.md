# V2 project rules

- Keep the root V2 implementation native WebGL2 and GLSL ES 3.00; do not add Three.js or CPU scene geometry.
- V1 under `archive/v1/` is a frozen source snapshot. Do not edit it on the V2 branch.
- Preserve deterministic `window.renderAtTime(seconds)` and seeded spatial hashing.
- Develop the connected field math and composition before polishing post-processing or audio behavior.
- Keep palette restrained, leave open dark regions, and avoid grids, radial tunnels, generic starfields and fast flashes.
- Never claim the implicit graph is globally connected unless the field construction supports it and the rendered result has been reviewed.
- Export frames to ignored `exports/`; keep manifests with actual seed, preset, resolution, fps, frame count and shader hash.
