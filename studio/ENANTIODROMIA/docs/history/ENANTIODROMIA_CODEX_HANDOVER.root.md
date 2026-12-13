# ENANTIODROMIA — Computational Sound Sculpting
## Codex production handover | Creative Freedom 11.3 — Voice as Matter

Artist: theMoon follower. Working subtitle: The Harmony of Opposites.
Status: Qian/Kun pilot approved in listening; final source variants not yet specified. User reports the new ACE songs are very good. Do not infer that all eight album tracks are approved or that any DSP work has already been implemented.

## 1. Artistic mission

One origin. Opposite expressions. Sound has no permanent form.

The first two creative rounds were too abstract; traditional Chinese plucked and reed/flute-like timbres did not suit the desired artistic character. V3 Fluid Matter (Creative Freedom 11.2) solved the sonic-identity problem in the creator's listening: mysterious, sophisticated, organic yet unfamiliar, recalling the artistic appeal of HUMAN ROOTS without copying its instruments. V4 Voice as Matter (11.3) extends this identity into sparse experimental poetry and evolving vocal forms. Preserve the successful music. Do not turn it into conventional verse/chorus EDM, cinematic Chinese music, industrial noise or a showcase of effects.

The trigram pair is an artistic mapping, not a claim about scientific equivalence or traditional composition rules. Sky and earth are perceptual anchors, not the entirety of the philosophy. Qian: creative expansion, matter into field, language into vibration. Kun: receptivity and embodiment, field into matter, vibration into language. The listener should hear the transformation without needing a theoretical explanation.

## 2. Source inventory

ACE Music v1, freely composed, target 260 seconds per track. BPM values are prompt targets, not measured tempo. A/B final selection is pending; preserve every candidate. V3 and V4 are independent compositions, not interchangeable stems.

| Version | Track | BPM | A | B |
|---|---|---:|---|---|
| V3 Fluid Matter | The Open Sky | 125 | https://acemusic.ai/song/ar4ui6vqrv98 | https://acemusic.ai/song/nm8pkeannii7 |
| V3 Fluid Matter | The Ground Beneath | 123 | https://acemusic.ai/song/rgbk7zytgcgv | https://acemusic.ai/song/t736jistsuqv |
| V4 Voice as Matter | The Open Sky | 125 | https://acemusic.ai/song/qfa9havbvpub | https://acemusic.ai/song/cbxs8k4fgemq |
| V4 Voice as Matter | The Ground Beneath | 123 | https://acemusic.ai/song/5n9izdj7hv24 | https://acemusic.ai/song/9ruftez6xzd6 |

V4 IDs: Sky A so_9ad49c46bc2c4a238beb6d71; Sky B so_a7034f84c03446e09522d841; Ground A so_b0e21c5813044777b18d1b6d; Ground B so_b471776926a24c4a9ec44e9b. V3 IDs: so_ac736967fa2f4d76a8f22c7b, so_7b8c5d503b2e4eaf930bee3b, so_1cb669fe973d46ec926e7104, so_f190d410defc400b99b99b21.

Research archive: https://app.notion.com/p/433ed2d6eb12814bb6a8c1b0adbb1fcb . At handover readback the archive contained V1/V2; this document supplies subsequent V3/V4 developments. Do not treat old On Hold status as overriding the approved pilot.

## 3. Musical identity and vocal material

Shared palette: Yaybahar-inspired bowed-string/spring/membrane resonances; Ondes Martenot-inspired expressive electronic glides; tuned pink-noise resonators, granular clouds, prepared percussion, rounded sine sub, firm four-on-floor kick, warm slightly raspy solo male baritone (Chris). No guqin, sheng, flute, generic Asian folk timbres, horror drones, abrasive noise, rap, choir, festival drops or prolonged beatless breakdowns. The names describe sonic intentions, not verified instruments in the ACE output. Keep beautiful memorable melodic ideas, syncopated interaction and continuous movement. The four-note short-short-long-long seed is a prompt intention; measure whether it exists rather than asserting that it does.

