"""Two states of one instrument: a circling rim, a radiating set of partials."""
import numpy as np
from sources import SR,audio
from instruments import pan,fluid,organ
TAU=2*np.pi

def rim(hz,seconds,heat,seed,angle):
    t=np.arange(round(seconds*SR))/SR
    rng=np.random.default_rng(seed)
    phase=hz*t+.065*np.sin(2*np.pi*(3.35+.48*heat)*t)*np.minimum(1,t*2)
    # The glass loses its concentrated fundamental to higher partials with heat.
    y=np.zeros((len(t),2))
    for i,(r,w) in enumerate([(1,1),(1.004,.33),(2.002,.34),(2.72,.046),(3.003,.15),(4.12,.043),(5.01,.039)]):
        attack=.002+.076*(1-heat)**2+.007*i*heat
        decay=(.75-.36*heat)/(1+.21*i)
        freq=r*phase+heat*.032*i*(1-np.exp(-19*t))
        partial=np.sin(TAU*freq)*(1-np.exp(-t/attack))*np.exp(-t/decay)
        w*=1+heat*(min(i*.46,1.6)-.45)
        y+=(partial*w)[:,None]*pan(.58*np.sin(angle+.7*i))
    friction=np.convolve(rng.standard_normal(len(t)),np.hanning(19)/10,'same')
    y+=(.08*friction*np.exp(-t/.033)*np.minimum(1,t/.002))[:,None]
    y[-2400:]*=np.linspace(1,0,2400)[:,None]**2
    return y

def radiate(hz,beat,heat,seed):
    rng=np.random.default_rng(seed)
    y=np.zeros((round(SR*beat*4.7),2))
    events=[]
    for i,ratio in enumerate([1,1.5,2,3,2,1.5,1]):
        offset=round(SR*beat*(i*.5+heat*.17*np.sin(i*1.6)))
        duration=beat*(1.55-.35*heat)
        t=np.arange(round(SR*duration))/SR
        frequency=hz*ratio
        phi=TAU*frequency*t+.15*np.sin(TAU*t*3.4+i)
        placement=.79*np.cos(TAU*i/7+seed*.3)
        weight=.74**(i*.48)/ratio**.68
        v=np.sin(phi+rng.uniform(-.1,.1))*np.hanning(len(t))**(.75+heat)
        y[offset:offset+len(t)]+=(v*weight)[:,None]*pan(placement)
        events.append(dict(offset=offset,hz=frequency,pan=float(placement),amplitude=weight))
    return y,events

def bubble(beat,heat,direction):
    """A single trapped breath: glass doublet climbs as the vessel empties."""
    t=np.arange(round(beat*5.5*SR))/SR
    u=t/t[-1]
    z=u if direction else 1-u
    ratio=.5-.5*np.cos(np.pi*z)
    f=293.664768*(1+.004*np.sin(2*np.pi*4.7*t))*(1+.5*ratio**2)
    phase=TAU*np.cumsum(f)/SR
    w=np.sin(np.pi*u)**1.3
    y=np.zeros((len(u),2))
    for i in range(-3,4):
        # Partial phases focus, then drift apart again with the circulating breath.
        v=np.sin(phase+i*(1.4+.42*heat)*np.sin(TAU*u))
        y+=(v*w)[:,None]*pan(i*.23)
    return y


def pitch(target,chroma):
    candidate=np.arange(target-3,target+4)
    return int(candidate[np.argmax(chroma[candidate%12]-.052*abs(candidate-target))])

def atmosphere(x,v,beat,phase):
    m=len(x)//960
    def smooth(y,k):
        win=np.hanning(k*2+1)
        return np.convolve(np.pad(y,k,mode='edge'),win/win.sum(),'valid')
    def rms(y):return np.sqrt((y[:m*960].reshape(m,-1)**2).mean(axis=1))
    vocal=np.max(np.lib.stride_tricks.sliding_window_view(np.pad(rms(v),(11,9)),21),axis=1)
    mask=smooth(np.interp(vocal,[.001,.013,.043],[1,.51,.135]),9)
    bed=smooth(np.interp(rms(x),[0,.05,.14,.215],[0,.36,.79,1.06]),32)
    t=np.arange(len(x))/SR
    pulse=(t-phase)/beat
    duck=1-.37*np.exp(-((pulse-np.round(pulse))/.107)**2)
    out=np.interp(t,np.arange(m)*.02+.01,bed*mask)*duck
    return (out*np.interp(t,[0,1,t[-1]-1.75,t[-1]],[0,1,1,0])).astype('f')
