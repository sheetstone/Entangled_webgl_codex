from pieces import *
def run(i,bank):
    s=Sampler(i,bank);pieces[i](s)
    wet,edits,g=s.finish()
    folder=OUT/f'{i+1:02d}'
    folder.mkdir(exist_ok=False)
    x=s.x;env=fade(len(x),.055)[:,None]
    # Calibrate independently so even solo playback remains clean.
    mixes={'Original':x*env,'Recomposed':(x+wet+edits)*env}
    levels=[audio.measure(y) for y in mixes.values()]
    target=min(-15,*[l-p-1.6 for l,p in levels])
    qa={}
    for (name,y),(l,p) in zip(mixes.items(),levels):
        gain=target-l
        audio.save(folder/(name+'.wav'),y*audio.gain(gain))
        qa[name]=dict(gain=gain,lufs=l+gain,dbtp=p+gain)
    delta=(wet+edits)*env
    for name,y in [('Instrument',wet*env),('Edit',edits*env),('Difference',delta)]:
        if np.max(abs(y))>0:audio.save(folder/(name+'.wav'),y)
    save(folder/'score.json',dict(source=s.v,instrument=pieces[i].__name__,events=sorted(s.events,key=lambda e:e['sample']),controls=s.control,
        layer_gain=float(g),sample_rate=R,measurements=qa))
    print(i+1,len(s.events),round(target,2),round(20*np.log10(audio.rms(delta)/audio.rms(x)),1),round(float(abs(delta).max()),3),flush=True)
if __name__=='__main__':
    bank=json.loads((OUT/'bank.json').read_text()) if (OUT/'bank.json').exists() else [extract(i) for i in range(8)]
    save(OUT/'bank.json',bank)
    for i in range(8):run(i,bank)
