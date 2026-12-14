from grid import *
for v in json.loads((OUT/'grid.json').read_text()):
    x=audio.decode(ROOT/v['file'],start=v['start']/R,length=33)[:v['n']].mean(1)
    p=OUT/(v['id']+'-voice.wav')
    vocal=audio.decode(p,length=33).mean(1) if p.exists() else x*0
    print(v['title'],len(x),len(vocal),np.round(20*np.log10(audio.rms(vocal)/audio.rms(x)+1e-8),2))
    names='C C# D Eb E F F# G Ab A Bb B'.split()
    pitches=[];act=[];contrast=[]
    for segment in np.array_split(x-vocal,8):
        z=np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(segment,8192)[::4096]*np.hanning(8192),32768)).mean(0)
        f=np.fft.rfftfreq(32768,1/R)
        peaks=(z>np.roll(z,1))&(z>np.roll(z,-1))&(f>95)&(f<1150)
        pc=np.bincount(np.round(69+12*np.log2(f[peaks]/440)).astype(int)%12,weights=z[peaks]**1.5,minlength=12)
        pitches.append('/'.join(names[i] for i in pc.argsort()[::-1][:3]))
        contrast.append(round(audio.rms(segment)*100))
    print(' '.join(pitches),contrast)
    print(''.join('·:+#'[np.searchsorted([.004,.02,.06],audio.rms(y))] for y in np.array_split(vocal,64)))
