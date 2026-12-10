# theMoon follower Studio · ELEMENTS

M0 and M1 listening pilot. This is an independent Python and FFmpeg module alongside the visual code in the current workspace. It has its own dependencies, input paths and output folders. ENTANGLED remains in its existing repository with its V1 snapshot, V2 shader experiments, original assets and pre-existing working tree edits.

## Inventory

The local workspace, Downloads, Music, Desktop, Documents, Movies and the local iCloud Drive path were searched for known titles, candidate IDs and mix names. No identifiable Tidal Force export or prior water mix surfaced. The similarly named Weightless file in the elsewherе archive was not identified as an ELEMENTS source.

The [Notion research archive](https://app.notion.com/p/424ed2d6eb1281c39430dcb924f52097) documents Original A/B and the Breathing Ocean ACE prompt experiments. Its notes distinguish prompt experiments from DAW mixes with real water. The handover also lists the Bow and Tide candidates. Source choice remains open.

## Run the listening pilot

Requires Python 3.13, FFmpeg and ffprobe on PATH. Install the pinned environment from this directory.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python pilot.py --fixture --take fixture-02
```

The fixture uses synthetic music and the two verified real water recordings. Once the chosen music export is available, put a copy in `originals/` or point directly to the file. Supply a representative start time and a checked beat grid. The example timings below are placeholders.

```sh
.venv/bin/python pilot.py --music 'originals/Tidal Force.wav' \
  --start 60 --bpm 128 --beat-offset 0 --take tidal-force-01
```

The phrase downbeat offset is relative to the excerpt start. 128 BPM is the handover target, so check the actual tempo and phrase alignment in the DAW before rendering. The reference uses the same 48 seconds and boundary fades as both mixes. The music bus receives a uniform audition gain only. Filtered surf builds over 32 beats and pulls back with a smoothed broadband music envelope. Short droplet slices answer on selected offbeats with seeded timing, pan and velocity. Compare the two water levels at a common integrated loudness. The pipeline writes float WAV audition copies, individual water layers, unmastered mixes and a report with parameters, hashes, event timings and measured loudness and peaks. Every take uses a new folder.

## Sources and listening gate

The sample manifest records the original bytes, source pages, dated license evidence, attribution and transformations. The surf is attributed to Luftrum under CC BY 3.0 and the droplet recording was dedicated to the public domain by hugh. If the local files are missing, download the manifest URLs into `samples/` under the listed filenames. The renderer checks SHA-256 before use.

The actual listening gate requires one chosen Tidal Force export. Compare vocal intelligibility, lead melody, kick and bass on headphones and speakers. Note where surf complements a transition and where droplets compete with the groove. Score Flow, Originality, Musicality, Groove and Replayability as described in the handover.

## Full-length Immersive mixes

The seven tracks following the approved Tidal Force pilot use the same intact music bed with a separately rendered element layer. Render with `python3 render_album.py`, or select a track with `--track`. Use `--take` to start a new set. Existing completed tracks in the selected folder are skipped.

The album recipes use gravel impacts for Gravity, campfire transients for Wildfire, muted thunder swells for Thunderborn, filtered wind for Weightless, short echoed stone taps for Obsidian, forward and reversed glass-like ticks for Aurora, and expanding bands of synthesized noise for Supernova. The glass-like tick source is a CC0 sound effect, and Supernova's layer is generated locally. Obsidian uses ordinary stone as its sound source.

The original track timing is preserved. Bass-onset phase provides an estimated beat grid for the added layers. Broad music-level ducking applies only to those layers. Each export is a stereo 48 kHz float WAV with a fixed master gain for peak headroom. Per-track reports record the measurements, slice placements, source hashes, recipe parameters and credits. See `album-sources.json` for full source provenance.

## Visual studies and release assets

The Tidal Force shader studies are in `visual/`. For a local interactive preview, run `python3 -m http.server 4184 --bind 127.0.0.1 --directory visual` from this album folder, then open `http://127.0.0.1:4184/` for Wave and Sun or add `?breaker` for Breaking Tide.

From the studio repository root, `npm run tidal:preview -- --breaker` exports the Breaking Tide study. Run the command without the option for Wave and Sun. The exporter takes the approved mix and its render report from the album's local exports folder. The static and rotating YouTube release editions also use local media in `exports/`.