V4 uses roughly 60% instrumental as a target, not a verified proportion. Words and instruments complete each other's phrases; the singer is a source of material, not a layer that must occupy every section. Preserve intelligibility of key phrases and actual performance timing.

### Qian — The Open Sky (V4 lyric material, in order)

    The hand leaves the string
    The sound travels on
    Beyond the place
    Where it began

    A point becomes a line
    A line begins to bend
    The shape I thought was mine
    Extends beyond my hands

    Give it room
    Give it room to move

    Form / Pulse / Breath / Space
    Ah... / Oh... / Ah...

    Somewhere
    A surface begins to sing

### Kun — The Ground Beneath (V4 lyric material, in order)

    Mm... / Oh...
    Space / Breath / Pulse / Form

    Somewhere
    A surface begins to sing
    A tremor
    A hollow
    A skin

    The membrane bends
    Beneath no hand
    A distant note
    Has found a body

    Give it form
    Give it somewhere to grow

    What had no weight
    Now moves within me
    What had no name
    Has found a place

    I give the motion
    Somewhere to stay
    The hand leaves the string

The last phrase of Kun returns to the opening of Qian; the closing image of Qian reappears in Kun. Verify actual sung text and locate timestamps manually or by assisted alignment; do not assume every requested word was rendered. Never synthesize replacement lyrics without approval.

## 4. Studio integration and safeguards

Inspect existing repository, AGENTS.md, README, dependencies, audio processing, synthesis, feature analysis and native WebGL2 renderer. Reuse the existing studio rather than building a parallel framework. Proposed paths below are adaptable, not claims about the actual repository. Preserve completed ELEMENTS, ENTANGLED, HUMAN ROOTS and EMERGENCE assets and outputs. Avoid broad refactors. Record git status; don't discard user changes. No paid generation, uploads, publication or destructive operations. Use authorized local audio only; if source files absent, report exact needed filenames and provide independent synthesis demos instead. Do not download through unofficial scraping. Keep originals read-only and hash them.

    albums/ENANTIODROMIA/
      originals/       # immutable ACE files
      analysis/        # beat/key/phrase maps, source manifest
      experiments/pair01/
      stems/           # newly synthesized layers and authorized extracted vocal material
      timelines/       # versioned shared event data
      visual/          # later native shader experiments
      exports/
      README.md
    engine/synthesis/  # reusable modules, adapted to existing architecture
      physical_modeling/
      resonant_noise/
      granular/
      vocal_transformation/

## 5. M0 — Inventory and listening map

Identify candidate sources by filename, metadata and creator selection. If no selection, label provisional V4 A previews explicitly and keep both variants; never claim a master is selected. Analyze measured duration, sample rate, channels, peak/true peak, integrated and short-term loudness, beat grid and downbeats, tempo drift, likely key/chords and vocal activity. Flag low-confidence detections. Confirm note choices against actual harmony; never tune by prompt BPM alone. Map instrumental windows and the actual shared words, vowels and breaths. Save source manifest (hash, ACE ID, variant, path, measured properties), beat and phrase maps, and a short listening report. Choose a musical 60-second window per track with at least one clear voice/texture transition and enough instrumental room. Windows can differ; compare the same exact window across treatments of each track. Record boundaries and pre-roll. Also provide isolated instrument demonstrations.

## 6. M1 — Build three small reusable instruments

Start with one simple working implementation each, not a large plugin suite. Deterministic offline DSP using existing stack or Python/NumPy/SciPy if appropriate; sample rate match source or use a documented common 48 kHz processing format; float32/64 internal processing. Seed RNG and save settings. Oversample nonlinear stages where necessary; smooth modulation, bound feedback, guard against NaN/Inf, aliasing and DC. No hard clipping. These are inspired physical models, not exact simulations of historical instruments.

