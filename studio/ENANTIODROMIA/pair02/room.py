"""The Infinite Room. A bounded network of four sympathetic resonators."""
import numpy as np
from sources import ROOT,source,audio,json,SR,selected
from pair import match,dump,N
from instruments import organ,pan


def pitch_set(bar,up):
    # G3 to D4, varied to fit the current two-bar pitch profile.
    targets=[55,62,60,58] if up else [62,55,57,58]
    out=[]
    for note in targets:
        choices=np.arange(note-2,note+3)
        freq=bar[choices%12]-.048*abs(choices-note)
        out.append(int(choices[np.argmax(freq)]))
    return out

def room(freq,beat,diffuse,rng,reverse):
    # Each arrival transfers some energy to two neighbors. The graph and its
    # time constants are bounded, so history cannot accumulate without limit.
    sr=SR
    length=round(beat*6.75*sr)
    arrivals=[(0,0,1.)]
    steps=[.5,.5,1.5,1.]
    transfers=[]
    for depth in range(7):
        nxt=[]
        for node,at,mag in arrivals:
            if at>5.6 or mag<.009:continue
            transfers.append([node,round(at*beat*sr),mag])
            scale=1-.65*diffuse
            delay=steps[node]*scale
            nxt.append(((node+1)%4,at+delay,mag*(.64+.12*diffuse)))
            nxt.append(((node+2)%4,at+delay*1.53,mag*(.12+.23*diffuse)))
        arrivals=nxt
    y=np.zeros((length,2))
    for node,hz in enumerate(freq):
        impulses=np.zeros(length)
        for key,i,w in transfers:
            if node==key:impulses[i]+=w
        t=np.arange(length)/sr
        tau=(.105+.66*diffuse)*(1+.11*node)
        body=sum(amp*np.sin(2*np.pi*hz*ratio*t)*np.exp(-t*(1+.55*k)/tau)
              for k,(ratio,amp) in enumerate([(1,1),(1.006,.31),(2.009,.34),(2.76,.1),(4.07,.08)]))
        mallet=np.convolve(rng.normal(size=1800),np.hanning(15)/np.sqrt(5.25),'same')
        body[:1800]+=(1-diffuse)*.13*mallet*np.exp(-t[:1800]/.003)
        body*=1-np.exp(-t/(.0008+.12*diffuse**3))
        size=1<<(length*2-1).bit_length()
        mono=np.fft.irfft(np.fft.rfft(impulses,size)*np.fft.rfft(body,size),size)[:length]
        pos=[-.07,.55,-.59,.15][node]*(.4+.6*diffuse)
        y+=mono[:,None]*pan(-pos if reverse else pos)
    y[-9600:]*=np.linspace(1,0,9600)[:,None]**2
    return y,transfers

def arrange(name,first,out):
    up=name=='Thunder'
    a=json.loads((ROOT/f'exports/analysis/{name}.json').read_text())
    p=source(name)
    assert a['sha256']==audio.digest(p)
    beat=60/a['bpm']
    start=round(a['bars'][first]['seconds']*SR)
    bed=audio.decode(p,length=270)[start:start+N]
    voice=audio.decode(ROOT/f'exports/separation/{name}.wav',length=270)[start:start+N]
    assert len(bed)==len(voice)==N
    rms=np.sqrt((voice.reshape(-1,960,2)**2).mean(axis=(1,2)))
    peaks=np.max(np.lib.stride_tricks.sliding_window_view(np.pad(rms,(10,7)),18),axis=1)
    block=np.interp(peaks,[.002,.015,.045],[1,.56,.15])
    block=np.convolve(np.pad(block,8,mode='edge'),np.hanning(17)/8,'valid')
    mask=np.interp(np.arange(N),np.arange(len(block))*960+480,block)
    t=np.arange(N)/SR
    mask*=1-.38*np.exp(-((t/beat-np.round(t/beat))/.112)**2)
    mask*=np.interp(t,[0,.24,58.6,60],[0,1,1,0])
    wood=np.zeros_like(bed)
    air=np.zeros_like(bed)
    events=[]
    for j in range(16):
        k=first+j*2
        bars=a['bars'][k:k+2]
        chroma=np.mean([b['chroma'] for b in bars],axis=0)
        midis=pitch_set(chroma,up)
        hz=[440*2**((m-69)/12) for m in midis]
        u=j/15
        f=.5-.5*np.cos(np.pi*u)
        if not up:f=1-f
        # One answering gesture in the opposite direction before the final cadence.
        if j==10:f=1-f
        pos=round((j*8+[.5,1.75,1.,.5][j%4])*beat*SR)
        seed=3400+j
        rng=np.random.default_rng(seed)
        y,tr=room(hz,beat,f,rng,not up)
        g=dict(duration=beat*(2.6+3.6*f),q=19-13*f,width=.2+.72*f,seed=seed,
               bands_hz=[hz[0],hz[1],2*hz[0],2*hz[1]])
        z=organ(g,SR)
        # Tune each air response to the exact modes struck in the network.
        scale=[1,.72,.84,.96][j%4]
        y*=scale*(1-.48*f)/np.max(abs(y))
        z*=scale*(.05+.84*f**1.8)/np.max(abs(z))
        i=pos+round((.95 if up else -.48)*beat*SR)
        for dest,s,x in [(wood,pos,y),(air,i,z)]:
            stop=min(N,s+len(x))
            dest[s:stop]+=x[:stop-s]
        events.append(dict(id=j,sample=pos,seconds=(start+pos)/SR,bar=k,alpha=float(f),
            notes=midis,frequencies=hz,air_sample=i,noise=g,transfers=tr))
    for bus in [wood,air]:bus*=mask[:,None]
    factor=audio.rms(bed)*audio.gain(-13)/audio.rms(wood+air)
    for bus in [wood,air]:bus*=factor
    wet=wood+air
    report=dict(schema_version='1.0',source=selected[name]['id'],sha256=a['sha256'],
        start_sample=start,sample_rate=SR,bpm=a['bpm'],first_bar=first,events=events,
        transfer_columns=['node','sample_from_event','energy_amplitude'],mask_20ms=block.tolist(),
        wet_gain=float(factor),wet_peak=float(abs(wet).max()))
    dump(out/f'{name}_timeline.json',report)
    for key,x in [('Room',wood),('Air',air),('Solo',wet)]:
        assert np.isfinite(x).all() and abs(x).max()<1
        audio.save(out/'stems'/f'{name}_{key}.wav',x)
    print(name,start/SR,report['wet_peak'],flush=True)
    return {name+'_Original':bed,name+'_Integrated':bed+wet*audio.gain(-6),name+'_Transformed':bed+wet}

if __name__=='__main__':
    windows=json.loads((ROOT/'windows.json').read_text())
    out=ROOT/'exports/room01'
    (out/'stems').mkdir(parents=True)
    mixes={}
    for name,first in windows.items():
        mixes.update(arrange(name,first,out))
    stats=match(out,mixes)
    dump(out/'measurements.json',stats)
    for key,data in stats.items():print(key,data['lufs'],data['dbtp'])
