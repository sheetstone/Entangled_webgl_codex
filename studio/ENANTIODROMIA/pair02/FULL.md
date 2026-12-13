# The Infinite Room · full A arrangements

Listen in order, The First Knock then The Long Reply. The release candidates live in exports/full02. The first pass in exports/full01 contains working stems only. The final version attenuates the new Wind parts by up to 4 dB in its quieter opening. No ACE calls or edits to either original. The four source hashes are checked against candidates.json.

## Where the two recordings meet

The shared knock is the first 210 ms of the approved Thunder room gesture, tapered before the next strike. It enters at 2.09 s in Thunder and answers at 254.63 s in Wind. The same sample is performed at different gains. The room is a finite branching network with up to seven generations. A new strike can decay into a pitched cloud, or a swell of air can anticipate the strike.

Two approximately G3 fragments (Thunder 146.51–147.06 s, Wind 210.77–211.28 s) exchange prominence and position in the stereo field. Their grains follow the room's uneven spacing. A final exchange at 249.78 s in Thunder has a soft counterpart at 0.48 s in Wind. The last exchange in Wind starts at 249.73 s. Additional C fragments recall the previous pair's shared pitch class. No words were synthesized. Local vocal separation is imperfect and may include instrumental overtones. Pitch estimates are spectral observations, not lyric identification or subjective listening.

The approved 60-second wet buses are identical sample for sample from 75.216 s and 120.818 s respectively. Full-track comparison gains differ from the auditions. Other phrases follow the measured tempo and local pitch content. Original vocals, drums and source durations are intact. Gain only on the full sum, no limiter, compression or time stretching.

| File | Duration | LUFS-I | dBTP | Gain dB | Added RMS vs source |
|---|---:|---:|---:|---:|---:|
| 03 The First Knock | 259.999 s | −15.06 | −2.30 | −1.61 | −13.63 dB |
| 04 The Long Reply | 259.079 s | −15.05 | −1.45 | −2.05 | −13.69 dB |

Full WAVs are stereo 48 kHz float. Each reconstructs from the original decode plus Solo followed by overall gain with maximum absolute error under 1e−7. Solo is Room + Air + Voices + Answer, before overall gain. The continuous AAC joins them directly at the original boundary.

## Reproduction

Use the dependencies and Room 01 output described in README.md. Run from pair02 with a new exports/full02 directory. Keep previous outputs elsewhere on reruns. Both level measurements are needed before gain matching.

```sh
python3 full.py Thunder
python3 full.py Wind
python3 master.py Thunder
python3 master.py Wind
python3 master.py pair
```

full_score.json uses fractional bars. Calls list bar, source and weight. Duets list bar, duration in beats and weight. Knocks list bar and weight. Timeline event positions are full-track samples. Transfer offsets are relative to the parent strike. The protected 60 s interval uses the pilot gain and mask in place of the longer arrangement. See the reports for WAV hashes and reconstruction tests.
