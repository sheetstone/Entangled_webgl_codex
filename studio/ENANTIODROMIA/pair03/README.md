# ENANTIODROMIA · The Glass Between Us

05 坎 · A Finger of Water / 06 离 · The Breath I Left

A child turns the garden upside down through a glass. A bubble remains after the glass is emptied. The second song gives the glassblower's side of the story. The English words and sound directions in SONGBOOK.md document what was requested, not a verified transcript.

## Takes

Both original compositions were submitted once to ACE Music v1. Take letters denote return order. All four original FLACs remain under originals/. No re-generation, voice clones, outside samples or uploads. The candidates.json catalog records IDs, SHA-256 and signal measurements. Selection was based on tempo stability, pitch profile and dynamics. The comparison was numerical, not a subjective audition.

- Water [A selected](https://acemusic.ai/song/jarhv25769jc) · [B](https://acemusic.ai/song/s3r5wppvmghe). A has a steady 127 BPM low pulse with D, F, C, A and G prominent. Its reduced middle and outro leave room for the question.
- Fire [A](https://acemusic.ai/song/pen6pku4sm7v) · [B selected](https://acemusic.ai/song/pgpe6uvdpd2f). B has a more consistent 131 BPM pulse after the introduction, a common D, A and G color and a strong final rise. Neither track is time-stretched. Absolute key and bar numbering are provisional.

## Sound design

The same D4 signature is rendered at the start and close of both songs. The seven voices in Bubble focus and scatter through phase modulation while their pitch bends D to A in Water and A to D in Fire. This is an artistic glissando, not a literal glass simulation. Rim uses a detuned mode pair, inharmonic modes, friction and short-short-long-long cells. Radiance sends seven replies to different stereo positions and excites the album noise organ. Heat shortens attacks and transfers energy to upper modes. Vowels uses short separated estimates near D3, D4 and A3 from both local recordings. No new words were synthesized. Some residual instrumental tone may remain.

The 20 ms lead mask and kick envelope act only on new parts. full02 reduces opening instrument gain and raises the vocal returns by 2 dB relative to the first working pass. Both final arrangements calibrate the added bus to −13 dB RMS relative to the complete source. Only linear gain follows summation. Full timelines include sample positions, note frequencies, transformation controls, grain sources and ray offsets relative to their parent event. The album uses [The Hollow](abstract/README.md). [The Glass Between Us](visual/README.md) remains a separate narrative study.

## Rebuild

Run in pair03 with the local originals named in candidates.json, Python 3.13, NumPy, FFmpeg and ffprobe. The album's existing instruments and ELEMENTS audio helpers are required. Use fresh export directories. The optional analysis of alternate versions does not change selection.json. For separation use the existing MLX environment with mlx-audio-separator 0.1.20 and its cached mel-roformer-zfturbo-vocals-v1-mlx model.

```sh
python3 sources.py survey
python3 sources.py Water
python3 sources.py Fire
"$MLX_PYTHON" separate.py "$MODEL_CACHE"
python3 listen.py
python3 full.py Water
python3 full.py Fire
python3 master.py Water
python3 master.py Fire
python3 master.py pair
python3 release.py
```

The 48 kHz stereo float WAVs in exports/full02 are the processing masters. The four new stems sum to Solo at pre-master level. Mix Solo with its untouched decoded source and apply the linear gain in master_report.json. The AAC is a continuous listening copy, Water then Fire, with no added interval. The ZIP holds two tagged 24-bit FLACs.