### Resonant Organism (P0)

Excite a modal bank with short impulses, band-limited noise or a bowed-like envelope. Each mode follows m*x'' + c*x' + k*x = F(t); implement stable damped resonators or decaying sinusoids, with bounded optional coupling/delay feedback. Tune prominent modes to detected harmonic notes; include quieter inharmonic partials for spring/membrane color. Vary damping, excitation, decay and mode weights. Start with 6–12 modes, 80–350 ms percussive decays and optional 0.5–2 s resonant tails; audition and adjust. Use a short-short-long-long rhythmic seed, explicitly realize one common four-note motif adapted to each track's harmony (relative intervals, not necessarily same absolute pitches). Qian expands into longer, wider, lighter resonance; Kun condenses into shorter lower resonant pulses. Keep the existing kick and bass clear.

### Noise Organ (P0)

Generate reproducible pink or band-limited noise; parallel stable band-pass resonators at chord/partial frequencies. y = sum(a_i * H_i(noise)). Smooth gains and Q; narrow bands give pitched resonance, broader bands become diffuse texture. Start with modest Q around 3–20, adjust by listening and stability; wider texture can use an additional separately filtered noise bed. Maintain level as bandwidth changes; avoid shrill peaks, unpitched hiss and static wash. Qian gradually broadens and disperses; Kun narrows and resolves into recognizable harmonic pitches. Use sparse accents that interact with existing music, not another continuous pad.

### Fluid Voice (P0 limited prototype)

If clean authorized stems exist, use them. Otherwise assess locally available vocal separation only if it fits the existing environment; note bleed and artifacts. Never treat an entire mix as a clean voice; if separation is unusable, demonstrate with an independently synthesized vowel/resonator instead and mark real-voice experiment blocked. Do not clone the singer or fabricate new words. Extract real vowels/words where available, preserve source attribution and timestamp. Windowed overlap-add grains (suggest 40–120 ms, tapered windows, bounded density and pitch jitter); ensure normalization, smooth envelopes and transient protection. Qian expands from intelligible word to vowel/granular cloud; Kun condenses from cloud into an existing recognizable phrase using staged crossfade with the original excerpt, not a claim that random grains reconstruct language exactly. Leave dry key lines audible. Do not introduce unintelligible stutter as a gimmick.

P1 after pilot: consonant/breath percussion, spectral freeze/morph, coupled oscillators, longer phrase resynthesis. Avoid implementing every technique in M1.

## 7. M2 — Pair integration and shared transformation timeline

A single normalized macro parameter alpha represents diffuse/field character, with 0 = condensed matter and 1 = diffuse field. Qian follows 0→1; Kun 1→0, with expressive local deviations and smooth phrase-aligned transitions. This is an artistic control, not a physical law. Map it to resonator damping, bandwidth, grain spread, stereo width, envelope duration, register and density; do not force every parameter to change monotonically. Calibrate perceptual effect. Use gain-compensated crossfades when appropriate; preserve independent rhythmic pulse. Never simply reverse the entire recording.

Create shared event/timeline JSON with schema_version, source_id/hash, sample_rate, absolute time in seconds, measured beat/bar, alpha, grain density/spread, resonator frequencies/Q/decay, voice intelligibility target, motif event IDs, amplitude envelope, random seed and mapping definitions. Keep measured audio features separate from authored controls. Store actual DSP control data, not fictional values inferred from ACE. Use the same motif and one recognizable source voice fragment across the pair where feasible (e.g. 'Form', 'Space', or 'A surface begins to sing'); respect source tempo and tuning, use bounded time-stretch and pitch correction only if musically justified. If the phrase is absent or separation poor, use shared synthesized motif instead and report limitation. Never sacrifice melodic quality for theoretical symmetry.

## 8. First deliverables and listening gate

