"""Variation plans in seconds, entrance search on a 4-beat grid, inner writing in beats."""
from map_song import *
sys.path.insert(0,str(root/'lab'))
from ensemble import instrument
from counterpoint import compose
import math
# Planned entrance, phrase count (two bars each), orchestration.
plans={
1:[(6,2,'seed'),(25,4,'mirror'),(88,3,'bass'),(113,4,'answer'),(145,3,'air'),(168,5,'canon'),(204,5,'summit'),(233,3,'home')],
2:[(8,2,'seed'),(28,4,'bass'),(57,3,'air'),(82,5,'answer'),(108,2,'mirror'),(165,3,'air'),(184,5,'canon'),(211,4,'summit'),(237,2,'home')],
3:[(6,3,'seed'),(31,4,'answer'),(58,3,'bass'),(80,5,'canon'),(109,3,'air'),(131,5,'mirror'),(159,4,'summit'),(221,3,'answer'),(239,2,'home')],
4:[(5,2,'air'),(22,4,'seed'),(46,4,'bass'),(74,5,'mirror'),(144,3,'answer'),(165,4,'air'),(190,6,'canon'),(220,4,'summit'),(242,2,'home')],
5:[(8,2,'seed'),(27,3,'bass'),(50,4,'answer'),(149,3,'air'),(204,5,'summit'),(234,3,'home')],
6:[(7,2,'seed'),(28,4,'mirror'),(57,4,'canon'),(82,3,'bass'),(105,4,'air'),(133,6,'answer'),(161,2,'seed'),(212,5,'summit'),(238,2,'home')],
7:[(6,3,'air'),(25,4,'seed'),(52,4,'answer'),(78,4,'bass'),(108,4,'mirror'),(136,4,'air'),(159,6,'canon'),(229,4,'summit'),(246,1,'home')],
8:[(5,3,'seed'),(27,3,'bass'),(51,4,'mirror'),(79,5,'answer'),(110,3,'air'),(132,6,'canon'),(206,5,'summit'),(234,4,'reprise'),(257,2,'home')]}
# Root and allowed pitch classes. Chord scoring uses local audio, not track-wide pitch alone.
scales={1:[10,0,2,3,5,7,9],2:[4,6,7,9,11,0,2],3:[7,9,10,0,2,3,5],
        4:[3,5,7,8,10,0,2],5:[7,9,10,0,2,3,5],6:[7,9,10,0,2,3,5],
        7:[4,6,7,9,11,0,2],8:[7,9,10,0,2,3,5]}
palettes={
1:['vibes','reed','felt','glass'],2:['glass','bow','felt','silk'],
3:['vibes','wood','silk','felt'],4:['reed','bow','glass','felt'],
5:['felt','bow','glass','felt'],6:['vibes','bow','felt','glass'],
7:['silk','wood','reed','felt'],8:['felt','bow','glass','vibes']}
def theme(i):
    return ['','Windows','Two Drops','Three and Five','One Breath','Three Notes After Rain','Infinity','Orbit','Gathering'][i]
def anchors(i):
    tags=['05a','05b','05c'] if i==5 else [f'{i:02d}']
    return [(tag,load(lab/tag/'score.json')) for tag in tags]
