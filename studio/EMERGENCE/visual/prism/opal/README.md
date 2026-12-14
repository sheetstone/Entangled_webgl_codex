# EMERGENCE · Opal
Uses the original Prism film camera, geometry, score and dissolves. No Veil overlay or extra mirror. The grade uses a three-pigment palette per movement, with neutral highlights and a slight drifting exposure. Red/green separation relative to brightness selects a pigment, so neighboring facets can have different hues at the same brightness. Adjust the base, cool and warm triples in opal.glsl. The offsets on tracks 1, 4 and 6 compensate for their original cyan bias.

Use the film dependencies and local full05 masters. From this directory run

    node run.mjs stills
    python3 compare.py
    node run.mjs clips
    python3 -B review.py

Comparison requires the original film stills from ../film/run.mjs stills. Left and right use the same local time (95 s). Clips match the Veil study timestamps. The 71 s review uses cuts with short audio fades, not the album dissolves. Outputs stay in ../../../exports/prism-opal.
