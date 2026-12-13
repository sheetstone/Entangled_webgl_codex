# M0 and M1 · Geometry of Rhythm

## Design and provenance

The 30-second study covers 16 bars at a precisely defined 128 BPM. This is a design tempo for the synthetic backing. It is yet to be confirmed for the master recording. Original is the standalone four-on-the-floor backing. Subtle and Integrated use the same backing, with the identical generated stereo stems at −25 and −17 dB relative to the backing RMS before loudness matching. The independent stems are silver, ice and their sum at the Integrated gain.

E(3,8) and rotated E(5,8) produce 48 and 80 hits respectively. Every hit is on an exact 48 kHz sample boundary. A four-phrase velocity envelope and seeded variation change emphasis while the placement stays fixed. Inharmonic damped modes with independent partial decay, tapered envelopes and limited panning create two metal colors. The backing and both instruments are original DSP. No third-party audio or original master was used.

The WebGL2 shader maps voice and subdivision to specific, tilted crystal facets. It reads the same sample indices, velocities and event durations as the audio renderer. A 28 ms visual attack and decaying envelopes give highlights time to be seen. The renderer samples at 24 fps, so display of an onset is quantized to a frame and then ramps in. The plate arrangement comes from the seed. Variations explore the same sculptural family with changes to the focus, tilt, width and reach of the plates.

## Measured results

- Geometry comparisons measure −15.45 to −15.46 LUFS-I with a maximum measured true peak of −1.15 dBTP. Each has 1,440,000 stereo samples at 48 kHz. All samples are finite. Maximum channel DC magnitude measured 0.00187 full scale.
- The ratio study presents 220:275 Hz, then 220:277.182631 Hz, then 220 Hz with upper tones at 275 and 276.35 Hz. The latter pair yields 1.35 Hz beating at their fundamentals. Harmonics in the additive timbre can beat at multiples of that difference. The three excerpts match within 0.07 LU and are separated by half a second in the 19-second triptych.
- The tests cover pulse counts, group spacing, rotation, score repeatability, exact sample alignment, finite synthesis, fades and partial frequencies below Nyquist. All three tests passed. Two PNG captures at the same seed and time were byte-identical on the test browser.
- Twelve seed stills were captured at 8.10 seconds. Three MP4s each contain 720 frames and matched 30-second audio and video streams. Seeds 731 and 757 rendered at 720p in about 11 seconds each. Seed 797 rendered at 1080p in about 19 seconds. These timings include capture plus encoding on the Apple M1 Pro; the intermediate motion frames used JPEG at 0.97 quality.
- The rendered seed contact sheet was visually inspected. Numeric gain and duration checks do not establish artistic fit, perception of beating, or the effect of new layers on the eventual vocal or groove.

## Listening and visual approval

At this stage the selected Geometry source was pending. See [source01](SOURCE01.md) for the subsequent artist-source comparison. Align to its actual grid and choose an excerpt spanning a phrase transition before judging musical integration, masking or workflow for the full track. For the isolated study, compare the two percussion registers, how much they compete with the kick, and whether the moving highlights feel like the same phrasing. Compare the pure and tempered thirds before the breathing effect of the last example.

The artist can record ratings for Flow 25%, Originality 25%, Musicality 20%, Groove 15% and Replayability 15%, with time-coded notes on transition clarity, timbre, visual density and synchrony. Approval is pending. See the [audio QA](M1_AUDIO_QA.json) and [visual QA](M1_VISUAL_QA.json) for exact parameters, hashes and measurements.
