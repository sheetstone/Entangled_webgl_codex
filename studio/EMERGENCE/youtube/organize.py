"""Build local navigation without copying media or replacing existing files."""
import os
from pathlib import Path

exports = Path(__file__).resolve().parents[1] / "exports"
groups = {
    "Release/01_Publish": [
        "prism-film/EMERGENCE-1080p30.mp4", "EMERGENCE-YouTube-Kit.zip",
        "youtube-prism", "prism-film/Chapters.txt",
    ],
    "Release/02_Masters": [
        "full05/EMERGENCE - Continuous.wav", "full05/EMERGENCE - Continuous.m4a",
        "full05/WAV", "full05/Listen", "full05/WAV.zip", "full05/Listen.zip",
    ],
    "Release/03_Scores": ["full05/MIDI.zip", "full05/album.json"] +
        [f"full05/{n:02}" for n in range(1, 9)],
    "Release/04_QA": ["prism-film/streams.json", "prism-film/job.json",
                      "prism-film/visual-check.json", "full05/verified.json"],
    "Studies/01_Audio": ["pilot", "source01", "memory01", "flow02", "sprout03",
                         "voices04", "ensemble04"],
    "Studies/02_Visual": ["prism01", "prism-veil", "prism-opal"],
}

for group, sources in groups.items():
    folder = exports / group
    for name in sources:
        src = exports / name
        if not src.exists():
            print("Unavailable locally:", name)
            continue
        folder.mkdir(parents=True, exist_ok=True)
        link = folder / src.name
        if link.is_symlink() and link.resolve() == src.resolve():
            continue
        link.symlink_to(os.path.relpath(src, folder), target_is_directory=src.is_dir())
