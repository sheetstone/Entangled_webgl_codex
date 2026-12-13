# ENANTIODROMIA · 03 / 04 · The Infinite Room

Both A takes are working sources. Preserve all four local FLACs. The catalog records the original ACE IDs and SHA-256 hashes. No new ACE requests. This experiment reuses the album analysis and instrument modules and the sibling ELEMENTS FFmpeg helpers.

From this directory use Python 3.11+, NumPy, FFmpeg and ffprobe. The optional environment variables below identify the local Metal Python with mlx-audio-separator 0.1.20 and the cached mel-roformer-zfturbo-vocals-v1-mlx model. The separation step is required when the local vocal estimates are absent. Only the estimates of vocal activity control gain. No words or isolated voice clips are added.

```sh
python3 sources.py
"$MLX_PYTHON" separate.py "$MODEL_CACHE"
python3 map.py
python3 room.py
python3 verify.py
```

Use an empty exports/room01 for the render. windows.json gives the starting bar (zero-based) on the estimated 4/4 grid. The automatic contrast suggestion in exports/analysis is superseded by the chosen sample in each timeline. All sample indices other than start_sample are relative to the preview, with transfer offsets relative to the parent event. Event seconds are absolute song times. The 20 ms mask precedes beat ducking and boundary fades.

Each gesture excites four damped modal bodies. At each hop two neighbors receive a fraction of the amplitude. Seven generations and a time cutoff bound the network. As alpha rises, delays shorten, attacks soften and resonances last longer. The same pitches drive the narrow-band noise response. Wind reverses the envelope and stereo placement while retaining forward playback. Gesture 11 briefly recalls the opposite state.

Original has comparison gain only. Integrated and Transformed use the same performance at −19 and −13 dB RMS relative to the original, before loudness matching. Room and Air sum to Solo at the Transformed level. No compression or limiting. Chords, meter and vocal presence are estimates.

## Room 01 · listening notes

| Working source | Start (s) | Estimated BPM | Low-band coherence | Source LUFS-I | Air relative to Room, consecutive 20 s blocks |
|---|---:|---:|---:|---:|---|
| Thunder A | 75.216 | 128.00 | 0.246 | −13.74 | −22.23 / −9.40 / +1.14 dB |
| Wind A | 120.818 | 127.34 | 0.383 | −13.29 | +1.63 / −6.83 / −21.89 dB |

Each preview decoded to 2,880,000 stereo frames at 48 kHz and measured −17.00 LUFS-I. Highest true peak −5.15 dBTP. Original reconstruction, wet stem sums and all four source hashes passed. The solo files are at arrangement gain. Compare the first and last 20 seconds and listen for the single reversal near 38 s. Numerical checks only. No additional ACE generation or full-length processing of the mixes.

[Full A arrangements and listening map](FULL.md)
