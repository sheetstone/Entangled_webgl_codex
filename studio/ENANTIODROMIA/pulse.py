from analysis import *
def pulse(path):
    x=audio.decode(path,length=270,filters="lowpass=f=145").mean(axis=1)
    y=np.maximum(0,np.diff(np.sqrt((x[:len(x)//240*240].reshape(-1,240)**2).mean(axis=1)),prepend=0))
    for i,j in [(0,len(y))]+[(k,k+6000) for k in range(0,len(y),6000)]:
        z=np.fft.rfft(y[i:j],524288)
        b=np.fft.rfftfreq(524288,.005)*60
        peaks=np.where((b>65)&(b<168)&(abs(z)>abs(np.roll(z,1)))&(abs(z)>abs(np.roll(z,-1))))[0]
        print(i/200,[(round(float(b[k]),3),round(float(abs(z[k])/y[i:j].sum()),3),round(float((-np.angle(z[k])/(2*np.pi)*60/b[k])%(60/b[k])),3)) for k in sorted(peaks,key=lambda p:-abs(z[p]))[:4]])
if __name__=='__main__':
    for p in (ROOT/'originals').glob('*.mp3'):
        print(p.name)
        pulse(p)
