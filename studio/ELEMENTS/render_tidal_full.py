"""Render the approved Tidal Force Immersive treatment from the supplied MP3."""
import json
from pathlib import Path

import numpy as np

from pilot import ROOT, RATE, RECIPE, decode, digest, gain, measure, rms, run, save, water_layers


def main():
    source = ROOT / "originals/Tidal Force — The Bow and the Tide.mp3"
    source_hash = digest(source)
    records = json.loads((ROOT / "sources.json").read_text())
    sources = {record["role"]: ROOT / "samples" / record["file"] for record in records}
    for record in records:
        if digest(sources[record["role"]]) != record["sha256"]:
            raise ValueError(f"Source checksum mismatch: {record['file']}")
    duration = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration",
                         "-of", "csv=p=0", str(source)).stdout)
    music = decode(source, length=duration + 1)
    time = np.arange(len(music)) / RATE
    beat = 60 / 129
    phrase_offset = 156.510 % (32 * beat)
    surf, drops, events = water_layers(time, music, beat, phrase_offset, sources)
    # Fade only the added water into and out of the existing introduction and ending.
    envelope = np.clip(np.minimum(time / 6, (time[-1] - time) / 8), 0, 1)
    envelope = (envelope**2 * (3 - 2*envelope)).astype(np.float32)[:, None]
    for layer, db in zip((surf, drops), RECIPE["variants"]["Immersive"]):
        layer *= envelope
        layer *= rms(music) * gain(db) / rms(layer)
    mix = music + surf + drops
    lufs, peak = measure(mix)
    adjustment = min(RECIPE["target_lufs"] - lufs, RECIPE["ceiling_dbtp"] - peak - .1)
    out = ROOT / "exports/tidal-force-full-01"
    out.mkdir(parents=True, exist_ok=False)
    final = out / "Tidal Force - Immersive.wav"
    save(final, mix * gain(adjustment))
    save(out / "Surf layer.wav", surf)
    save(out / "Droplets layer.wav", drops)
    baked = decode(final, length=duration + 1)
    final_lufs, final_peak = measure(baked)
    if baked.shape != music.shape or final_peak > -1 or digest(source) != source_hash:
        raise ValueError("Duration, true peak or source integrity check failed")
    report = dict(source=source.name, source_sha256=source_hash, output_sha256=digest(final),
                  frames=len(baked), seconds=len(baked)/RATE, sample_rate=RATE,
                  channels=2, lufs=final_lufs, dbtp=final_peak, gain_db=adjustment,
                  bpm=129, phrase_offset=phrase_offset, approved_excerpt_anchor=156.510,
                  surf_join_seconds=3, water_fade_in_seconds=6, water_fade_out_seconds=8,
                  recipe=RECIPE, sources=records, drops=events,
                  renderer_sha256=digest(Path(__file__)), pipeline_sha256=digest(ROOT / "pilot.py"),
                  ffmpeg=run("ffmpeg", "-version").stdout.decode().splitlines()[0], numpy=np.__version__)
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"{len(baked)/RATE:.3f}s, {final_lufs:.2f} LUFS, {final_peak:.2f} dBTP")


if __name__ == "__main__":
    main()
