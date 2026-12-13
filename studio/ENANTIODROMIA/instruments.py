"""Pure NumPy event renderers. Each returns stereo floats, with no file I/O."""
import numpy as np

RATIOS = np.array([1, 1.004, 1.997, 2.015, 2.718, 3.011, 4.13, 5.41])
WEIGHTS = np.array([1, .39, .42, .19, .082, .15, .065, .033])


def level(x):
    return x / max(np.sqrt(np.mean(x*x)), 1e-9)


def pan(p):
    return np.sqrt([1-p, 1+p])


def organism(e, sr, dry=False):
    """Impulse response of eight damped modes with a split string doublet."""
    t = np.arange(round(sr*e['duration']))/sr
    if dry:
        impulse = np.sin(2*np.pi*e['hz']*t)*np.exp(-t/.012)
        return impulse[:,None]*pan(0)
    y = np.zeros((len(t), 2))
    for i, (f, w) in enumerate(zip(e['modes_hz'], WEIGHTS)):
        if f >= .45*sr:
            continue
        tau = e['decay']/(1+.34*i)
        bend = .0015*f*(1-np.exp(-32*t))
        v = np.sin(2*np.pi*(f*t+bend))*np.exp(-t/tau)
        y += (v*w*(1-.4*e['alpha'] if i>3 else 1))[:,None]*pan(
            e['pan']+(-1)**i*.38*e['width'])
    return y*(1-np.exp(-t[:,None]/e['attack']))


def organ(e, sr, dry=False):
    """Pink excitation through parallel constant-Q bandpass magnitude responses."""
    n = round(sr*e['duration'])
    rng = np.random.default_rng(e['seed'])
    f = np.fft.rfftfreq(n, 1/sr)
    pink = (f>115)*(f<4500)/np.sqrt(1+f)
    H = np.zeros_like(f)
    for center, weight in zip(e['bands_hz'], [1,.64,.36,.16]):
        r = f/center
        H += weight/(1+(e['q']*(r-1/np.maximum(r,1e-8)))**2)
    def wind():
        spec = np.fft.rfft(rng.standard_normal(n))
        return level(np.fft.irfft(spec*pink*(1 if dry else H), n))
    mid, side = wind(), wind()*.76*e['width']
    t = np.arange(n)/sr
    swell = np.sin(np.pi*t/e['duration'])**1.6
    return np.column_stack([mid+side, mid-side])*swell[:,None]


def vowel(hz, sr):
    """Nonverbal test excitation only. Rounded moving formants."""
    t = np.arange(sr)/sr
    phase = 2*np.pi*hz*t+.095*np.sin(2*np.pi*4.8*t)
    wave = np.zeros_like(t)
    for k in range(1, min(40, int(.44*sr/hz))):
        amp = .6/k
        for center, bw, gain in [(430+200*t,90,1),(1030,130,.49),(2390,170,.13)]:
            amp += gain*np.exp(-.5*((hz*k-center)/bw)**2)
        wave += np.sin(k*phase)*amp/np.sqrt(k)
    return level(wave*np.sin(np.pi*t)**.6)


def fluid(e, sr, source, dry=False):
    """Read inside a curated vowel only. Sustain by normalized overlap-add."""
    rng = np.random.default_rng(e['seed'])
    n = round(e['duration']*sr)
    if len(source) < .16*sr:
        raise ValueError('Provide at least 160 ms of isolated vowel')
    if dry:
        y = np.zeros((n,2))
        k = min(len(source),n)
        y[:k] = source[:k,None]*np.hanning(k)[:,None]
        return y
    out, norm = np.zeros((n,2)), np.zeros(n)
    hop = round(sr/e['density'])
    for at in range(0,n,hop):
        size = min(n-at,round(sr*rng.uniform(.066,.115)))
        ratio = 2**(np.clip(rng.normal(0,1),-2,2)*e['spread_cents']/1200)
        extent = len(source)-size*ratio-1
        start = extent*(.5+rng.uniform(-.47,.47)*e['width'])
        x = start+np.arange(size)*ratio
        i = x.astype(int)
        win = np.hanning(size)
        grain = (source[i]+(x-i)*(source[i+1]-source[i]))*win
        out[at:at+size] += grain[:,None]*pan(rng.uniform(-1,1)*e['width'])
        norm[at:at+size] += win**2
    return out/np.sqrt(np.maximum(.45,norm[:,None]))*np.hanning(n)[:,None]
