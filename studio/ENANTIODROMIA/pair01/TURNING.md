# ENANTIODROMIA · Turning 01

> Historical production record. Run commands from the album root `studio/ENANTIODROMIA/`. See the [completed album](../README.md) for current selections.

Full-length listening experiment on both confirmed local V4 B exports. Voice 01 and its source analysis are preserved. Only the two paired works are scored.

## Listening

Play Sky then Ground. The first turn takes four bars and the second takes two. Sky converges at 2:19–2:27 and 3:46–3:50, then admits a fragment of Ground. Ground opens at 1:18–1:25 and 3:32–3:36, then admits Sky. The shorter returns ask how much of the first gesture a listener can recall from a compressed cue. The four-note contour trades registers and changes order as it travels. The isolated All stems let you follow these lines without the original mix.

## Sound and provenance

The input hashes and clip boundaries are in returns.json. Reused isolated, machine-separated vocal candidates from Voice 01, including Sky 158.61–159.32 and Ground 17.68–18.84 seconds. Both have energy near middle C. The pitch labels and syllables remain tentative. Separation may retain instrumental traces. No new lyrics, cloned speech or regenerated ACE audio.

For each voice, 100 ms frames advance every 20 ms. Measure nine complex harmonic coefficients at multiples of 261.626 Hz, remove the fundamental phase from each harmonic and average. Nine copies of the resulting periodic waveform change timbre from one singer excerpt to the other. Their phases lock together in Sky and diverge in Ground. The opposite song's actual separated call arrives at the turn. The rest of the arrangement uses modal strikes, tuned noise and overlapped grains. A smoothed lead detector and local dynamics attenuate the added buses only. Source timing remains intact.

## Reproduce

Use the album Python environment, FFmpeg, original filenames, exports/analysis and exports/separation from VOICE01.md. For analysis alone run python3 -c 'from reprise import analyze; analyze()'. Use a fresh exports/turning01 destination. Run python3 turning.py Sky and python3 turning.py Ground. The two full WAV mixes are 48 kHz stereo float. The optional continuous listening copy joins Sky then Ground without overlap, encoded as 320 kbps AAC.

In turning.json arcs are fractional bars and diffuse fractions, phrases are bars, note-set IDs and strengths, calls are bars, source clip labels and strengths, and folds are start bar, end bar and strength. Timeline samples are absolute. Each stem contains the final performance envelope before overall linear gain. All is the sum of Resonance, Breath and Turns. Add All to the original 48 kHz decode and apply the reported gain for the mix.

| WAV | Seconds | Events | Added RMS relative to source | Linear gain in dB | LUFS-I | dBTP |
|---|---:|---:|---:|---:|---:|---:|
| Sky | 259.079 | 208 | −17.04 dB | −1.70 | −15.00 | −2.43 |
| Ground | 259.719 | 259 | −16.61 dB | −1.95 | −15.00 | −2.20 |

Verified source hashes, finite samples, frame counts and reconstruction. Maximum absolute error summing isolated stems below 3.1e−8. No limiter. Numeric QA only. Listen for masking, exposed model leakage and whether the faster second turn feels earned.
