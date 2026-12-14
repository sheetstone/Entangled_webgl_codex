# EMERGENCE · The Mathematics of Being

[Release index and research notes](README.md) · Full 05 and the original Prism film are final. The pilot instructions below document earlier stages.

The Geometry of Rhythm is the first audiovisual study. One cyclic event score sets both the metallic accents and the crystal facets they illuminate. Perfect Imperfection is an isolated listening study of a pure third, a tempered third and deliberate beating.

## Source inventory

The eight artist-supplied stereo MP3s in `originals/` are present locally. On 2026-12-13 their SHA-256 digests, durations, 48 kHz stereo format and embedded ACE recording IDs were checked against [sources.json](config/sources.json). Album order is E04 A, E01 A, E02 B, E05 A, E06 A, E03 B, E07 B, E08 B. These labels identify the supplied takes. The unrelated 359.679 s title match is excluded. No new ACE calls.

## Visual studies · [Prism 01](visual/prism/README.md)

Eight 30-second audiovisual studies built from full05 scores. Run `python3 -B visual/prism/serve.py` for [live playback](http://127.0.0.1:4197/).

## Full album · [Complete arrangements and master QA](experiments/FULL05.md)

The eight full-length tracks and the continuous workout mix are in `exports/full05/`. Run `python3 -B production/player.py` for [local playback](http://127.0.0.1:4196/). Originals, the ten audition arrangements and prior experiments remain separate.

## Earlier audio study · [Chamber 04](experiments/CHAMBER04.md)

Run `python3 -B lab/chamber.py` for the ten counterpoint previews.

## Earlier audio study · [Flow 02](experiments/FLOW02.md)

Run `python3 -B lab/serve.py --flow` for the forward-only comparisons.

## Earlier audio study · [Memory 01](experiments/MEMORY01.md)

Eight 16-bar recompositions and a synchronized listening desk. Run `python3 -B lab/serve.py` from this directory after rendering.

## Earlier pilot · source01

[Original](exports/source01/Original.wav) · [Subtle](exports/source01/Subtle.wav) · [Integrated](exports/source01/Integrated.wav) · [Math stem](exports/source01/Math%20Stem.wav) · [1080p preview](exports/source01/Geometry%20-%20Crystal%20797.mp4)

E02 B now has a real-source trial. [Listening notes and QA](experiments/SOURCE01.md) distinguish this from the synthetic demonstration. This was the initial pilot before the full audio arrangements.

From this directory, verify the originals with `python3 -B inventory.py`. Rebuild only in a fresh output directory. The default `python3 -B geometry_source.py` creates exports/source01. After generating the original pilot visuals below, `python3 -B visual/source_preview.py` pairs the same three crystal renders with the Integrated audio. Audio generation works without the visual build.

The Studio already provides Python/NumPy/FFmpeg audio helpers in ELEMENTS and Chromium WebGL2 capture with Playwright. This module reads the existing audio helper implementation and adapts the native browser capture approach. Existing albums and their local media paths remain independent.

## Reproduce the original standalone M1 study

From the repository root, use the existing npm dependencies including Playwright Chromium. Python needs NumPy and Pillow. Reference versions and rendering information appear in the reports.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 studio/EMERGENCE/pilot.py
node studio/EMERGENCE/visual/render.mjs
python3 studio/EMERGENCE/visual/contact.py
(cd studio/EMERGENCE && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v)
```

The default output is `exports/pilot/` relative to this album. For a fresh take, supply an unused absolute output path to Python with `--out`, the same path as the Node command's first argument, and `--out` to contact.py. The audio runner refuses to overwrite an existing output directory.

For a live visual study, start `python3 -m http.server 4186 --bind 127.0.0.1 --directory studio/EMERGENCE` from the repository root after producing the default score. Open `http://127.0.0.1:4186/visual/?seed=731`. The standalone browser page plays the visual clock. The exported MP4 includes the synchronized audio.

[Implementation results and listening gate](experiments/M1_REPORT.md)