class Composer:
    def __init__(self,i,data,vocal):
        self.i=i;self.data=data;self.b=np.array(data['beats']);self.scale=scales[i]
        self.ch=np.array(data['chroma']);self.vol=np.array(data['rms'])
        self.lead=np.array([audio.rms(vocal[s:t]) for s,t in zip(self.b,np.r_[self.b[1:],data['n']])])
        self.events=[];self.sections=[];self.reserved=[];self.trace=[]
        for tag,a in anchors(i):
            start=a['source']['start'];end=start+a['source']['n']
            self.reserved.append((start,end))
            self.sections.append(dict(start=start,end=end,mode='chamber',tag=tag,notes=len(a['events'])))
        self.model=compose('07')[1]['lorenz'] if i==7 else []
    def at(self,t):return round(np.interp(t,np.arange(len(self.b)),self.b))
    def fit(self,k):
        # Compare a small set of tonal triads. Avoid claiming a bass-only root as a chord.
        sl=slice(k,k+4)
        bass,mid=self.ch[sl].mean(0)
        options=[]
        for r in self.scale:
            for third in (3,4):
                pitches=[r,(r+third)%12,(r+7)%12]
                if pitches[2] not in self.scale:continue
                if pitches[1] not in self.scale and not (self.i==7 and r in (4,11) or self.i==2 and r==11 or self.i in (6,8) and r==2):continue
                val=(.41*bass[r]+mid[r]+.85*mid[pitches[1]]+.76*mid[pitches[2]]
                     +.045*(pitches[1] in self.scale))
                options.append((val,pitches))
        return max(options)[1]
    def choose(self,sec,count):
        best=[]
        for k in range(self.data['anchor']%4,len(self.b)-count*8-1,4):
            a,b=self.b[k],self.b[k+count*8]
            dist=abs(a/R-sec)
            if dist>7 or a<R or b>self.data['n']-.8*R:continue
            if any(a<end+R and b>start-R for start,end in self.reserved):continue
            voice=self.lead[k:k+count*8];level=self.vol[k:k+count*8]
            loss=.054*dist+np.mean(np.minimum(voice/.055,1))+.17*np.mean(level<.05)
            best.append((loss,k))
        return min(best)[1] if best else None
    def add(self,part,voice,k,notes,times,gate,vel,role,**extras):
        assert len(notes)==len(times)
        if voice=="silk":extras.setdefault("index",.18)
        for j,(note,t) in enumerate(zip(notes,times)):
            length=min(gate,.88*(times[j+1]-t)) if j+1<len(times) else min(gate,8-t)
            s=self.at(k+t);off=self.at(k+t+length)
            if off-s<.065*R:continue
            self.events.append(dict(sample=s,gate=off-s,frames=min(off-s+int(.7*R),self.data['n']-s),
               beat=k+t,end=k+t+length,part=part,voice=voice,role=role,note=int(note),
               velocity=round(vel*[1,.81,.95,.76,.89,.78,.87,.8][j%8]),**extras))
    def phrase(self,k,j,n,mode):
        i=self.i;ch=self.fit(k);second=self.fit(k+4)
        def close(pc,target):return int(pc+12*round((target-pc)/12))
        r=close(ch[0],65);third=(ch[1]-ch[0])%12
        if r<61:r+=12
        a,b,c=r,r+third,r+7
        d=close(second[0],66);f=close(second[2],69)
        # Select scalar neighbours by register rather than chromatic clipping.
        up=lambda x:min(p for p in range(x+1,x+5) if p%12 in self.scale)
        down=lambda x:max(p for p in range(x-4,x) if p%12 in self.scale)
        u,l,m,h=palettes[i]
        airy=mode in ('air','home')
        leadBass=mode=='bass' or (mode=='mirror' and j%2==1)
        strong=mode in ('summit','canon','reprise')
        voice=l if leadBass else h if airy else m if mode in ('answer','mirror') else u
        part='Lower' if leadBass else 'Upper'
        octave=-12 if leadBass else 12 if mode=='air' and r<=66 else 0
        vel=84 if strong else 73 if mode!='home' else 66
        def sing(notes,times,gate=1.55,**kwargs):
            if mode=='seed' and j==0:notes=notes[:3];times=times[:3]
            if mode=='home' and j==n-1:notes=notes[:1];times=[.5];gate=4.5
            self.add(part,voice,k,[p+octave for p in notes],times,gate,vel,mode,**kwargs)
        def reply(notes,times,gate=1.45,voice2=None,amp=65):
            if mode in ('seed','home') or (not strong and j%2==0):return
            if leadBass:self.add('Upper',h,k,[p+12 for p in notes],times,gate,amp,mode)
            else:self.add('Lower',voice2 or l,k,notes,times,gate,amp,mode)
        if i==1:
            # Exact major cell, transferred to a relative major above minor harmony.
            x=r if third==4 else b
            sing([x,x+4,x+7,x+5],[.5,2,3,4.5],1.85)
            reply([x-5,x-9,x-12,x-10],[2.5,4,5.5,6.5],1.25)
        elif i==2:
            # Neighbouring frequencies approach unison over each return.
            split=round(1.12*(1-j/max(1,n-1)),4)
            sing([c,a+12,down(a+12),f,d],[.5,2,3.5,5,6],1.9,split=split)
            reply([a-12,c-12,d],[0,3,5.5],2.3)
        elif i==3:
            sing([a,c,b],[0,1.5,3],.96)
            if mode not in ('home','seed') or j:
                self.add('Upper',h if leadBass else u,k,[d,close(second[1],69),f,d+12,f],
                         [4,5,5.5,6.5,7],.78,71,mode)
            if strong:reply([d-12,f-12,d-12],[4,5.5,7],.74)
        elif i==4:
            t=round(self.sync[j]*4)*.5
            sing([c,up(c),c,close(second[1],69)],[t,2+t,3.5+t,5.5+t*.5],1.42)
            reply([a-12,c-12,d,f-12],[0,2,3.5,5.5],1.75)
        elif i==5:
            count=[3,5,8,5,3][j%5]
            sing([67,70,74,72,69,65,69,67][:count],[.5,2,3.5,5,6,6.5,7,7.5][:count],1.67)
            reply([b-12,a-12,d-12,f-12],[0,2.5,4,6],1.95)
        elif i==6:
            sing([a,c,b,up(a)],[0,1.5,2.5,4],1.55)
            reply([a-12,c-12,b-12,up(a)-12],[0,2.25,3.75,6],1.93)
            if strong or mode=='mirror':
                self.add('Middle','felt',k,[d+12,f+12,close(second[1],79),up(d)+12],[4.5,5.25,5.75,6.5],.62,55,mode)
        elif i==7:
            q=self.model[(k//8)%len(self.model)]
            peak=[down(r+12),r+12,up(r+12)][int(np.clip(q[2]//12,0,2))]
            sing([a,c,peak,f,up(d)],[.5,2,3.5,5,6.5],1.26,index=float(.24+.2*np.tanh(q[0]/9)))
            reply([a-12,c-12,d,f-12],[0,2.5,4,6],1.38)
        elif i==8:
            t1,t2,t3=(np.round(self.offsets[j])*.5).tolist()
            if mode=='reprise':
                # The contour of Rain passes back to the first song's inverted response.
                sing([67,70,74,72,69],[.5,2,3.5,5,6.5])
                reply([62,58,55,57],[2.5,4,5.5,6.5],1.25,'reed')
            elif mode=='home' and j==n-1:sing([67],[.5])
            else:
                sing([a,b,c],[t2,1.5+t2,3+t2],1.73)
                reply([a-12,c-12,close(second[1],56)],[t1,3+t1,5+t1],1.74)
                if strong and j:self.add('Middle','glass',k,[c,b+12,d+12],[t3,2+t3,4+t3],1.68,58,mode)
        return [ch,second]
    def arrange(self):
        for sec,n,mode in plans[self.i]:
            k=self.choose(sec,n)
            if k is None:raise ValueError((self.i,sec))
            start=self.at(k);end=self.at(k+8*n)
            self.reserved.append((start,end))
            self.sync=[];self.offsets=[]
            if self.i==4:
                theta=np.array([0.,1.9,4.5])
                for step in range(n*8*96):
                    z=np.exp(1j*theta).mean()
                    if step%768==0:self.sync.append(float(1-abs(z)))
                    if step%24==0:self.trace.append([k+step/96,float(abs(z))])
                    theta+=(np.array([.75,.799,.839])+min(.68,step/96*.027)*np.imag(z*np.exp(-1j*theta)))/96
            if self.i==8:
                phase=np.array([0.,2.,5.])
                for j in range(n):
                    phase+=.34*(np.roll(phase,1)-phase)
                    self.offsets.append(phase.copy());self.trace.append([k+8*j,*phase.tolist()])
            size=len(self.events)
            harmony=[self.phrase(k+8*j,j,n,mode) for j in range(n)]
            self.sections.append(dict(start=start,end=end,mode=mode,notes=len(self.events)-size,
                      harmony=harmony,voice_rms=round(float(self.lead[k:k+8*n].mean()),4)))
        self.sections.sort(key=lambda e:e['start'])
        return self.events
if __name__=='__main__':
    for i in range(1,9):
        m=load(analysis/f'{i:02d}.json')
        c=Composer(i,m,np.zeros(m['n'],np.float32))
        e=c.arrange()
        print(i,len(e),min(a['note'] for a in e),max(a['note'] for a in e),[(round(a['start']/R),a['mode']) for a in c.sections])
