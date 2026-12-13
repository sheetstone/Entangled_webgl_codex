# ENANTIODROMIA · pair 01

> Historical production record. Run commands from the album root `studio/ENANTIODROMIA/`. See the [completed album](../README.md) for current selections.

The album-local handover is the creative specification. Independent studies need Python 3.11+, NumPy, FFmpeg and ffprobe on PATH, and the existing sibling ELEMENTS code and recipe. Tested with Python 3.13.4, NumPy 2.4.6 and FFmpeg 9.0.2. No browser or network required.

Run from this folder. Every render needs a new label. The program refuses to overwrite an existing output directory.

```sh
mkdir -p originals exports
python3 pair.py --label pair_studies
python3 -m unittest -v
python3 pair.py --pair --label pair01
```

The first command after setup makes only the two synthesized scores, stems, dry/wet examples, settings, timelines and measurements. Tests use disposable metronomes. The final command requires both local songs. It creates six 60 s comparisons, two decoded raw excerpts, analysis JSON, stems and wet buses. No ACE generation or source writes. All audio is stereo 48 kHz float WAV.

## Input contract

Use the following names in originals/. WAV, MP3, FLAC, AIFF and M4A are supported. Supply only one extension per basename. A is provisional. To select B change the track's take in settings.json and use the corresponding B filename. The ACE IDs are handover associations based on the supplied names. Confirm the takes manually. V3 is reserved for reference only.

| Song | A | B |
|---|---|---|
| The Open Sky | Sky_V4_A.wav | Sky_V4_B.wav |
| The Ground Beneath | Ground_V4_A.wav | Ground_V4_B.wav |

Optional isolated vocal stems must share the recording's time origin. Append _vocals before the extension and set vowel_seconds to [start, end] in absolute seconds for a manually verified sustained vowel, at least 160 ms long. No whole-mix grains. No automatic lyric alignment. Check tuning and artifacts before accepting any vocal return. Without this selection, only the two instrumental voices enter the song mixes.

## Listening workflow

1. Check measured low-frequency onset phase, phase drift in eight-second blocks, tentative bar grid, chroma and local chord estimates. The tempo search is restricted to ±9 BPM of the prompt. Weak periodicity stops automatic scoring. A strong alternative subdivision can fool it. Bars assume 4/4. Use downbeat_seconds to set the first downbeat and start to override automatic window selection, then rerun under a new label.
2. Center energy in 600–3200 Hz suggests phrase contrast and gaps. It includes instruments. Verify lyric timing, breath and transitions by ear. Automatic harmony favors locally prominent pitch classes within four semitones of each motif tone. Inspect those choices and check the recurring motif against the singer.
3. Compare the three versions blind. Original receives only the reported linear gain. Integrated uses quieter noise responses. Transformed brings forward the changing resonance, noise bandwidth and any selected vowel. Both duck only the new parts near beats. Reconstruct each mix by adding the corresponding wet stem to the raw excerpt before applying comparison gain. No master compressor or limiter.
4. For future GLSL playback interpolate controls by seconds and trigger events by sample. Alpha is authored, independent of measured features. Durations and decay constants use seconds, frequencies use Hz. Events store the random seed, envelope family, gain and instrument parameters. Raw stem levels precede wet-bus scaling. See pair.py for envelope and mix equations.

Keep local media and exports out of Git. See LISTENING_REPORT.md for actual pilot status and listening questions.

## V4 B listening pilot

See [Voice 01](VOICE01.md) for the selected B recordings, real vocal returns, listening map and reproduction commands. This supersedes the provisional input workflow above.