For each track export aligned 60-second Original / Integrated / Transformed variants. Original = untouched source excerpt with only transparent comparison gain if required; retain raw excerpt too. Integrated = subtle Resonant Organism + Noise Organ accents, carefully arranged in gaps. Transformed = same foundation plus more audible opposite-state evolution, optional clean Fluid Voice cross-track memory. Do not pile on effects continuously. Produce wet-only layers separately, plus settings and timeline; use actual source audio as bed without destructive editing. In addition make short isolated dry/wet instrument demo files. Do not render full album yet.

Mix with headroom; check masking of vocal, kick and bass, high-frequency fatigue, phase/mono compatibility, clicks, pumping, silence, clipping and true peak. Sidechain/duck or EQ added layers as needed; avoid compressing original just to fit additions. Match integrated loudness across the three excerpts within about 0.3–0.5 LU when feasible, using a common achievable level with sufficient true-peak headroom (suggest <= -1 dBTP; lower common gain rather than heavy limiting). Report measured LUFS and dBTP using available reliable measurement; label estimates. Keep WAV lossless, preferably 24-bit PCM or float intermediate; MP3 listening copies optional. Verify actual output file duration and decodeability.

    experiments/pair01/
      Sky_Original.wav
      Sky_Integrated.wav
      Sky_Transformed.wav
      Ground_Original.wav
      Ground_Integrated.wav
      Ground_Transformed.wav
      stems/  # individually generated layers, with time alignment
      demos/  # isolated synth examples
      manifest.json
      timeline_qian.json
      timeline_kun.json
      settings.json
      LISTENING_REPORT.md

Include reproducible run command, dependencies, tests and measured metrics; document changes and blockers honestly. Audition musical fit if local listening possible; do not claim subjective listening if only numeric analysis was performed. Owner approves before M3. Listening questions: does it still possess the V3 artistic charm? Can we hear expansion vs condensation without reading the title? Does cross-track memory sound natural? Is the new layer a real musical contribution? Is the beat and voice still clear? Does the effect warrant retention on repeat listening? Prefer Original if neither modification improves it.

## 9. Later milestones (not authorized in initial run)

M3: after feedback, refine one winning technique and apply to full approved Qian/Kun masters, including an optional boundary/cyclic transition; preserve originals, no assumed crossfade. M4: native WebGL2/GLSL mathematical ink and fluid fields; alpha and actual events drive dispersion/condensation, not just amplitude-reactive particles. Black, bone white, silver gray, pale cyan, sparse vermilion. Trigram lines may act as initial conditions, not mandatory literal overlays. No Three.js. Produce seed contact sheets and short previews before full render. M5: only after creator approves the pair, plan remaining pairs: Thunder/Wind (impulse/continuous propagation), Water/Fire (circulation/radiation), Mountain/Lake (stable structure/exchange). These are proposals, not finalized songs. Keep shared sonic DNA; do not regenerate ACE tracks or write the entire album unasked. M6: album assembly, verified chapters, release kit and provenance.

## 10. Longer-term research archive

Resonant Matter (experimental acoustic resonance), Order from Noise (pitched organization of noise), Metamorphic Instruments (continuous transformation) are separate future research directions. Build reusable tested instruments incrementally. The current pilot combines these, not three new album commitments. Vocal Transformation Lab extends the instrument lab, but avoid premature framework development. The goal is musical beauty, movement and transformation — not technical complexity for its own sake.

## First Codex instruction

Read this handover and existing project instructions. Inspect the studio and local source inventory first. Implement M0 and a minimal M1/M2 pair preview only, as a bounded non-destructive experiment. Use selected V4 sources if identifiable; otherwise use explicitly provisional local candidates or report missing assets and render standalone demos. Preserve existing projects. Deliver six aligned loudness-matched audio previews, independently generated stems, isolated instrument demos, reproducible code/configuration, measured analysis and shared transformation timelines. No full-album rendering, new ACE generation, publication, or unrelated refactor. Report actual results and blockers and stop for creative review.
