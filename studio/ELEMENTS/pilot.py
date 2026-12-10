"""Local listening pilot. All time arguments are in seconds unless noted."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess as sp

import numpy as np

ROOT = Path(__file__).resolve().parent
RECIPE = json.loads((ROOT / "recipe.json").read_text())
RATE = RECIPE["sample_rate"]
DURATION = RECIPE["duration"]
FRAMES = RATE * DURATION


def run(*args, data=None):
    return sp.run(args, input=data, capture_output=True, check=True)


def digest(path, algorithm="sha256"):
    with path.open("rb") as file:
        return hashlib.file_digest(file, algorithm).hexdigest()


def decode(path, start=0, length=DURATION, filters="anull"):
    result = run("ffmpeg", "-v", "error", "-ss", str(start), "-i", str(path),
                 "-t", str(length), "-af", filters, "-ac", "2", "-ar", str(RATE),
                 "-f", "f32le", "-")
    return np.frombuffer(result.stdout, "<f4").reshape(-1, 2)


def pcm(audio):
    if not np.isfinite(audio).all():
        raise ValueError("Non-finite audio")
    return audio.astype("<f4").tobytes()


def measure(audio):
    result = run("ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(RATE),
                 "-ac", "2", "-i", "-", "-af", "loudnorm=print_format=json",
                 "-f", "null", "-", data=pcm(audio))
    report = json.JSONDecoder().raw_decode("{" + result.stderr.decode().rsplit("{", 1)[1])[0]
    return float(report["input_i"]), float(report["input_tp"])


def save(path, audio):
    run("ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(RATE), "-ac", "2",
        "-i", "-", "-c:a", "pcm_f32le", str(path), data=pcm(audio))


def rms(audio):
    return float(np.sqrt(np.mean(np.square(audio, dtype=np.float64))))


def gain(db):
    return 10 ** (db / 20)


def fixture(t, beat):
    phase = t % beat
    kick = .55 * np.sin(2*np.pi*(48*phase+2*(1-np.exp(-30*phase)))) * np.exp(-phase*22)
    note = np.array([110, 130.81, 146.83, 98])[np.floor(t/(beat*4)).astype(int) % 4]
    melody = .15*np.sin(2*np.pi*note*2*(t % (beat*4))) * np.exp(-(t % (beat/2))*8)
    return np.column_stack((kick + melody, kick + melody))


def water_layers(t, music, beat, offset, sources):
    frames = len(music)
    surf = decode(sources["surf"], RECIPE["surf_start_seconds"], filters=RECIPE["surf_filter"])
    if len(surf) != FRAMES:
        raise ValueError("Surf source is shorter than the configured window")
    if frames > len(surf):
        # Use the remaining recording before cycling, with equal-power joins.
        recording = decode(sources["surf"], RECIPE["surf_start_seconds"],
                           length=frames/RATE, filters=RECIPE["surf_filter"])
        overlap = RATE * 3
        phase = np.linspace(0, np.pi/2, overlap, dtype=np.float32)[:, None]
        surf = recording.copy()
        while len(surf) < frames:
            joined = surf[-overlap:] * np.cos(phase) + recording[:overlap] * np.sin(phase)
            surf = np.concatenate((surf[:-overlap], joined, recording[overlap:]))
    surf = surf[:frames]
    phrase = (t - offset) / (beat * RECIPE["phrase_beats"]) % 1
    swell = np.sin(np.pi * phrase)**3
    # Leave room after strong music passages using a slow broadband envelope.
    energy = np.sqrt(np.mean(music[:frames//(RATE//10)*(RATE//10)].reshape(-1, RATE//10, 2)**2, axis=(1, 2)))
    energy = np.convolve(energy, np.ones(9)/9, mode="same")
    duck = 1 - .38 * np.clip(np.interp(t, (np.arange(len(energy))+.5)/10, energy)
                              / max(float(np.percentile(energy, 85)), 1e-8), 0, 1)
    mid = surf.mean(axis=1, keepdims=True)
    surf = (.7*surf + .3*mid) * (swell*duck)[:, None]

    scan_start = RECIPE["drop_scan_start_seconds"]
    drip = decode(sources["drops"], scan_start, 32, RECIPE["drop_filter"])
    size = int(RATE * RECIPE["drop_length_seconds"])
    # Select distinct transient windows by short-term energy rise.
    hop = RATE//100
    blocks = drip[:len(drip)//hop*hop].reshape(-1, hop, 2)
    onset = np.diff(np.sqrt(np.mean(blocks**2, axis=(1, 2))), prepend=0)
    picks = []
    for index in np.argsort(onset)[::-1]:
        first = max(0, (int(index)-2)*hop)
        if first+size <= len(drip) and all(abs(first-prev) > RATE*.44 for prev in picks):
            picks.append(first)
        if len(picks) == 12:
            break
    if not picks:
        raise ValueError("No usable droplet slices")
    window = np.minimum(1, np.arange(size)/(RATE*.008)) * np.linspace(1, 0, size)**2
    rng = np.random.default_rng(RECIPE["seed"])
    drops = np.zeros_like(music)
    events = []
    for base in np.arange(offset-beat*RECIPE["phrase_beats"], frames/RATE, beat*RECIPE["phrase_beats"]):
        for slot in RECIPE["drop_beat_offsets"]:
            time = base + slot*beat + rng.uniform(-.012, .012)
            pos = round(time*RATE)
            if 0 <= pos <= frames-size:
                first = int(rng.choice(picks))
                pan = float(rng.uniform(-.26, .26))
                velocity = float(rng.uniform(.64, 1))
                drops[pos:pos+size] += drip[first:first+size].mean(axis=1)[:, None] * (
                    window * velocity * duck[pos:pos+size])[:, None] * [1-pan, 1+pan]
                events.append(dict(time=pos/RATE, source_time=scan_start+first/RATE,
                                   velocity=velocity, pan=pan))
    return surf, drops, events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--fixture", action="store_true")
    mode.add_argument("--music", type=Path)
    parser.add_argument("--start", type=float, default=0)
    parser.add_argument("--bpm", type=float)
    parser.add_argument("--beat-offset", type=float, default=0,
                        help="Phrase downbeat relative to the excerpt")
    parser.add_argument("--take", required=True, help="New export folder name")
    args = parser.parse_args()
    if Path(args.take).name != args.take or args.take in ("", ".", ".."):
        parser.error("Use a single new folder name for --take")
    if not args.fixture and not (args.bpm and 40 <= args.bpm <= 240):
        parser.error("Supply a checked BPM for the actual music")
    if not np.isfinite([args.start, args.beat_offset]).all() or args.start < 0:
        parser.error("Invalid timing")
    sources = {}
    records = json.loads((ROOT/"sources.json").read_text())
    for record in records:
        source = ROOT/"samples"/record["file"]
        if digest(source) != record["sha256"]:
            raise ValueError(f"Source checksum mismatch: {source}")
        sources[record["role"]] = source

    t = np.arange(FRAMES)/RATE
    bpm = 128 if args.fixture else args.bpm
    original_hash = None if args.fixture else digest(args.music)
    music = fixture(t, 60/bpm) if args.fixture else decode(args.music, args.start)
    if len(music) != FRAMES or rms(music) < 1e-6:
        raise ValueError("Music excerpt needs 48 seconds of usable audio")
    surf, drops, events = water_layers(t, music, 60/bpm, args.beat_offset, sources)
    mixes = {"Original": music}
    layers = {}
    for name, (surf_db, drop_db) in RECIPE["variants"].items():
        layers[name] = [layer * (rms(music)*gain(db)/max(rms(layer), 1e-9))
                        for layer, db in [(surf, surf_db), (drops, drop_db)]]
        mixes[name] = music + sum(layers[name])
    # Apply the same short boundary fade to every audition mix.
    edge = np.minimum(1, np.minimum(t, t[-1]-t)/.035)[:, None]
    metrics = {name: measure(mix*edge) for name, mix in mixes.items()}
    target = min(RECIPE["target_lufs"], *(lufs + RECIPE["ceiling_dbtp"] - tp - .1
                                          for lufs, tp in metrics.values()))
    if not np.isfinite(target):
        raise ValueError("Loudness measurement failed")
    out = ROOT/"exports"/args.take
    out.mkdir(parents=True, exist_ok=False)
    report = dict(fixture=args.fixture, music=("generated test tones" if args.fixture else args.music.name),
                  original_sha256=original_hash, start=args.start, bpm=bpm,
                  beat_offset=args.beat_offset, recipe=RECIPE, drops=events, sources=records,
                  target_lufs=target, variants={},
                  music_rms_by_second=[rms(section) for section in music.reshape(DURATION, RATE, 2)],
                  timing_source="synthetic fixture" if args.fixture else "manual BPM and phrase offset",
                  pipeline_sha256=digest(Path(__file__)), numpy=np.__version__,
                  ffmpeg=run("ffmpeg", "-version").stdout.decode().splitlines()[0])
    prefix = "FIXTURE-" if args.fixture else ""
    for name, mix in mixes.items():
        raw = mix*edge
        adjustment = target - metrics[name][0]
        audition = raw * gain(adjustment)
        save(out/f"{prefix}{name}.wav", audition)
        if name in layers:
            save(out/f"{prefix}{name}-unmastered.wav", raw)
            for label, layer in zip(("surf", "drops"), layers[name]):
                save(out/f"{prefix}{name}-{label}.wav", layer*edge)
        baked = decode(out/f"{prefix}{name}.wav")
        if baked.shape != (FRAMES, 2):
            raise ValueError("Unexpected encoded length")
        loudness, peak = measure(baked)
        if abs(loudness-target) > .5 or peak > RECIPE["ceiling_dbtp"] or np.max(abs(baked)) >= 1:
            raise ValueError("Audition exceeds loudness or peak tolerance")
        report["variants"][name] = dict(lufs=loudness, dbtp=peak, gain_db=adjustment,
                                        frames=len(baked), mono_rms=rms(baked.mean(axis=1)))
    if original_hash and digest(args.music) != original_hash:
        raise ValueError("Music source changed during render")
    (out/"report.json").write_text(json.dumps(report, indent=2)+"\n")


if __name__ == "__main__":
    main()
