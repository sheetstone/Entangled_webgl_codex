"""Memory sampler. Times in beats, slice offsets in 48 kHz samples."""
from grid import *
from pilot import fade,euclidean
from functools import lru_cache
import subprocess as sp
from math import sin,cos,pi
rows=json.loads((OUT/'grid.json').read_text())
def decode(v):
    return audio.decode(ROOT/v['file'],start=v['start']/R,length=34)[:v['n']]
def vocal(v):return audio.decode(OUT/(v['id']+'-voice.wav'),length=34)[:v['n']]
def band(x,lo,hi):
    # Padded, zero-phase passband for cuts. Low end of the bed always bypasses editing.
    z=np.pad(x,((4096,4096),(0,0)))
    f=np.fft.rfftfreq(len(z),1/R)
    h=(1+(lo/np.maximum(f,1))**10)**-.5*(1+(f/hi)**10)**-.5
    return np.fft.irfft(np.fft.rfft(z,axis=0)*h[:,None],len(z),axis=0)[4096:-4096].astype('f')
def tap(x,delay):
    return np.pad(x,((delay,0),(0,0)))[:len(x)]
def follow(x):
    n=len(x)//960
    y=np.sqrt(np.mean(x[:960*n].reshape(n,-1)**2,axis=1))
    y=np.convolve(np.pad(y,7,mode='edge'),np.hanning(15)/7,'valid')
    return np.interp(np.arange(len(x)),np.arange(n)*960+480,y)
def hz(m):return 440*2**((m-69)/12)
def midi(f):return 69+12*np.log2(f/440)
def focus(x,lo=140):
    # Choose a locally prominent narrow peak, not an inferred chord or sung word.
    z=abs(np.fft.rfft(x*np.hanning(len(x)),32768))
    f=np.fft.rfftfreq(32768,1/R)
    k=np.argmax(z*((f>lo)&(f<790)))
    return float(f[k]),float(z[k]/(np.linalg.norm(z)+1e-9))
def extract(i):
    v=rows[i];voice=vocal(v)
    bed=band(decode(v)-voice,175,5700)
    beat=v['n']/64
    found=[]
    for material,signal in [('voice',voice),('tone',bed)]:
        picks=[]
        for b in np.arange(.25,63,.25):
            start=round(b*beat)
            sample=signal[start:start+11520].mean(1)
            rms=audio.rms(sample)
            if rms<(.013 if material=='voice' else .008):continue
            freq,q=focus(sample,105 if material=='voice' else 165)
            if freq<130 or freq>720:continue
            freq1,_=focus(sample[:5760],105 if material=='voice' else 165)
            freq2,_=focus(sample[5760:],105 if material=='voice' else 165)
            stable=abs(freq1-freq2)<6
            rank=q*min(rms,.085)**.44*(1 if stable else .35)
            picks.append((rank,start,freq))
        for rank,start,freq in sorted(picks,reverse=True):
            if any(abs(start-e['start'])<R*1.3 for e in found if e['kind']==material):continue
            found.append(dict(kind=material,start=start,peak=freq,track=i))
            if sum(e['kind']==material for e in found)==3:break
    return found
@lru_cache(maxsize=64)
def fetch(track,kind,start):
    v=rows[track]
    # Cache only short cuts, including neighboring material for longer tape moves.
    p=OUT/(v['id']+'-voice.wav')
    y=audio.decode(p,start=start/R,length=1.6)
    if kind=='tone':
        x=audio.decode(ROOT/v['file'],start=(v['start']+start)/R,length=1.6)
        y=x[:len(y)]-y
    return band(y,145 if kind=='tone' else 110,5200).mean(1)
def tape(x,n,speed,reverse):
    index=np.arange(n)*speed
    if reverse:index=index[::-1]
    return np.interp(index,np.arange(len(x)),x,right=0)
