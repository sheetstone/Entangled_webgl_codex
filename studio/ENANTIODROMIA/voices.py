from analysis import *
def read(name):
    return audio.decode(ROOT/f'exports/separation/{name}.wav',length=265).mean(axis=1)
def scan(x,start=0,end=260,hop=.2):
    for t in np.arange(start,min(end,len(x)/SR-.12),hop):
        y=x[round(t*SR):round((t+.12)*SR)]
        z=abs(np.fft.rfft(y*np.hanning(len(y)),24000))
        peak=np.where((z[1:-1]>z[:-2])&(z[1:-1]>z[2:]))[0]+1
        peak=sorted(peak,key=lambda k:-z[k])[:4]
        bands=[np.linalg.norm(z[i:j]) for i,j in [(45,150),(150,300),(300,500),(500,900),(900,2000)]]
        if audio.rms(y)>.002: print('%.2f %3d'%(t,20*np.log10(audio.rms(y))),[round(k*2) for k in peak],[int(20*np.log10(b/max(bands)+1e-6)) for b in bands])
if __name__=='__main__':
    for p in sorted((ROOT/'exports/separation').glob('*.wav')):
        x=read(p.stem)
        print(p.name,len(x)/SR)
        for k in range(0,260,20):
            print(k,' '.join(str(round(20*np.log10(1e-7+audio.rms(x[i*SR:(i+1)*SR])))) for i in range(k,k+20) if i*SR<len(x)))
