# Voice 01 · V4 B pair

> Historical production record. Run commands from the album root `studio/ENANTIODROMIA/`. See the [completed album](../README.md) for current selections.

Supersedes the source status in the standalone study report. Both Hong Zhang MP3s carry ACE Music V4 B IDs in their comment tags, matching the B IDs in settings.json. Source filenames use the original title followed by “ — ENANTIODROMIA V4 Voice as Matter.mp3”. Full hashes and sample selections are in returns.json. Local MLX Mel-RoFormer separation at 44.1 kHz (PCM16 input), converted to 48 kHz float stereo. Original mixes decoded directly to 48 kHz, independent of separation. No new ACE performances.

| Recording | Seconds | Full LUFS-I / dBTP | BPM | Preview source interval |
|---|---:|---:|---:|---|
| Sky B | 259.079 | −13.44 / −2.08 | 123.72 | 150.847–210.847 |
| Ground B | 259.719 | −13.17 / −0.52 | 127.00 | 151.326–211.326 |

Sky bass onset coherence 0.252. Ground bass was ambiguous with a 95.26 BPM component. Treble transients support 127 and 254, so the 127 grid uses 0.145 s as estimated first bar. Meter and bar phase are provisional. Key estimates of B-flat major and C minor are weak, especially Sky. Local pitch-class weights guide individual notes. Window analysis, tentative chords, beat phase drift, short-term loudness and 100 ms separated activity are in exports/voice01/*_analysis.json. No automatic lyric certification.

## Listening map

- Sky. Try 0:11–0:22 and 0:33–0:38 for the short and long replies. Excerpts at source 157.88–159.45 and 159.68–160.36 have rising then sustained notes near C4 and D4. A thin high call at 193.48–196.55 may include a lead instrument and appears once at reduced strength.
- Ground. Compare 0:08 with 0:53 for the return of the opening sound at 17.26–19.95. A second sustained sound at 15.27–17.38 has very weak upper partials. Both are centered around C4. The exposed lead section around 0:21–0:35 has no new vocal calls.
- Clip names Ah, Oh, Mm and Hmm are inferred from placement and harmonics. They are listening candidates. No phonetic verification or subjective audition. Model leakage and truncated syllables remain possible. Compare clips against the intended phrases before approving. No voice crossed between songs.

Each phrase retains its original pitch and timing. At 54% of its duration a Hann-grain tail enters, optionally emphasizing partials 2–7 if strong enough. Sky shifts toward the tail, Ground toward direct voice. A smoothed detector reduces added parts around existing vocals. Integrated favors the direct call. Transformed raises instrumental RMS by 7 dB and the tail multiplier from 0.32 to 1. The wet files include all additions before comparison gain. No master limiting.

All six decoded 60-second previews measured −17.00 LUFS-I. True peaks in Original / Integrated / Transformed order were −6.33 / −6.05 / −4.76 dBTP for Sky and −4.75 / −4.73 / −4.86 for Ground. No silent seconds. Stereo correlations 0.816–0.924. Verified both source hashes, raw excerpt equality and reconstruction of every version from the aligned wet bus and comparison gain. All twelve stems decoded with finite samples and sub-unity peaks.

## Reproduction

Use the album working directory. Install dependencies as in README. For separation use the existing Metal environment with mlx-audio-separator 0.1.20 and the local mel-roformer-zfturbo-vocals-v1-mlx cache. Keep the original filenames. Start with an unused exports/voice01 directory name (the program creates it). Existing separation files are reused, so use a fresh export tree for different takes.

```sh
mkdir -p exports
"$MLX_PYTHON" extract.py "$MODEL_CACHE"
python3 reprise.py --analyze
python3 verify_returns.py
```

The legacy pair.py --pair mode is separate. returns.json clip arrays are source start, end, grain start, grain end in seconds and nominal frequency in Hz. Entries are relative beats, clip label and velocity. See timeline files for sample positions and control curves. No full-length mix or visual work.
