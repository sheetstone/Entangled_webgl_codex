"""Chamber lines for ten 64-beat scenes. Pitches are MIDI, times are beats."""
from sprout import parts
import numpy as np
def compose(tag):
    score=[]; control={}
    def line(part,voice,start,pitches,times,level=80,gate=1.6,scale=1):
        assert len(times)==len(pitches)
        for i,(p,b) in enumerate(zip(pitches,times)):
            length=min(gate,(times[i+1]-b)*.88) if i+1<len(times) else gate
            score.append(dict(part=part,voice=voice,beat=start+scale*b,note=int(p),
                 end=min(63.92,start+scale*(b+length)),velocity=round(level*[1,.82,.96,.78,.9,.81,.92,.86][i%8])))
    U='Upper';L='Lower'
    if tag=='01':
        # Inverted intervals, displaced answers. +4 +3 -2 vs -4 -3 +2.
        for j,r in enumerate([63,58,65,58,58,63,58,65]):
            r+=12 if r==58 else 0
            line(U,'vibes',8*j,[r,r+4,r+7,r+5],[.5,2,3,4.5],78,1.92)
            if j!=2:
                line(L,'reed',8*j,[r-5,r-9,r-12,r-10],[2.5,4,5.5,6.5],70,1.25)
        control['intervals']=[4,3,-2]
    elif tag=='02':
        for j,notes in enumerate([[71,76,74,71,67],[67,72,76,74,72],[71,74,79,76,74],[71,75,78,75,71],
                                  [76,71],[72,67],[71,74,79],[78,74,71]]):
            times=[[.5,2,3.5,5,6],[1,5],[1,3,6]][{5:0,2:1,3:2}[len(notes)]]
            line(U,'glass',8*j,notes,times,79,1.85)
            if j<4 or j==6:
                root=[52,48,55,59,52,48,55,59][j]
                line(L,'bow',8*j,[root,root+7,root+12],[0,3,5.5],66,2.4)
        for e in score:e['split']=round(1.18*max(0,1-e['beat']/46),4) if e['part']==U else 0
    elif tag=='03':
        for j,ch in enumerate([[65,69,72],[60,64,67],[63,67,70],[62,67,70],[65,69,72],[60,64,67],[60,63,67],[60,63,67]]):
            r,t,h=ch
            line(L,'wood',8*j,[r-12,h-12,t-12],[0,1.5,3],83,.8)
            line(U,'vibes',8*j,[h,t,r,t,h] if j%2 else [r,t,h,r+12,h],[4,5,5.5,6.5,7],79,.79)
            if j in [1,4,6,7]:line(L,'wood',8*j,[h-12,t-12,r-12],[4,5.5,7],68,.83)
        control['slots']=[[0,3,6],[0,2,3,5,6]]
    elif tag=='04':
        theta=np.array([0.,1.9,4.5]); trace=[]
        for k in range(64*96):
            z=np.exp(1j*theta).mean()
            if k%24==0:trace.append([k/96,*theta.tolist(),float(abs(z))])
            theta+=(np.array([.75,.799,.839])+min(.68,k/96*.017)*np.imag(z*np.exp(-1j*theta)))/96
        control['phase']=trace
        for j,(r,u) in enumerate([(51,70),(48,67),(56,72),(58,77),(51,70),(51,75),(51,77),(51,70)]):
            sync=trace[j*32][-1]
            t=round(4*(1-sync))*.5
            line(L,'bow',8*j,[r,r+7,r+12,r+7],[0,2,3.5,5.5],61+13*sync,1.78)
            line(U,'reed',8*j,[u,u+2 if j!=2 else 75,u,u-3 if j in [0,3,4,5,7] else u-2],
                 [t,t+2,t+3.5,5.5+t*.5],68+11*sync,1.42)
    elif tag.startswith('05'):
        def rain(i,start,part,voice,transpose,amp):
            pitches,beats,gates,vels=parts[i]
            for pitch,b,g,v in zip(pitches,beats,gates,vels):
                onset=start+b-beats[0]+.5
                score.append(dict(part=part,voice=voice,note=pitch+transpose,beat=onset,end=onset+g,velocity=round(v*amp)))
        if tag=='05a':
            rain(0,0,U,'felt',12,.92);rain(1,8,U,'felt',12,.97);rain(2,16,U,'felt',12,1)
            line(L,'bow',4,[53,60,58,55],[0,2,4,6],57,1.85)
            line(L,'bow',20,[53,57,58,55],[0,2,4,6],59,1.88)
            rain(0,32,U,'felt',0,.74);rain(0,40,U,'felt',12,.85)
            line(L,'bow',48,[51,53,55],[0,4,12],52,2.8)
        elif tag=='05b':
            rain(0,0,L,'bow',-12,1);rain(1,8,L,'bow',-12,1);rain(2,16,L,'bow',-12,1)
            rain(3,32,L,'bow',-12,1);rain(0,56,L,'bow',-12,.8)
            for j in [0,16,32]:
                line(U,'glass',j,[77,72,69,70,67],[4,5.5,7,9,12],59,1.7)
            line(U,'glass',56,[82,79],[1.5,4],56,2)
        else:
            rain(0,0,L,'bow',-12,1);rain(1,8,U,'felt',0,1)
            rain(2,16,U,'felt',0,1);rain(3,32,U,'felt',0,1);rain(2,48,U,'felt',12,.87)
            for j in [16,32,48]:
                line(L,'bow',j,[58,55,53,57,60,58,55,50],[0,2.5,4,6,7,8.5,11,13.5],71,2.23)
            line(U,'felt',4,[77,72,69],[0,1.5,3],65,.98)
            line(L,'bow',8,[55,50,55],[0,2,5],65,2)
            rain(0,57.5,U,'felt',0,.88)
    elif tag=='06':
        def branch(start,scale,depth,root,parent):
            pitches=[root,root+7,root+3,root+2]
            line([L,'Middle',U][depth],['bow','vibes','felt'][depth],start,pitches,[0,1.5,2.5,4],72-depth*3,1.45,scale)
            control.setdefault('tree',[]).append([start,scale,depth,root,parent])
            if depth<2:branch(start+scale*2,scale/2,depth+1,root+12,start)
        line(U,'vibes',8,[67,72,70,67],[0,1.5,2.5,4],68,1.35)
        line(L,'bow',16,[50,57,62],[0,3,6],65,1.88)
        for b in [24,36,48]:branch(b,2,0,55,None)
    elif tag=='07':
        def field(q):
            x,y,z=q
            return np.array([10*(y-x),x*(28-z)-y,x*y-8*z/3])
        q=np.array([.1,.2,.3]);states=[]
        for k in range(1400):
            a=field(q);b=field(q+.005*a);c=field(q+.005*b);d=field(q+.01*c)
            q+=(a+2*b+2*c+d)/600
            if k>=1000 and k%10==0:states.append(q.tolist())
        control['lorenz']=states
        for j in range(8):
            x,y,z=states[j*5+2]
            pitches=[64,71,[74,76,78][int(np.clip(z//12,0,2))],71,66]
            if j==1:pitches=[64,69,76,72,69]
            line(U,'silk',j*8,pitches,[.5,2,3.5,5,6.5],79,1.25)
            for e,state in zip(score[-5:],states[j*5:j*5+5]):e['index']=float(.24+.2*np.tanh(state[0]/9))
            line(L,'wood',j*8,[52,59,62,59] if j!=1 else [48,55,60,57],[0,2.5,4,6],68,1.5)
    elif tag=='08':
        phase=np.array([0.,2.,5.]);hist=[]
        for j,(r,t,h) in enumerate([(67,70,74),(67,70,74),(60,63,67),(65,69,72),(62,65,69),(62,66,69),(67,70,74),(67,70,74)]):
            phase+=.34*(np.roll(phase,1)-phase);hist.append(phase.tolist())
            a,b,c=np.round(phase)*.5
            line(L,'bow',8*j,[r-12,h-12,t-12],[a,3+a,5+a],69,1.86)
            if j>=1:line(U,'felt',8*j,[r,t,h],[b,1.5+b,3+b],82,1.73)
            if j>=3:line('Middle','glass',8*j,[h,t+12,r+12],[c,2+c,4+c],58,1.84)
        line(U,'felt',61,[67],[0],77,2.7)
        control['neighbor_offsets']=hist
    else:raise ValueError(tag)
    assert all(0<=e['beat']<e['end']<=64 for e in score)
    return sorted(score,key=lambda e:e['beat']),control
