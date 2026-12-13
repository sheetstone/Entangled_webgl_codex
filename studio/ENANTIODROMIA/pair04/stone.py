"""The same set of modes, first stacked and then released across the stereo field."""
from sources import SR,np,audio,ROOT,sys
sys.path.append(str(ROOT.parent/'pair03'))
from glass import atmosphere,pitch
from instruments import fluid,organ,pan
TAU=np.pi*2

def strike(hz,duration,openness,seed,position):
    rng=np.random.default_rng(seed)
    t=np.arange(round(duration*SR))/SR
    y=np.zeros((len(t),2))
    for i,(r,w) in enumerate([(1,1),(1.002,.34),(2.01,.31),(2.756,.18),(4.108,.075),(5.41,.038)]):
        # A short pitch relaxation from impact followed by sympathetic beating.
        bend=.061*(1-np.exp(-28*t))
        phase=TAU*r*(hz*t+bend+.012*openness*np.sin(19*t))
        attack=.003+i*.001+.024*openness
        env=(1-np.exp(-t/attack))*np.exp(-t*(2.8+i*1.37)/(1+openness*2.4))
        y+=(w*env*np.sin(phase))[:,None]*pan(position+.09*np.cos(i))
    y+=(rng.normal(size=len(t))*.098*np.exp(-t/.012)*np.minimum(1,t/.001))[:,None]
    y[-1500:]*=np.linspace(1,0,1500)[:,None]**2
    return y

def flight(notes,beat,amount,seed,lake):
    # The intervals between successive contacts shrink on the lake, reverse on the ridge.
    gaps=np.array([1.5,1,.75,.5])
    if not lake:gaps=gaps[::-1]
    y=np.zeros((round(beat*6*SR),2));hits=[]
    for i,b in enumerate(np.r_[0,np.cumsum(gaps)]):
        k=round(b*beat*SR)
        j=i if lake else 4-i
        pos=(i-2)*(.13+.24*amount)
        hz=notes[[0,1,2,3,1][j]]*(2 if j>=3 else 1)
        a=.78**j
        hit=strike(hz,beat*2,amount,seed+i,pos)
        y[k:k+len(hit)]+=hit*a
        hits.append(dict(offset=k,pan=pos,hz=hz,amplitude=a))
    return y,hits
