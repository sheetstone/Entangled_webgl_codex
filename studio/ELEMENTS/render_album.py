"""Render full-length ELEMENTS Immersive mixes from immutable local exports."""
import argparse
import json
from pathlib import Path

import numpy as np

from pilot import RATE, ROOT, decode, digest, gain, measure, rms, run, save

# role, expected tempo, seed, band shaping, window seconds, phrase beats,
# accent offsets in beats, water-style bus ratio in dB
RECIPES = {
    "Gravity": ("stone", 132, 101, "highpass=f=160,lowpass=f=1900", .42, 32, [7.5, 22.5, 30.75], -22),
    "Wildfire": ("fire", 134, 102, "highpass=f=1000,lowpass=f=5900", .17, 16, [2.5, 6.75, 10.5, 14.5, 15.75], -22),
    "Thunderborn": ("thunder", 138, 104, "highpass=f=105,lowpass=f=490", 3.2, 32, [9, 25], -23),
    "Weightless": ("wind", 134, 105, "highpass=f=410,lowpass=f=3200,equalizer=f=1250:t=q:w=1:g=-5", 5.8, 32, [1, 18], -22),
    "Obsidian": ("stone", 136, 106, "highpass=f=720,lowpass=f=4100", .32, 16, [3.75, 8.5, 11.75, 15.5], -23),
    "Aurora": ("glass", 136, 107, "highpass=f=600,lowpass=f=5800", .24, 32, [5.5, 12.75, 21.5, 29.75], -24),
    "Supernova": ("synthesis", 140, 108, None, 4.8, 32, [9, 24], -23),
}


