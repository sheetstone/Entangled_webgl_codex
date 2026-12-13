"""Generate the provisional Geometry score, audio auditions and ratio study."""
import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("elements_audio", ROOT.parent/"ELEMENTS/pilot.py")
audio = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audio)
RATE = audio.RATE
CONFIG = json.loads((ROOT/"config/pilot.json").read_text())


def euclidean(k, n, rotation=0):
    if not 0 <= k <= n or n < 1:
        raise ValueError("Require 0 <= pulses <= steps and at least one step")
    pattern = [(i*k+n-1)//n - ((i-1)*k+n-1)//n for i in range(n)]
    return [pattern[(i-rotation) % n] for i in range(n)]


def score():
    rng = np.random.default_rng(CONFIG["seed"])
    beat = 60/CONFIG["bpm"]
    events = []
    for voice_index, voice in enumerate(CONFIG["voices"]):
        pattern = euclidean(voice["k"], voice["n"], voice["rotation"])
        for bar in range(CONFIG["bars"]):
            for step, active in enumerate(pattern):
                if not active:
                    continue
                sample = round((4*bar + 4*step/voice["n"])*beat*RATE)
                phrase = (.58, .84, 1., .70)[bar//4]
                velocity = float(rng.uniform(.66, .92)*phrase)
                events.append(dict(sample=sample, time=sample/RATE, cycle=bar,
                    step=step, angle_radians=2*np.pi*step/voice["n"], voice=voice["id"],
                    voice_index=voice_index, velocity=velocity, duration=.72 if not voice_index else .48))
    return dict(schema_version="1.0", track_id="03-geometry-of-rhythm", source_sha256=None,
        kind="standalone synthetic study", sample_rate_hz=RATE, tempo_bpm=CONFIG["bpm"],
        seed=CONFIG["seed"], duration_seconds=CONFIG["bars"]*4*beat,
        units=dict(time="seconds", angle_radians="radians", velocity="linear"),
        voices=CONFIG["voices"], events=sorted(events,key=lambda e:(e["sample"],e["voice_index"])))


def fade(n, seconds=.025):
    k = min(n//2, round(RATE*seconds))
    window = np.ones(n)
    if k:
        window[:k] = np.linspace(0,1,k)
        window[-k:] = window[:k][::-1]
    return window


def metal(event, voice):
    n = round(event["duration"]*RATE)
    t = np.arange(n)/RATE
    hit = sum(.67**i*np.sin(2*np.pi*f*t)*np.exp(-t*(1+.56*i)/voice["decay_seconds"])
              for i,f in enumerate(voice["partials_hz"]))
    hit *= np.minimum(1,t/.004)*fade(n,.012)*event["velocity"]
    pan = .38*np.sin(event["angle_radians"] + event["voice_index"]*.58)
    return hit[:,None]*np.sqrt(np.array([1-pan,1+pan])/2)


def backing(n, bpm):
    t = np.arange(n)/RATE
    beat = 60/bpm
    age = t % beat
    kick = .42*np.sin(2*np.pi*(47*age+1.7*(1-np.exp(-37*age))))*np.exp(-24*age)
    roots = np.array([146.83,116.54,130.81,110.])
    root = roots[(t/(beat*16)).astype(int)%4]
    bass_age = (t+beat/2)%beat
    bass = .20*np.sin(2*np.pi*root/2*bass_age)*np.sin(np.pi*bass_age/beat)**2
    t_bar = t%(beat*4)
    pad = np.sin(np.pi*t_bar/(beat*4))**2
    left = (.030*np.sin(2*np.pi*root*t_bar)+.023*np.sin(2*np.pi*1.5*root*t_bar))*pad
    right = (.031*np.sin(2*np.pi*root*t_bar+.4)+.022*np.sin(2*np.pi*1.5*root*t_bar-.5))*pad
    return np.column_stack((kick+bass+left,kick+bass+right))


def audition(out, mixes):
    stats = {name:audio.measure(x) for name,x in mixes.items()}
    common = min(-15., *(l-1.15-p for l,p in stats.values()))
    result = {}
    for name,x in mixes.items():
        scale = common-stats[name][0]
        path = out/f"{name}.wav"
        audio.save(path,x*audio.gain(scale))
        actual = audio.decode(path,length=len(x)/RATE+1)
        lufs, dbtp = audio.measure(actual)
        if len(x)!=len(actual) or dbtp > -1 or abs(lufs-common)>.5 or not np.isfinite(actual).all():
            raise ValueError(f"QA failed for {name}")
        result[name] = dict(lufs=lufs, dbtp=dbtp, gain_db=scale, samples=len(actual),
                            sample_peak=float(np.max(abs(actual))),
                            dc=actual.mean(axis=0).tolist(),
                            stereo_correlation=float(np.corrcoef(actual.T)[0,1]))
    return result


def ratios(out):
    t = np.arange(RATE*6)/RATE
    base = 220.
    upper = {"Pure 5-4":275., "Equal tempered third":base*2**(4/12),
             "Pure 5-4 with 1.35 Hz beating":275.}
    examples = {}
    frequencies = {}
    env = np.minimum(1,t/1.1)*np.minimum(1,(6-t)/1.3)
    def glass(f):
        return sum(a*np.sin(2*np.pi*f*h*t) for h,a in [(1,.10),(2,.039),(3,.022),(4,.010)])
    for name,f in upper.items():
        partner = f+1.35 if "beating" in name else f
        left = glass(base)+.5*glass(f)+.5*glass(partner)
        right = glass(base)+.6*glass(f)+.4*glass(partner)
        examples[name] = np.column_stack((left,right))*env[:,None]
        frequencies[name] = dict(fundamental=base, upper=f, partner=partner, beat_hz=partner-f)
    stats = audition(out, examples)
    pieces = [audio.decode(out/f"{name}.wav",length=7) for name in upper]
    silence = np.zeros((RATE//2,2))
    audio.save(out/"Perfect Imperfection - ratio triptych.wav",
               np.concatenate((pieces[0],silence,pieces[1],silence,pieces[2])))
    return dict(frequencies=frequencies, measurements=stats)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out",type=Path,default=ROOT/"exports/pilot")
    args=cli.parse_args()
    out=args.out
    out.mkdir(parents=True,exist_ok=False)
    data=score()
    (out/"geometry-events.json").write_text(json.dumps(data,indent=2)+"\n")
    n=round(data["duration_seconds"]*RATE)
    stems=[np.zeros((n,2)) for _ in data["voices"]]
    for event in data["events"]:
        v=event["voice_index"]
        hit=metal(event,data["voices"][v])
        i=event["sample"]
        end=min(n,i+len(hit))
        stems[v][i:end]+=hit[:end-i]
    window=fade(n)[:,None]
    base=backing(n,data["tempo_bpm"])*window
    raw=sum(stems)*window
    ratio=audio.rms(base)*audio.gain(CONFIG["stem_db_relative_to_backing"]["Integrated"])/audio.rms(raw)
    for voice,stem in zip(data["voices"],stems):
        audio.save(out/f"Math Stem - {voice['id']}.wav",stem*window*ratio)
    integrated=raw*ratio
    audio.save(out/"Math Stem - combined.wav",integrated)
    mixes={"Original - synthetic backing":base}
    for variant,db in CONFIG["stem_db_relative_to_backing"].items():
        mixes[variant]=base+integrated*audio.gain(db-CONFIG["stem_db_relative_to_backing"]["Integrated"])
    report=dict(score_sha256=audio.digest(out/"geometry-events.json"),geometry=audition(out,mixes),
                ratios=ratios(out),config=CONFIG, synth_source="generated, no ACE source used",
                numpy=np.__version__,ffmpeg=audio.run("ffmpeg","-version").stdout.decode().splitlines()[0])
    (out/"audio-qa.json").write_text(json.dumps(report,indent=2)+"\n")


if __name__=="__main__":
    main()
