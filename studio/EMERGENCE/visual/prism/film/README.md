# EMERGENCE · 1080p continuous film

The picture uses the 48 kHz sample clock of [the continuous audio master](../../../exports/full05/album.json). The eight local clocks advance together during overlaps. Each incoming image opens through a soft six-fold aperture, with the two images mixed in squared RGB. Transitions last exactly the musical overlaps. Their starting points are distinct from the listening chapters, which sit midway through the overlap.

The camera and each section's strength vary continuously. Each switch of symmetry uses an eight-second overlap. The time of an approved preview is the origin for local shader motion. The shot is developed for the feature and will not match a still from the pilot exactly.

- **01** changes the spacing of vaults in five passages. The pitches keep their assignments to the twelve arches.
- **02** interpolates the scored separation of the paired tones through all the phrases, with changing refraction patterns.
- **03** unfolds a succession of six-, eight- and twelve-fold windows while the two accents keep their eight positions.
- **04** uses the recorded synchrony trace over the song and the three individual phase trajectories inside the original study. Outside that passage, a running phase and the measured coherence determine the phase spread.
- **05** grows from three and five spirals into larger Fibonacci pairs and returns to a looser winding.
- **06** has several stages of bud, crown, contraction and regrowth across the changing instrumental registers.
- **07** moves back and forth along the stored Lorenz trajectory. The music and the symmetry changes continue forward.
- **08** follows the offsets of the three voices and opens the cathedral at the return of the earlier musical motifs. The entrance is delayed to the coda of the complete song.

## Local production

Use the local full05 files, the existing repository Playwright installation, Google Chrome with WebGL2 and accelerated H.264 VideoEncoder, Python with NumPy/Pillow, and FFmpeg/FFprobe. On the production Mac, launch from this directory.

```sh
caffeinate -i bash render.sh
python3 -B check.py
```

The first command can resume after interruption. It verifies 900-frame units before renaming their partial files, skips completed units with the same source fingerprint, and runs publish.py when all 60,561 frames are ready. check.py decodes each checkpoint and inspects a 160×90 reduction of every frame, including boundaries. It can run concurrently once the first progress.json exists. The opening and closing fades intentionally contain very dark frames. A visual check of the actual transition frames is still useful. The optional command `node run.mjs stills` samples the timeline, including the seven overlap midpoints.

Local outputs live in [prism-film](../../../exports/prism-film/). Use the final MP4 and Chapters.txt. The continuous AAC stream and chapter metadata are copied from the verified album file. The raw H.264 slices are intermediate data with frame rate supplied by the muxer. The final video is 1920×1080 at 30 fps, 4:2:0 H.264 High, two-second keyframe cadence and fast-start metadata. The WebCodecs source is tagged BT.709 primaries and matrix with sRGB transfer. The renderer targets 32 Mbps variable rate. The audio track and original artwork stay local.