def cloud(x,n,speed,reverse,rng):
    # Freeze a 210 ms vowel/tone with cascaded overlapping reads.
    pool=x[:10080]
    result=np.zeros(n)
    size=min(round(.083*R),int((len(pool)-1)/speed))
    w=np.hanning(size)
    for j in range(0,n,size//4):
        m=min(size,n-j)
        index=rng.uniform(0,len(pool)-size*speed)+np.arange(m)*speed
        if reverse:index=len(pool)-1-index
        result[j:j+m]+=w[:m]*np.interp(index,np.arange(len(pool)),pool)
    return result

class Sampler:
    def __init__(self,i,bank):
        self.i=i;self.v=v=rows[i];self.bank=bank;self.beat=v['n']/64
        self.x=decode(v);self.voice=vocal(v)
        self.body=band(self.x-self.voice,190,8600)
        self.fg=np.zeros_like(self.x);self.edits=np.zeros_like(self.x)
        self.events=[];self.control={}
    def pick(self,num=0,kind='tone',track=None):
        pool=self.bank[self.i if track is None else track]
        opts=[e for e in pool if e['kind']==kind] or pool
        return opts[num%len(opts)]
    def at(self,b,d,src,amp,pan=0,rate=1.,note=None,rev=False,freeze=False,shape='pluck',cents=0):
        start=round(b*self.beat)
        n=min(round(d*self.beat),len(self.x)-start)
        if n<800 or start<0:return
        if note is not None:
            rate=hz(note)/src['peak']
            while rate>2.15:rate*=.5
            while rate<.55:rate*=2
        rate*=2**(cents/1200)
        seed=1131+len(self.events)+self.i*10000
        x=fetch(src['track'],src['kind'],src['start'])
        if not freeze:n=min(n,int(len(x)/rate))
        if n<800:return
        y=cloud(x,n,rate,rev,np.random.default_rng(seed)) if freeze else tape(x,n,rate,rev)
        u=np.arange(n)/n
        env={'pluck':np.exp(-3.3*u),'breath':np.sin(pi*u)**1.45,'inhale':u**1.6,'cut':np.ones(n)}[shape]
        y*=env*fade(n,min(.018,n/R*.17))
        y*=amp/max(audio.rms(y),np.max(abs(y))*.16,1e-5)
        self.fg[start:start+n]+=y[:,None]*np.sqrt([1-pan,1+pan])
        self.events.append(dict(sample=start,frames=n,beat=b,source=src,rate=rate,backwards=bool(rev),freeze=freeze,pan=pan,amp=amp,shape=shape,seed=seed))
    def cut(self,b,srcbeat,d,rate,rev,amount):
        # Subtract and replace a portion of the accompaniment. The kick and lead bypass.
        n=round(d*self.beat);s=round(b*self.beat);src=round(srcbeat*self.beat)
        y=self.body[src:src+int(n*rate)+2]
        take=np.stack([tape(z,n,rate,rev) for z in y.T],1)
        dest=self.body[s:s+n]
        gain=min(1.35,audio.rms(dest)/max(audio.rms(take),1e-5))
        self.edits[s:s+n]+=fade(n,.017)[:,None]*amount*(take*gain-dest)
        self.events.append(dict(sample=s,frames=n,beat=b,from_sample=src,rate=rate,backwards=bool(rev),replace=amount,match=gain))
    def finish(self):
        t=np.arange(len(self.x))/self.beat
        lead=follow(self.voice)
        headroom=np.interp(lead,[.002,.016,.056,.11],[1,.82,.41,.27])
        duck=1-.64*np.exp(-((t-np.round(t))/.115)**2)
        y=band(self.fg,165,7800)
        left,right=[tap(y[:,::-1],round(x*self.beat)) for x in [.75,1.5]]
        y=(y+.205*left+.096*right[:,::-1])*duck[:,None]
        y*=headroom[:,None]
        # Soft cap isolated peaks. Calibrate the instrument separately from substitution.
        g=audio.rms(self.x)*audio.gain([-15,-15,-14,-15,-14.5,-15,-16,-14][self.i])/max(audio.rms(y),1e-8)
        y=.23*np.tanh(g*y/.23)
        self.edits*=np.sqrt(headroom[:,None])
        return y,self.edits,g
