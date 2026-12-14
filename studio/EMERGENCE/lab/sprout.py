"""Three notes after rain. A written countermelody for E06 take A."""
from flow import grid, rows, decode, vocal, follow, audio, OUT, R, np, fade, hz, save, pi, sp
from pathlib import Path
import struct
folder=OUT.parent/'sprout03'
# Pitch, entry in beats, gate, velocity. End the first question on the ninth.
seed=[67,70,74]
question=seed+[72,69]
bloom=question+[65,69,67]
summit=bloom+[70,74,77,74,67]
parts=[
 (seed,[.5,2,3.5],[1.23,1,2.6],[76,66,84]),
 (question,[8.5,10,11.5,13,14],[1.25,1,1.26,.74,1.57],[78,66,88,71,62]),
 (bloom,[16.5,18,19.5,21,22,23,23.5,24.5],[1.25,1,1.22,.76,.76,.39,.76,2.85],[74,66,87,70,62,58,63,84]),
 (summit,[32.5,34,35.5,37,38,39,39.5,40.5,41.5,42,43.5,44.5,46],
  [1.25,1,1.22,.76,.76,.39,.76,.77,.37,1.31,.83,1.18,1.88],
  [81,71,90,72,65,61,70,78,66,86,94,76,81]),
 (seed,[56.5,58,59.5],[1.24,1,2.64],[62,52,60])]
def felt(note,n,gate,vel):
    t=np.arange(n)/R
    # Paired tines and a slowly opening bowed fundamental. Release follows note-off.
    f=hz(note); u=vel/90
    a=2*pi*f*t
    env=np.exp(-np.maximum(0,t-gate)/.129)
    out=[]
    for sign in [-1,1]:
        phase=a*(1+sign*.00068)+.074*np.sin(2*pi*4.8*t)*np.minimum(1,t*2)
        y=np.zeros(n)
        for k,amp,life in [(1,1,.56),(2,.32,.30),(3,.17,.16),(4,.048,.095),(5,.045,.08)]:
            y+=amp*u**(.28*k)*np.exp(-t/life)*np.sin(k*phase*(1+.000056*(k*k-1))+.22*k)
        swell=(1-np.exp(-t/.18))*np.exp(-t/1.65)
        y+=.46*swell*(np.sin(phase)+.18*np.sin(2*phase+.4))
        out.append(y*(1-np.exp(-t/.007))*env*fade(n,.004)*u)
    return np.stack(out,1)*(392/f)**.52

def vlq(n):
    z=[n&127]
    while n>127:
        n>>=7;z.insert(0,128|(n&127))
    return bytes(z)
def midi(path,events,marks):
    # A tempo event per eighth note preserves local beat placement.
    seq=[]
    for k,d in enumerate(np.diff(marks)):
        seq.append((k*240,b'\xff\x51\x03'+round(2e6*d/R).to_bytes(3,'big')))
    for e in events:
        for k,v in [('beat',e['velocity']),('end',0)]:
            seq.append((round(e[k]*480),bytes([144,e['note'],v])))
    data=b'';last=0
    for t,msg in sorted(seq):
        data+=vlq(t-last)+msg;last=t
    data+=b'\x00\xff\x2f\x00'
    path.write_bytes(b'MThd'+struct.pack('>IHHH',6,0,1,480)+b'MTrk'+struct.pack('>I',len(data))+data)

def render():
    v=rows[4];x=decode(v);lead=vocal(v);marks=grid(x)
    at=lambda beat:round(np.interp(beat*2,np.arange(129),marks))
    y=np.zeros_like(x);events=[]
    assert [len(p[0]) for p in parts]==[3,5,8,13,3]
    for notes,beats,gates,vels in parts:
        assert notes[:3]==seed
        for note,b,g,vel in zip(notes,beats,gates,vels,strict=True):
            s=at(b);off=at(b+g);n=min(len(x)-s,off-s+round(.66*R))
            y[s:s+n]+=felt(note,n,(off-s)/R,vel)
            events.append(dict(sample=s,beat=b,end=b+g,frames=n,note=note,velocity=vel,phrase=len(notes)))
    # Small stereo room with no added repeats.
    rng=np.random.default_rng(305813)
    for i in range(2):
        t=np.arange(R)/R
        ir=rng.normal(size=R)*np.exp(-t/.18)*(1-np.exp(-t/.04))*(t>.024)
        ir*=.15/np.linalg.norm(ir)
        m=1<<(len(x)+R).bit_length()
        y[:,i]+=np.fft.irfft(np.fft.rfft(y[:,i],m)*np.fft.rfft(ir,m),m)[:len(x)]
    y*=np.interp(follow(lead),[.002,.03,.08],[1,.5,.12])[:,None]
    y*=audio.rms(x)*audio.gain(-17.5)/audio.rms(y)
    env=fade(len(x),.055)[:,None];dry=x*env;stem=y*env
    group={'Original':dry,'Duet':dry+stem,'Solo':stem}
    levels={k:audio.measure(a) for k,a in group.items()}
    target=min(-15,*[l-p-1.4 for l,p in levels.values()])
    qa={}
    folder.mkdir()
    audio.save(folder/'Stem.wav',stem)
    for k,a in group.items():
        gain=target-levels[k][0]
        path=folder/(k+'.wav')
        audio.save(path,a*audio.gain(gain))
        test=audio.decode(path,length=32)
        l,p=audio.measure(test)
        assert test.shape==x.shape and abs(l-target)<.1 and p<=-1
        qa[k]=dict(lufs=l,peak=p,gain=gain)
    print(qa,flush=True)
    midi(folder/'Three Notes After Rain.mid',events,marks)
    save(folder/'score.json',dict(events=events,half_beats=marks.tolist(),levels=qa,source=v))
    save(folder/'grid.json',[dict(v,title='Three Notes After Rain')])
    for k in group:
        sp.run(['ffmpeg','-v','error','-n','-i',folder/(k+'.wav'),'-c:a','aac','-b:a','320k',folder/(k+'.m4a')],check=True)
if __name__=='__main__':render()
