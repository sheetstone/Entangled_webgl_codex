# ENTANGLED — Living Field
## V2 · Pure mathematical shader / Codex implementation handoff

Artist: theMoon follower · Album: ENTANGLED — Nothing Exists Alone.

Status: exploratory branch; V1 Three.js handoff is archived unchanged. V2 supersedes V1 only for this experiment, not for the released artwork. The original cover image is not embedded in this handoff; use the user's actual cover as the visual reference when available. A standalone WebGL2 shader sketch is supplied as a starting point, not an approved final render.

## 1. Artistic intent

Create a living, abstract, interconnected universe entirely from mathematical functions evaluated on the GPU. The viewer passes through interwoven filaments that suggest roots, neural paths, flowing currents and cosmic relationships without literally depicting any of them. Randomness should create an extraordinarily rich family of asymmetric, delicate, layered compositions, not mere flickering noise. The image should look like a moving piece of contemporary abstract art.

V1 relied on a CPU graph and 3D spline geometry. In V2, **the field itself is the sculpture**. No Three.js, React Three Fiber, imported meshes, CPU-generated root curves, particles as scene objects, stock textures, or prerecorded backgrounds. Use native WebGL2, GLSL ES 3.00, a fullscreen triangle, and a small JavaScript host. GPU buffers/textures for a genuinely shader-based simulation may be explored later, but the first prototype should be stateless and procedural.

Preserve negative space, warm bone-white and antique-gold filaments against near-black, very subtle depth haze, quiet highlights, no text or symbols. Avoid a regular grid, hexagonal cells, repeated spokes, a central vortex, obvious tubular tunnel, generic starfield, sci-fi UI, or indiscriminate neon glow. Random structure is rich; motion remains slow and gentle.

## 2. Mathematical architecture

### A. Primary connected field

Start with a continuous 3D domain deformation W(p, t, seed) using low-frequency vector fBm, curl-like noise, smooth shears and multi-axis rotations. Apply a connected implicit line network in this warped domain. An implementation candidate is a lattice of potential edges: use canonical hashed integer edge coordinates to choose edges consistently on both sides of each junction. A connected coarse backbone should be designed first, then add or remove secondary edges and short branches deterministically. Do not simply draw independently scattered lines and call them connected.

For an axis-aligned candidate edge in unwarped coordinates, the perpendicular distance to its centerline is the length of the two perpendicular fractional offsets. For more irregular junctions use actual distance to a segment or a spline approximation. Continuous domain warping bends the entire graph coherently, so connected endpoints remain shared. The resulting distance estimator is not necessarily an exact SDF; do not assume a safe unit raymarch step under arbitrary deformation.

Alternative experiment: sample a procedural vector flow field and integrate short streamlines in shader space, with shared seed/junction logic. Another option is a warped Voronoi **edge** skeleton (not ordinary F2-F1 cellular walls). In 3D, proximity to a triple-cell equidistance locus is a better edge candidate than simply using the two nearest distances. Benchmark each option separately; choose by aesthetic quality rather than algorithmic novelty.

### B. Multi-scale richness

Use 3 scales of coherent structures: large structural filaments, finer connected secondary strands, and very faint fine-grain threads. Vary density, local alignment, curl, branching probability, thickness, junction brightness, and curvature spatially using a separate low-frequency field. Where possible anchor fine strands to the same backbone instead of superimposing unrelated independent networks. A multi-scale overlay is acceptable for exploration, but do not claim it is globally connected until verified.

Use seeded hashes (e.g. integer hash of cell/edge ID and seed), not frame-random numbers. Different seeds should generate substantially different worlds. Long-distance travel through a stable world provides fresh arrangements without rebuilding it every frame. Modulate slowly and continuously. Avoid thresholding animated noise in a way that makes entire edges pop in/out; animate visibility softly or use persistent topology.

### C. Rendering

Raymarch the 3D field from a slowly moving camera. Estimate filament core and halo via distance to the implicit line, use local width and glow separately. Accumulate bounded emission and transmittance with depth attenuation; use adaptive stepping only after checking for missed fine structures. Avoid applying a large bloom to the entire image. Add cheap anti-aliasing and soft coverage for subpixel threads. Near-camera fade prevents blinding intersections. Use a stable camera basis and controlled slow forward drift, yaw and lateral translation. No zoom synced to the beat.

Suggested pipeline: first pass evaluates geometry/field and lighting; optional second pass combines a restrained blurred emission texture, tone mapping, subtle grain and final grade. Prefer resolution-aware shader settings and an efficient preview profile. A single-pass prototype is sufficient to establish the look.

### D. Signals and animation