def beat_grid(source, duration, expected):
    bass = decode(source, length=duration+1, filters="lowpass=f=145").mean(axis=1)
    hop = RATE//200
    power = np.sqrt(np.mean(bass[:len(bass)//hop*hop].reshape(-1, hop)**2, axis=1))
    onset = np.maximum(0, np.diff(power, prepend=0))
    time = np.arange(len(onset))/200
    select = (time > 8) & (time < time[-1]-8)
    candidates = np.arange(expected-9, expected+9.001, .02)
    t, weight = time[select], onset[select]
    projections = np.array([np.dot(weight, np.exp(2j*np.pi*t*bpm/60)) for bpm in candidates])
    best = np.argmax(np.abs(projections))
    bpm = float(candidates[best])
    coherence = abs(projections[best])/max(float(weight.sum()), 1e-8)
    if coherence < .08:
        return float(expected), 0., float(coherence), "loose placement at design tempo"
    offset = (np.angle(projections[best])/(2*np.pi) % 1)*60/bpm
    return bpm, float(offset), float(coherence), "low-band onset phase estimate"


def grain_bank(sample, length, kind):
    hop = RATE//100
    energy = np.sqrt(np.mean(sample[:len(sample)//hop*hop].reshape(-1, hop)**2, axis=1))
    if kind in ("wind", "thunder"):
        count = max(1, round(length/hop))
        score = np.convolve(energy, np.ones(count)/count, mode="valid")
        spacing = length//2
        pre = 0
    else:
        score = np.diff(energy, prepend=0)
        spacing = RATE//3
        pre = RATE//50
    picks = []
    for index in np.argsort(score)[::-1]:
        start = max(0, int(index)*hop-pre)
        if start + length <= len(sample) and all(abs(start-other) > spacing for other in picks):
            picks.append(start)
        if len(picks) == 18:
            break
    if not picks:
        raise ValueError(f"No usable {kind} slices")
    return picks


def colored_noise(t, rng):
    # Filter white noise in frequency space. No pitched notes or sampled material.
    hz = np.fft.rfftfreq(len(t), 1/RATE)
    bands = (np.exp(-.5*((hz-460)/140)**2)*.7
             + np.exp(-.5*((hz-1600)/490)**2)*.3
             + np.exp(-.5*((hz-3700)/900)**2)*.14)
    noise = np.fft.irfft(np.fft.rfft(rng.standard_normal(len(t)))*bands, n=len(t))
    return noise*(.7+.3*np.cos(2*np.pi*t*.9))


def make_bus(music, recipe, sample, bpm, offset, coherence, title):
    role, _, seed, _, seconds, phrase_beats, slots, db = recipe
    beat = 60/bpm
    length = round(seconds*RATE)
    t = np.arange(length)/RATE
    rng = np.random.default_rng(seed)
    starts = None if sample is None else grain_bank(sample, length, role)
    bus = np.zeros_like(music)
    events = []
    smooth = (np.minimum(1, t/min(.013, seconds*.1))*np.exp(-t/(seconds*.32))
              * np.minimum(1, (seconds-t)/min(.075, seconds*.3)))
    if seconds > 1:
        smooth = np.sin(np.pi*t/seconds)**(1.7 if role == "thunder" else 2.4)
    for phrase_index, base in enumerate(np.arange(offset, len(music)/RATE, beat*phrase_beats)):
        for slot in slots:
            pos = round(RATE*(base + slot*beat + rng.uniform(-.012, .012)))
            if pos < 0 or pos + length > len(music):
                continue
            start = None if starts is None else int(rng.choice(starts))
            sound = colored_noise(t, rng) if start is None else sample[start:start+length].copy()
            if title == "Obsidian":
                sound += .46*np.roll(sound, 721)*np.exp(-t*18) * (t >= 721/RATE)
            if title == "Aurora":
                sound = sound[::-1] * .48 + sound * .52
            energy = rms(sound*smooth)
            if energy < 1e-7:
                continue
            pan = float(rng.uniform(-.42, .42))
            velocity = float(rng.uniform(.64, 1))
            if title == "Supernova":
                velocity *= .45+.55*min(1, pos/(len(music)*.72))
            event = np.tanh(sound*smooth/(2.5*energy))*2.5*velocity
            bus[pos:pos+length] += event[:, None]*[1-pan, 1+pan]
            events.append(dict(time=pos/RATE, source_time=None if start is None else start/RATE,
                               pan=pan, velocity=velocity, phrase=phrase_index, beat=slot))
    # Broadband attenuation applies only to the added material.
    hop = RATE//5
    power = np.sqrt(np.mean(music[:len(music)//hop*hop].reshape(-1, hop, 2)**2, axis=(1,2)))
    smoothed = np.convolve(power, np.ones(9)/9, mode="same")
    clock = np.arange(len(music))/RATE
    quiet = np.interp(clock, (np.arange(len(power))+.5)/5, smoothed)
    scale = max(float(np.percentile(smoothed, 84)), 1e-7)
    envelope = (1-.37*np.clip(quiet/scale, 0, 1))*np.clip(quiet/(scale*.24), 0, 1)
    envelope *= np.clip(np.minimum(clock/4, (clock[-1]-clock)/5), 0, 1)
    bus *= envelope[:, None]
    cap = np.max(np.abs(bus))
    bus *= min(rms(music)*gain(db)/max(rms(bus),1e-8), .30/max(cap,1e-8))
    return bus, events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--track", choices=RECIPES)
    parser.add_argument("--take", default="album-immersive-01")
    args = parser.parse_args()
    if Path(args.take).name != args.take or args.take in ("", ".", ".."):
        parser.error("Use a single folder name for --take")
    out = ROOT/"exports"/args.take
    out.mkdir(exist_ok=True)
    records = json.loads((ROOT/"album-sources.json").read_text())
    for title, recipe in RECIPES.items():
        if args.track and args.track != title:
            continue
        manifest = out/f"{title} - report.json"
        if manifest.exists():
            print(f"{title}: already rendered", flush=True)
            continue
        source, = (ROOT/"originals").glob(f"{title} — *.mp3")
        sha256 = digest(source)
        duration = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration",
                             "-of", "csv=p=0", str(source)).stdout)
        music = decode(source, length=duration+1)
        role, expected, seed, filters, seconds, phrase_beats, slots, db = recipe
        bpm, offset, coherence, timing = beat_grid(source, duration, expected)
        record = records.get(role)
        sample = None
        if record:
            path = ROOT/"samples"/record["file"]
            if digest(path) != record["sha256"]:
                raise ValueError(f"Unverified source: {path}")
            sample = decode(path, length=record["seconds"]+1, filters=filters).mean(axis=1)
        bus, events = make_bus(music, recipe, sample, bpm, offset, coherence, title)
        mix = music + bus
        loudness, peak = measure(mix)
        adjustment = min(-14-loudness, -1.15-peak)
        output = out/f"{title} - Immersive.wav"
        save(output, mix * gain(adjustment))
        save(out/f"{title} - Element layer.wav", bus)
        baked = decode(output, length=duration+1)
        lufs, dbtp = measure(baked)
        if baked.shape != music.shape or dbtp > -1 or digest(source) != sha256:
            raise ValueError(f"Audio integrity check failed for {title}")
        manifest.write_text(json.dumps(dict(title=title, source=source.name, source_sha256=sha256,
            output=output.name, output_sha256=digest(output), frames=len(music), seconds=len(music)/RATE,
            sample_rate=RATE, channels=2, lufs=lufs, dbtp=dbtp, gain_db=adjustment,
            bpm=bpm, beat_offset=offset, coherence=coherence, timing=timing, expected_bpm=expected,
            sample=record, element_origin="synthesized filtered noise" if record is None else role,
            seed=seed, filter=filters, event_seconds=seconds, phrase_beats=phrase_beats,
            beat_slots=slots, requested_bus_db=db, element_sample_peak_cap=.30, event_soft_saturation=2.5, measured_bus_db=20*np.log10(rms(bus)/rms(music)),
            events=events, recipe_sha256=digest(Path(__file__))), indent=2)+"\n")
        print(f"{title}: {len(music)/RATE:.2f}s, {lufs:.2f} LUFS, {dbtp:.2f} dBTP", flush=True)


if __name__ == "__main__":
    main()
