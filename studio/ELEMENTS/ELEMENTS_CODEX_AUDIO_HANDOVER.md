# ELEMENTS — Codex Audio Production Handover

**Artist:** theMoon follower  
**Revision:** 1.0 — 2026-12-08  
**Status:** Implementation brief; mixes and final source selections are not approved.  
**Working direction:** Living Matter / Instrumental Identity — Immersive natural-sound integration

## 1. Mission and creative decisions

Create a reusable local audio-production pipeline for ELEMENTS that transforms real, rights-cleared environmental recordings into expressive musical layers within the existing ACE Music tracks. The result must sound like a coherent musical work, not an EDM song with a nature soundtrack pasted on top.

Prioritize continuous athletic flow, clear melodic development, strong individual elemental identities, Chris's warm deep male voice, and meaningful short musical contrasts. Preserve the original composition and its timing by default. Natural sound can become percussion, tonal resonance, a phrasing envelope, or spatial depth. Do not imitate the organic hand-drum language of HUMAN ROOTS simply because it worked for that album. ELEMENTS has its own instrumental identities.

The previously preferred direction was **Immersive**, especially the Tidal Force water experiment. Retain **Subtle** as a comparison, not the default final choice. No previously mixed audio has been located or verified in this handover. Do not claim that a prior local mix exists or has been reproduced until its file is located and audited.

