# One Blue Stone · 艮兑

07 One Stone Higher and 08 How Far a Stone Can Dance. In one song a family carries stones up to a cairn. In the next, a child borrows the top stone to skim it across the lake. The last lyric request returns to The Open Sky. See SONGBOOK.md for the submitted English text, not a verified transcript.

ACE Music v1, one request per song, two outputs each. requests.json preserves exact inputs. candidates.json contains the four ACE page links, IDs, lossless source digests and numerical surveys. A/B refers to the local candidate catalog. Match by ID and digest when comparing service responses. The original FLACs stay local. No third-party samples.

Both B takes selected from signal measurements. Mountain B has a particularly coherent low onset grid (0.454 versus 0.324 for A). Lake B has a distinct energy valley around 180–210 seconds and stronger shared D and F pitch classes with Mountain. Lake A ends at much higher energy. Estimated tempi are 129.34 and 128.06 BPM. A few sparse passages have weak or ambiguous beat phase, particularly Lake near 190 seconds. No tempo stretching or hard alignment between recordings.

## Arrangement

- Stone models a gently detuned doublet with inharmonic modes and a noise attack. On the ridge four notes draw closer in time as openness rises. Both songs share a D4 excitation before masking.
- Skips plays five impulses. Their spacings are 1.5, 1, 0.75 and 0.5 beats on the lake and reversed on the ridge. Stereo width grows with openness.
- Vowels uses seven 400 ms fragments of the two local MLX vocal estimates. The strongest spectral peak is a pitch proxy. Grains are transposed up to three semitones toward local chroma. Possible instrumental bleed and consonants remain.
- Horizon uses the album noise organ. Four long overlapping chords replace the sharp contacts through the quieter lake passage.
- The score uses approximate bar numbers starting at zero. The time series, event samples, original SHA-256 and 20 ms gain mask are in each timeline. The original stereo performance stays intact. Only the new layers duck around vocal activity and kick pulses. Combined stem RMS is 13 dB below the source before mastering. A single linear gain per track matches loudness with true peak headroom.

## Rebuild

Run in pair04 with Python 3.13, NumPy, FFmpeg and ffprobe. Keep the parent album, pair03 glass helper and ELEMENTS audio utilities in place. Use an empty exports directory and the four originals at their catalog paths. MLX_PYTHON points to the local environment with mlx-audio-separator 0.1.20 and MODEL_CACHE contains mel-roformer-zfturbo-vocals-v1-mlx. Reuse separated vocals if available.

~~~sh
mkdir -p exports
python3 sources.py survey
python3 select_takes.py B B
python3 sources.py Mountain
python3 sources.py Lake
"$MLX_PYTHON" separate.py "$MODEL_CACHE"
python3 listen.py
python3 full.py Mountain
python3 full.py Lake
python3 master.py Mountain
python3 master.py Lake
python3 master.py pair
python3 release.py
~~~

Selection and score are tuned for the listed source hashes. master_report.json records final measurements. exports/full01 holds the float masters, tagged 24-bit FLACs, gapless AAC listening copy, ZIP, timelines and stems. The two tracks are concatenated without extra silence or crossfade. The solo stem sum is pre-master. Numerical verification does not substitute for a listening pass.
