"""Local analysis. No network, downloads or separation."""
import json
from pathlib import Path
import sys
import re
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent/'ELEMENTS'))
import pilot as audio
from render_album import beat_grid
SR = audio.RATE


def select(name):
    files = [f for f in (ROOT/'originals').glob(name+'.*')
             if f.suffix.lower() in ('.wav','.mp3','.flac','.m4a','.aiff')]
    if len(files)>1:
        raise ValueError(f'Ambiguous source: {files}')
    return next(iter(files),None)


def describe(path):
    meta = json.loads(audio.run('ffprobe','-v','error','-select_streams','a:0',
        '-show_entries','stream=sample_rate,channels,codec_name:format=duration:format_tags=title,artist',
        '-of','json',str(path)).stdout)
    return dict(path=str(path.relative_to(ROOT)),sha256=audio.digest(path),metadata=meta)


def chroma(x):
    # Hann windows, peak-only bin voting. Avoid mistaking broadband noise for a chord.
    n = 16384
    blocks = np.lib.stride_tricks.sliding_window_view(x,n)[::4096]
    spec = np.abs(np.fft.rfft(blocks*np.hanning(n),axis=1)).mean(axis=0)
    f = np.fft.rfftfreq(n,1/SR)
    idx = np.where((f>65)&(f<1100)&(spec>np.roll(spec,1))&(spec>np.roll(spec,-1)))[0]
    pc = np.rint(69+12*np.log2(f[idx]/440)).astype(int)%12
    c = np.bincount(pc,weights=spec[idx],minlength=12)
    return c/max(c.sum(),1e-9)


def harmony(c, key=False):
    names = 'C C# D Eb E F F# G Ab A Bb B'.split()
    choices = []
    for root in range(12):
        for third, mode in [(3,'min'),(4,'maj')]:
            notes = [0,third,7]
            if key:
                notes += [2,5,8,10] if third==3 else [2,5,9,11]
            choices.append((sum(c[(root+i)%12] for i in notes)+.15*c[root],names[root]+mode))
    a,b = sorted(choices,reverse=True)[:2]
    return dict(estimate=a[1], margin=round(float(a[0]-b[0]),4))


def inspect(path, cfg):
    record = describe(path)
    x = audio.decode(path,length=float(record['metadata']['format']['duration'])+1)
    duration = len(x)/SR
    if duration < 60:
        raise ValueError('Source shorter than 60 seconds')
    lufs,tp = audio.measure(x)
    log = audio.run('ffmpeg','-hide_banner','-nostats','-f','f32le','-ar',str(SR),
        '-ac','2','-i','-','-af','ebur128','-f','null','-',data=audio.pcm(x)).stderr.decode()
    short = [float(s) for s in re.findall(r'\bS:\s*(-?[0-9.]+)',log)][29::10]
    bpm,phase,coherence,method = beat_grid(path,duration,cfg['study_bpm'])
    if coherence < .08:
        # A syncopated bass can emphasize 3:4. Re-estimate using cymbal transients.
        treble = audio.decode(path,length=duration+1,filters='highpass=f=5000').mean(axis=1)
        energy = np.sqrt((treble[:len(treble)//240*240].reshape(-1,240)**2).mean(axis=1))
        weight = np.maximum(0,np.diff(energy,prepend=0))
        freq = np.fft.rfftfreq(1048576,.005)*60
        spec = np.fft.rfft(weight,1048576)
        k = np.argmax(abs(spec)*(abs(freq-cfg['study_bpm'])<9))
        bpm = round(float(freq[k]),2)
        coherence = float(abs(spec[k])/max(weight.sum(),1e-9))
        if coherence < .1: raise ValueError('Ambiguous treble grid')
        phase = float((-np.angle(spec[k])/(2*np.pi)%1)*60/bpm)
        method = 'treble onset phase estimate'
    step = 60/bpm
    bass = audio.decode(path,length=duration+1,filters='lowpass=f=145').mean(axis=1)
    ticks = np.arange(phase,duration,step)
    power = [audio.rms(bass[round(t*SR):round((t+.11)*SR)]) for t in ticks if t<duration-.11]
    bar = cfg['downbeat_seconds']
    if bar is None:
        bar = float(ticks[np.argmax([np.mean(power[i::4]) for i in range(4)])])
    downbeats = np.arange(bar,duration,4*step)
    mid = x.mean(axis=1)
    presence = audio.decode(path,length=duration+1,filters='highpass=f=600,lowpass=f=3200')
    blocks = []
    for t in downbeats:
        if t+4*step>duration: break
        sl = slice(round(t*SR),round((t+4*step)*SR))
        c = chroma(mid[sl])
        blocks.append(dict(seconds=float(t),chroma=c.tolist(),chord=harmony(c),
            center_presence=audio.rms(presence[sl].mean(axis=1))))
    # Local tempo drift via low-frequency phase error, relative to global grid.
    flux = np.maximum(0,np.diff(np.sqrt(np.mean(bass[:len(bass)//240*240].reshape(-1,240)**2,axis=1)),prepend=0))
    t = np.arange(len(flux))/200
    if method.startswith('treble'):
        flux = weight
        t = np.arange(len(flux))/200
    drift = []
    for start in range(0,int(duration)-7,8):
        mask = (t>=start)&(t<start+8)
        z = np.sum(flux[mask]*np.exp(2j*np.pi*(t[mask]-phase)/step))
        drift.append(dict(seconds=start,phase_error_ms=float(np.angle(z)*step*1000/(2*np.pi)),
                          coherence=float(abs(z)/max(flux[mask].sum(),1e-10))))
    start = cfg['start']
    if start is None:
        def contrast(a):
            vals = [b['center_presence'] for b in blocks if a<=b['seconds']<a+60]
            return np.std(vals)*np.mean(vals)
        start = max([a for a in downbeats if a+60<=duration] or [0],key=contrast)
    i = round(start*SR)
    if i<0 or i+60*SR>len(x): raise ValueError('Window outside source')
    record.update(duration=duration,lufs=lufs,dbtp=tp,peak=float(np.max(abs(x))),
        short_lufs_3s_ending_at_3s_then_every_second=short,bpm=bpm,phase=phase,
        coherence=coherence,method=method,beats=ticks.tolist(),first_downbeat=bar,
        downbeat_method='manual' if cfg['downbeat_seconds'] is not None else 'weak bass accent heuristic',
        phase_drift=drift,bars=blocks,key=harmony(np.mean([b['chroma'] for b in blocks],axis=0),True),
        start=i/SR,pre_roll=0,stop=i/SR+60,
        limitations='Chords and key tentative. Center presence includes instruments. No identified lyrics or verified vocal boundaries.')
    return record,x[i:i+60*SR].copy()