Research archive: [ELEMENTS — Original Archive & Living Matter Experiments](https://app.notion.com/p/424ed2d6eb1281c39430dcb924f52097). Treat historical versions as immutable. The current album is still experimental, not release-approved.

## 2. Repository strategy: one studio, separate modules

Use a common **theMoon-follower-Studio** workspace with independently runnable audio and visual modules. This is a proposed structure, not a claim about the user's existing local repository.

```text
theMoon-follower-Studio/
  AGENTS.md
  README.md
  .gitignore
  engine/
    audio/                 # analysis, sound design, mixing, mastering, QA
    synthesis/             # future mathematical sound generation
    visual/                # reusable utilities only when justified
    rendering/             # audiovisual assembly, FFmpeg
  albums/
    ELEMENTS/
      AGENTS.md
      PROJECT.md
      ELEMENTS_CODEX_AUDIO_HANDOVER.md
      experiments.json
      originals/           # immutable selected ACE files
      samples/             # original licensed recordings, manifests
      mixing/              # per-track configuration and recipes
      experiments/         # append-only experiment reports
      exports/             # renders, stems, QA reports
    ENTANGLED/
      visual/              # existing V1 Three.js and V2 pure shader retained
      audio/
      exports/
    HUMAN_ROOTS/
    EMERGENCE/
  research/
  assets/
    sound-library/
    licenses/
```

### Non-destructive adoption

1. Inspect the current working directory, Git status, existing README/AGENTS files and existing ENTANGLED source tree. Report what is actually present. Never reset, clean, overwrite, delete, or move existing uncommitted work.
2. If ENTANGLED is already a functional Git repository, keep it intact. Start ELEMENTS as a sibling project, or use a dedicated `albums/ELEMENTS` directory only if a studio root already exists. An umbrella folder containing separate Git repositories is an acceptable initial state. Do not nest or flatten Git histories inadvertently.
3. Establish the audio module and a first working experiment before extracting shared utilities. Keep existing ENTANGLED V1 and V2 visual instructions and outputs intact. A later migration into a monorepo requires explicit user approval and an inventory/checksum-backed migration plan.
4. Use separate branches or repositories for independent work; keep audio dependencies separate from shader dependencies. Never require Node/Three.js merely to run audio mixing. Do not alter the visual build to add audio tools.
5. Commit source, configuration, manifests and compact reports; ignore large audio/video/cache outputs by default. Back up originals and licenses separately. Never commit credentials, signed ACE download URLs, or private tokens. Do not push to a remote or purchase services without approval.
6. Add scoped `AGENTS.md` instructions for audio and each album only if needed; preserve existing instructions. Root instructions should describe studio-wide immutability, provenance and naming, not override local visual workflows.

### Shared interface for future visual work

Audio analysis may emit versioned JSON: track ID, sample rate, duration, BPM estimate and confidence, beat timestamps in seconds, section markers with confidence/manual flags, RMS/energy and spectral-band envelopes with explicit hop size, normalization and units. Use the final approved audio timeline when driving shaders. No assumption that ACE target BPM equals measured BPM. ENTANGLED and EMERGENCE can consume these data without importing the audio engine into their shader code. Do not implement audiovisual rendering in the first milestone.

## 3. Track inventory and candidate source selection

These links are the Instrumental Identity candidates, not confirmed final A/B choices. BPM values are design targets. Original album and previous experiments remain in Notion. Obtain the user's chosen lossless source locally when available; otherwise request a lawful ACE export via the user's account. Song pages are not direct audio URLs. Never scrape protected audio or bypass account restrictions. Do not generate new ACE versions unless separately requested.

| ID | Track / candidate subtitle | Target BPM | Musical protagonist | Candidate A | Candidate B |
|---|---|---:|---|---|---|
| 01 | Gravity — Keys of the Earth | 132 | Low grand piano | https://acemusic.ai/song/yafxdq2j6r5t | https://acemusic.ai/song/wchxpn7dsv6s |
| 02 | Wildfire — Strings of Embers | 134 | Nylon guitar | https://acemusic.ai/song/y65kwdvbfr7u | https://acemusic.ai/song/t5q6q7mi8977 |
| 03 | Tidal Force — Bow and Tide | 128 | Cello / small strings | https://acemusic.ai/song/v2a2z9q7myr6 | https://acemusic.ai/song/gef3y7eveeg6 |
| 04 | Thunderborn — Skin of the Sky | 138 | Tuned timpani | https://acemusic.ai/song/d5zb5sd5x77j | https://acemusic.ai/song/65aajdgn9cib |
| 05 | Weightless — Air Without Wings | 134 | Alto flute | https://acemusic.ai/song/4heb3suasbxq | https://acemusic.ai/song/dc382vjegrt4 |
| 06 | Obsidian — Black Glass | 136 | Prepared electric zither | https://acemusic.ai/song/pwcqtk3cet2u | https://acemusic.ai/song/nm8mydet5tui |
| 07 | Aurora — Glass in Motion | 136 | Glass harmonica | https://acemusic.ai/song/7x49338s8qud | https://acemusic.ai/song/pm4kzin9a93s |
| 08a | Supernova — Crown of Light | 140 | French horn / brass | https://acemusic.ai/song/34uvwawfa2ky | https://acemusic.ai/song/5rdtvdjyfynu |
| 08b | Supernova — Solar Strings | 140 | Electric guitar | https://acemusic.ai/song/iqxmwc6nq8hi | https://acemusic.ai/song/xyccet4wgrad |

Supernova has two alternative musical directions; approve only one final track. Earlier pipe-organ version was not sufficiently powerful/bright according to user feedback. Do not assume which alternative is preferred. If the user's local file uses an older version, inspect and record it rather than replacing it silently.

## 4. Per-track sound-design recipes

All recipes are hypotheses for listening tests, not mandatory fixed settings. Adapt to the measured arrangement. Do not mask the hero instrument, vocal, kick, or bass.

| Track | Real source candidates / design | Musical transformation | Avoid |
|---|---|---|---|
| Gravity | Stone impacts, gravel shifting, resonant surface; synthesized pressure layer clearly labeled | Short low-mid impact accents answering falling piano; controlled resonances at phrase boundaries | Continuous sub rumble that masks bass or kick; claiming gravity has an audible natural recording |
| Wildfire | Dry wood-fire crackle, isolated ember pops, quiet flame hiss | Detect transients, slice and vary crackle offbeats; filtered hiss shapes phrase growth; leave some original timing | Constant harsh broadband hiss, repeated identical crackles, distracting fire bursts |
| Tidal Force | Sea surf, water flowing, isolated drops | Preserve surf ebb and flow as an envelope; selected drops become rhythmic accents; stereo depth behind cello | A static loud wave loop or over-literal sound effects; drowning vocals |
| Thunderborn | Distant thunder, rolling thunder, optional rain detail | Use low-level filtered swells around timpani phrases; selected transients as sparse rhythmic responses | Sudden loud lightning effects, infrasonic excess, masking timpani |
| Weightless | Wind through open space, airy gusts, soft breath-like recordings | Slow shaped air textures, high-passed gusts and subtle moving stereo; reserve flute space | Persistent harsh wind microphone noise or invented "zero-gravity" recordings |
| Obsidian | Licensed glass taps, stone chips, gravel, mineral contact sounds | Short resonant slices and optional tuned metallic/glass-like percussion; irregular details against fixed pulse | Dangerous-sounding shattering peaks, harsh transients or identifying ordinary glass as actual obsidian |
| Aurora | Glass resonance, recorded friction/ringing where available; synthesized beating harmonics as labeled design | Soft resonant overtones, pitch-aware blending with the hero instrument, slow evolving phase | Claiming auroras have an ordinary audible field recording; over-bright metallic noise |
| Supernova | Original synthesized expanding spectral textures, optional licensed resonances | Increasing harmonic density, radiant high-mid layers that answer the selected horn/guitar; energy without excess loudness | Fake space recordings, explosion clichés, replacing the lead with sound effects |

### Tidal Force — first pilot in detail

- Start with a 45–60 second representative excerpt selected after analysis, ideally containing both a melodic/vocal phrase and a transition.
- Use at least two distinct licensed sources if available: long surf and discrete droplets; flowing water optional. Keep a dry original for comparison.
- Make surf a slow evolving envelope over musical phrases, initially testing approximately 8 bars per swell at actual tempo. Do not time-stretch continuous ocean recordings until they sound artificial merely to hit a grid. Shape their gain instead.
- Extract droplet transient slices; test light quantization on selected offbeats with natural velocity and timing variation. Do not quantize every natural transient.
- High-pass surf to protect kick/sub, use broad subtractive EQ if it masks the lead, and gently attenuate during singing if reliable vocal timing is available. Keep surf stereo coherent in mono. Use equal-power crossfades for long textures; avoid audible loop seams.
- The Immersive version should feel like water is a participant in the arrangement, not a constant competing foreground layer. Preserve the original pulse, melody and voice. Compare at matched loudness before judging.

## 5. Source acquisition and rights

Search public libraries such as Wikimedia Commons, Freesound and other reputable sound archives. Search terms, not pre-approved assets: `ocean waves surf field recording`, `water pouring droplets`, `wood fire crackle`, `distant rolling thunder`, `howling wind`, `glass ticking`, `assorted gravel rocks`. Prior discussion mentioned a Freesound sound ID 740288 and Wikimedia wind/glass/gravel/water candidates; treat these as unverified leads, not approved downloads. Inspect the current source page and actual license before use.

Prefer CC0 or clearly documented public-domain recordings; CC BY may be used with complete attribution if compatible with intended monetized release. Do not use NC, ND, ambiguous, restricted, or unlicensed recordings. Exclude SA or custom-license sources unless their obligations have been reviewed and accepted for this particular release. Respect access controls and download terms. Do not buy samples, sign up for services, or accept license terms on the user's behalf without approval. Do not use commercial recordings taken from YouTube or streaming platforms. If no suitable real source is available, mark the dependency missing or use a separately labeled synthesized prototype, never pass it off as authentic recording.

For every sample preserve source URL, creator/title, license name and URL, attribution text, retrieval date, actual downloaded filename, SHA-256, duration/sample rate/channels, modifications, and intended use. Save license evidence locally where permitted. Produce album credits from this manifest. Check ACE music usage rights under the user's actual plan/terms before publication; this brief is not a license determination.

## 6. Implementation workflow

Use local Python with NumPy/SciPy, soundfile and optional librosa; FFmpeg/ffprobe for decode, export and loudness measurement. Use a virtual environment and pinned dependencies compatible with the actual system. Probe tools and installed versions first. Avoid unnecessary heavyweight models or cloud services. Optional source separation must be explicitly labeled as estimated stems, not original multitracks; do not require it for the pilot. Avoid sending private audio to outside services.

1. **Ingest:** Copy authorized source files without altering originals. Compute hashes; ffprobe codec, sample rate, channels, duration. Do not overwrite originals or convert an MP3 into a file falsely described as a lossless original. Decode once to float PCM for processing. Use the source rate or a documented working rate (48 kHz is a reasonable default for video), and resample only when needed.
2. **Analyze:** Estimate tempo and beat grid, flag half/double-tempo ambiguity, measure loudness, peaks, section energy, onset distribution and spectral bands. Listen to representative excerpts and allow manual beat offset/section corrections. Record the actual source duration. A BPM estimate is not a ground truth.
3. **Prepare samples:** Preserve raw files. Remove DC, trim and crossfade appropriately, reject clipping/unwanted speech and excessive microphone wind. Maintain provenance for every derivative. Build continuous ambience and transient layers separately. Use seeded variation and save the seed.
4. **Compose layer timing:** Use beat/phrase alignment, envelopes and controlled variation. Do not alter the original music arrangement, duration or tempo by default. Respect sparse contrast and WOW sections; do not assume they are exactly two bars or at a fixed timestamp. Mark manually if detection is uncertain.
5. **Mix:** Work in floating point with headroom. Start with layer gain, subtractive EQ and gentle dynamics; add stereo movement only where justified. Use soft ducking keyed by beat or music energy and optional reliable vocal regions; never claim vocal-aware detection is accurate without checking. Compare mono and stereo. Avoid excessive compression, phase cancellation or over-processing the full stereo music.
6. **Render:** Save processed environmental layers and an unmastered mix. Keep track of any original gain change. Full music and environmental layers are a layer-based mix, not true separated vocal/drum/bass stems. Nonlinear master processing means mastered output is not necessarily an exact linear stem sum.
7. **Master and compare:** Keep dynamic contrast. Match original/subtle/immersive audition copies to a common attainable integrated loudness without clipping; report measurements. Master final releases only after selected versions are approved. Starting target for release review: around -14 LUFS-I, <= -1 dBTP; not a mandatory platform requirement or a reason to squash dynamics. Match perceived album continuity rather than forcing every song to the same number. Measure true peak on encoded deliverables as well. Apply limiting only as needed, record gain reduction, use dither if reducing to 16-bit PCM.
8. **QA:** Test output duration, alignment, silence/dropouts, clipping, finite samples, sample-rate/channels, source integrity and sample provenance. Compare loudness and peak values; listen on headphones, speakers and during movement. No quality claims from metrics alone.

### Starting mix variants

Use the same source, time range, sample assets, musical arrangement and target audition loudness for a fair comparison. Initial environmental bus level can be roughly -24 to -18 dB relative to music bus RMS for Subtle, -18 to -10 dB for Immersive over active regions; these are starting ratios, not absolute fader presets, loudness standards, or guaranteed appropriate levels. Adjust by listening and masking analysis. Preserve dynamics between phrases. If the source is already loud, create headroom rather than clipping when adding a layer.

- **Original reference:** unchanged source preserved; separate level-matched comparison copy if needed.
- **Subtle:** natural sound primarily creates depth and occasional musical accents.
- **Immersive:** identifiable real sound participates in rhythm, phrasing and timbre; user-preferred direction to test first.
- **Experimental (optional):** more extensive sample-derived musical material, separately labeled; do not automatically replace the original arrangement.

## 7. Configuration and command-line contract

Proposed interface for Codex to implement, not existing working commands. Prefer a small reusable CLI and per-track JSON or YAML config. No GUI required for the first pilot. Avoid over-engineering a general DAW.

```bash
python -m studio_audio ingest --album ELEMENTS --track 03 --source /path/to/approved.wav
python -m studio_audio analyze --album ELEMENTS --track 03
python -m studio_audio render --album ELEMENTS --track 03 --variants subtle immersive --preview 60
python -m studio_audio qa --album ELEMENTS --track 03
```

Make paths relative to project configuration where practical. Provide `--dry-run`, clear missing-input errors, repeatable output naming, no-overwrite default, explicit new run ID, logs and reproducible seed. CLI names may change if implementation is simpler, but document actual runnable commands. Sample acquisition is separate from rendering and must use verified rights.

Example experiment record (all unknowns remain null until verified):

```json
{
  "schema_version": 1,
  "album": "ELEMENTS",
  "track_id": "03",
  "title": "Tidal Force",
  "experiment_id": "E03-immersive-001",
  "source_selection": null,
  "source_sha256": null,
  "target_bpm": 128,
  "measured_bpm": null,
  "beat_offset_seconds": null,
  "sample_manifest": "samples/manifest.json",
  "seed": 1729,
  "variants": ["original_reference", "subtle", "immersive"],
  "preview_start_seconds": null,
  "preview_duration_seconds": 60,
  "status": "awaiting_source_and_license_review",
  "outputs": [],
  "user_feedback": null
}
```

Store actual analysis, layer gains/EQ/ducking settings, software versions, git commit if applicable, input/output hashes and QA results in each run report. Append experiments; do not rewrite earlier conclusions. Separate approved mix selection from automated status.

## 8. Deliverables and naming

```text
albums/ELEMENTS/exports/03_tidal_force/E03-immersive-001/
  original_reference.wav       # derived comparison copy; original stays immutable
  subtle_mix.wav
  immersive_mix.wav
  subtle_preview.mp3
  immersive_preview.mp3
  layers/
    music_aligned.wav
    water_ambience.wav
    water_percussion.wav
    water_bus.wav
  analysis.json
  mix_config.json
  qa_report.json
  listening_notes.md
  credits.md
```

For pilot previews, files may be excerpt length and should be labeled accordingly; don't call them full mixes. Later deliver full-length stereo WAV (24-bit PCM, agreed sample rate), MP3 listening copies (high-quality VBR or 320 kbps), isolated processed environmental stems aligned from time zero to full track duration, unmastered mix and final master. Clearly label generated/synthesized layers. Preserve source and input manifest. No need to export true multitrack stems from a stereo source unless user explicitly requests separation. Final album timeline/chapter list only after exact final tracks and durations are approved; assemble continuous album with user-approved transitions, not automatic overlapping of unrelated songs.

## 9. Milestones and approval gates

**M0 — Inventory and safety:** Inspect existing ENTANGLED project, recommend safe workspace arrangement, identify local ACE source files and any old ELEMENTS mix artifacts, report dependency availability. Establish manifest and README; no destructive migration.

**M1 — Tidal Force proof of concept:** With approved source and licensed water samples, produce a 45–60 s A/B/C listening set (reference/subtle/immersive), water layers, recipe, audio analysis, source/rights manifest and QA. If inputs are missing, implement and smoke-test using original synthetic test signals labeled as test data; report missing files. Do not claim the actual musical pilot is complete. Do not mix all eight songs yet.

**M2 — Full Tidal Force:** After user feedback, extend chosen recipe across full track with custom section envelopes, retain alternate variant. Confirm transitions and workout feel.

**M3 — Contrast experiments:** Wildfire and Obsidian (or Weightless) to prove that reusable code supports different physical materials and musical roles without identical processing. Revise per-track recipes. Approval before batch production.

**M4 — Remaining tracks and mastering:** Confirm all source selections, including Supernova. Render and audition every track, preserve previous experiments, perform album-wide loudness and tonal continuity review. Prepare WAV/MP3, environmental layers, credits and chapter timeline. No automatic publication.

**M5 — Shared studio integration (optional):** Export stable feature JSON for ENTANGLED / EMERGENCE shader experiments. Refactor reusable tools only after successful pilots. Keep visual projects operational. Separate future mathematical synthesis experiments from ELEMENTS release pipeline.

## 10. Acceptance criteria

Technical gates: original checksums unchanged; no unauthorized or undocumented source in any export; no unintended time shift or duration change (within sample/frame tolerance, documented); no NaN/Inf or audible clipping, true-peak and integrated loudness measured; no accidental silence, discontinuities or loop clicks; exact source and configuration reproducibility; preview comparisons level-matched within about 0.5 LU where feasible; clear attribution and reproducible commands. For approved release target, verify measured encoded true peak and chosen loudness, not merely limiter settings.

Creative gates (user listening, not inferred automatically): element is recognizable but serves the music; lead instrument and Chris remain clear; bass/kick retains exercise drive; environment changes with musical phrasing; contrasts remain meaningful; no repetitive obvious sample loop; overall sound remains ELEMENTS, not a nature documentary or unrelated genre. Score 1–10 on Flow (25%), Originality (25%), Musicality (20%), Groove (15%) and Replayability (15%), consistent with Music Research Lab. Add unweighted notes on sonic integration, voice masking and artifact timestamps. Compare at similar playback loudness. User approves chosen mix and source version.

## 11. First Codex session prompt

> Read `ELEMENTS_CODEX_AUDIO_HANDOVER.md` and inspect the existing local repository before changing anything. Preserve the ENTANGLED Three.js and pure-shader versions, all Git history, local changes and original audio. Establish ELEMENTS as a separate audio project within a common studio workspace, or a sibling repository if migration is not safe. Do not reorganize the visual project without my approval.
>
> Implement Milestone M0 and M1 only. Build a small, reusable local Python/FFmpeg audio analysis and mixing pipeline. Locate my chosen Tidal Force source and any previous water-mix experiments. Use real rights-cleared water recordings only, with verified license records. If inputs or permissions are missing, report them and test the pipeline with clearly labeled synthetic fixtures. Produce 45–60 second level-matched original, Subtle and Immersive previews when actual inputs are available, plus water layers, analysis, mix configuration, QA, credits and runnable commands. Preserve the musical arrangement, kick, bass, hero instrument and voice. Make the water participate musically rather than merely adding background noise. Stop at the listening approval gate. Do not generate new ACE music, buy samples, upload audio, publish anything, or batch-render the other tracks.

## 12. Open decisions / limits

- Existing local ENTANGLED path, repository structure, operating system and installed dependencies are not known here. Codex must inspect rather than assume.
- No final A/B selections, actual source durations, sample licenses, or local prior mix files have been verified for this handover. The track links are candidate references from the research archive and prior project records.
- The user preferred immersive water treatment, but exact historical mix parameters are unavailable; reproduce the artistic intent, not an invented exact recipe.
- No audio has been processed, source downloaded, code executed for mixing, or local repository migrated by this document. The architecture and DSP starting parameters are proposals.
- Keep all previous versions and research notes. The next deliverable is a listening experiment, not a finished album.