Generate moving illumination along actual procedural edge coordinates; use the edge's normalized longitudinal coordinate and stable phase offset. If implementing propagation across junctions, ensure phase and edge adjacency are consistent; otherwise describe it honestly as local traveling illumination. Avoid claiming physically simulated energy transmission where none exists.

Maintain separate time scales: camera motion over tens of seconds, structural modulation over minutes, local energy drift over several seconds. Randomness is spatially structured and time-continuous. Don't use independently randomized frames. For a seamless loop, use a periodic camera trajectory and periodic field modulation; do not label a forward-travel sequence seamless unless the first/last transition is tested.

## 3. Controls and exploration

Expose at least: seed, camera speed, global field scale, primary density, secondary density, warp amplitude, warp scale, filament width, spatial clustering, brightness, halo, haze/depth, signal speed, time, resolution scale. Provide reproducible presets as JSON (or equivalent). The first sketch can expose only a subset; extend controls during implementation.

Create a contact sheet of 12–16 substantially different seeded stills, at the same time and camera framing, then select 3 promising seeds and render 30–60 s motion tests. Also vary time at one fixed seed to verify coherent evolution. Compare these artistic hypotheses:

- A: warped connected backbone, very sparse and sculptural.
- B: dense layered web with thin fibers and open pockets.
- C: strongly directional flow with occasional cross-links and large quiet chambers.

All three should share one restrained palette. Do not add assets to hide failures in the math. Prioritize composition over density. Document selected parameter values, not just adjectives.

## 4. Audio integration and eight-track arc

Keep the first visual prototype silent/ambient until approved. Later, use deterministic offline audio analysis from the actual album master: smoothed bass envelope subtly affects breathing; transient density influences local signal activity; sustained spectral energy affects depth/haze. Do not pretend frequency bands isolate specific instruments or voice. Use user-provided stems if available. Smooth, bound and cap all mappings; no strobe or hard cuts.

Same shader family throughout album; vary parameters gradually with actual track timings. The Observer: sparse emergence. The Space Between Us: two areas of concentration and bridging. A Language Without Words: irregular local signal timing. Everything That Breathes: interdependent layers. The Invisible Thread: reveal hidden connections. Beyond the Skin of Earth: open negative space. A Thousand Suns Within: luminous expansion. I Am, Therefore We Are: return to intimate density and quiet. Do not invent chapter timestamps; derive from final edited audio.

## 5. Engineering deliverables

Keep V1 intact under archive/. Start V2 on a separate branch or directory, no Three.js dependencies.

- src/main.js: native WebGL2, compile/link diagnostics, uniforms, resize, UI.
- src/shaders/field.frag.glsl: procedural geometry, ray integration, lighting; fullscreen vertex shader.
- config/presets.json, tracklist.json and cues.json when available.
- scripts/render_frames.mjs: deterministic frame capture, checkpoint/resume.
- scripts/analyze_audio.py and scripts/assemble_video.sh: audio analysis and FFmpeg export.
- README and AGENTS.md with installation, rendering, artistic rules and limitations.

Expose window.renderAtTime(seconds) and a deterministic seed setter; capture exact frame times n/fps. Start with 720p / 30 fps preview, then 1080p / 30 fps, 4K only after benchmark. Headless capture may use Chromium with GPU acceleration or a documented fallback. Record GPU/driver, resolution, frames/sec, seed, config, audio hash and encode command. Preserve soundtrack when muxing wherever compatible; validate audio/video length and sync. Do not assume realtime 4K performance.

## 6. Acceptance criteria

Phase 1: native WebGL2 implementation actually compiles and renders; contact sheet; 3 short clips; visible foreground/midground/background parallax; convincing irregular filament crossings and several obvious connected junctions; seed changes produce distinct forms; identical seed/time/config repeat within GPU tolerance; no abrupt temporal flicker; no visible regular grid or repetitive radial tunnel. Show a screenshot at 1080p and actual performance measurements. If a GPU/browser is unavailable, explicitly report that shader execution is not validated.

Phase 2: choose a seed/preset with the user; refine topology, visual detail and temporal motion; add offline audio-reactivity and an actual MP4 preview. Phase 3: full album export using verified track timings, with checks for dropped frames and color/black-level integrity.

## 7. Immediate Codex instruction

Read this handoff and the accompanying ENTANGLED_V2_SHADER_SKETCH.html. Preserve the archived V1 project. Treat the sketch as a mathematical starting point, not a visual target or finished solution. Run it locally and inspect screenshots, then improve its graph topology and field warping until it resembles the user's abstract cover. Produce the contact sheet first. Choose several genuinely distinct seeds, not just color variations. Do not introduce Three.js or CPU scene geometry. Report actual tests, performance and remaining problems. Do not proceed to full album rendering until the visual prototype has been approved.
