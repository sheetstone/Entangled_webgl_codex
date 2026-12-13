# theMoon follower Studio

A workspace for producing albums, designing sound and building generative visuals.

| Album | Project |
| --- | --- |
| ENTANGLED | [WebGL2 visualizer and archived Three.js implementation](studio/ENTANGLED/README.md) |
| ELEMENTS | [Audio production, water-mix pilot and release rendering](studio/ELEMENTS/README.md) |
| EMERGENCE | [Audio and visual studies](studio/EMERGENCE/PROJECT.md) |
| ENANTIODROMIA | [Eight-track album](studio/ENANTIODROMIA/README.md) · [Production lessons](studio/ENANTIODROMIA/docs/RESEARCH.md) · [Release guide](studio/ENANTIODROMIA/docs/DELIVERY.md) |

## Play ENANTIODROMIA

Run `npm run enantiodromia:play` from the root and open [the album player](http://127.0.0.1:5188/). See [local media and controls](studio/ENANTIODROMIA/player/README.md).

## Run ENTANGLED

From the repository root, run `npm ci` and then `npm run dev`. The root npm commands forward to the ENTANGLED workspace. Run `npm run build` to build its visualizer.

To render previews that use local soundtrack excerpts, place the source files in `studio/ENTANGLED/music/`. The original filenames are recorded in [tracks.json](studio/ENTANGLED/config/tracks.json).

## Run ELEMENTS

Run the Python and FFmpeg workflow from `studio/ELEMENTS/`. The album README covers the audio setup and source manifests. Optional Tidal Force WebGL preview export uses the root npm tooling through `npm run tidal:preview`.

## Source and output policy

Keep local audio masters in each album's `originals/` or `music/`, recordings in `samples/`, and renders in `exports/`. These paths are ignored by Git, so a fresh clone needs a separate copy of the local media. The ENTANGLED media previously committed to Git remains in historical commits.

Store future shader source and project-owned visuals with the album that uses them. Keep shared tooling at the root once multiple albums need the same code.
