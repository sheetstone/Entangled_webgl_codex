from sources import *
for f in (OUT).glob('*analysis.json'):
    a=read(f)
    name=f.name.split('_')[0]
    p=OUT/f'separation/{name}.wav'
    v=audio.decode(p,length=270).mean(axis=1) if p.exists() else None
    print(name)
    for i in range(0,len(a['bars']),4):
        bs=a['bars'][i:i+4]
        t=bs[0]['seconds']
        act=''
        if v is not None:
            for s in np.arange(t,t+7.45,.5):
                y=v[round(s*SR):round((s+.5)*SR)]
                if len(y):act+='.#X'[int(np.searchsorted([.009,.03],audio.rms(y)))]
        print(i,round(t,2),' '.join(''.join('CcDdEFfGgAaB'[k] for k in np.argsort(b['chroma'])[::-1][:3]) for b in bs),act)
    if v is None:continue
    candidates=[]
    for j in range(0,len(v)-19200,4800):
        y=v[j:j+19200].reshape(4,-1)
        e=np.sqrt((y**2).mean(axis=1))
        if min(e)<.014:continue
        z=abs(np.fft.rfft(y*np.hanning(4800),24000,axis=1))
        peaks=np.argmax(z,axis=1)*2
        hz=int(np.median(peaks))
        if np.ptp(peaks)>13 or not 90<hz<445: continue
        ratio=np.linalg.norm(z[:,500:1800])/np.linalg.norm(z)
        candidates.append((min(e)/(1+np.std(peaks)),j/SR,hz,round(float(ratio),3)))
    used=[]
    for score,t,hz,r in sorted(candidates,reverse=True):
        if min([abs(t-u) for u in used]+[5])>1.5:
            print(t,hz,r)
            used.append(t)
        if len(used)>16:break
