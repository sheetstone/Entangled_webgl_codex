"""Eight playable transformations. One gesture: up a fifth, back a step, home."""
from memory import *
def mirror(s):
    # Two retrogrades: reverse time inside a note and reverse the order of notes.
    for j,notes in enumerate([[62,69,67,65],[58,65,62,60],[65,72,69,67],[62,69,65,62],
                              [55,62,60,58],[58,65,63,62],[65,72,70,65],[65,72,69,65]]):
        if j%2:notes=notes[::-1]
        for k,pos in enumerate([.5,1.25,2,3.5]):
            s.at(j*8+pos,.8,s.pick(k%2),[.78,.48,1,.65][k],(k-1.5)*.23,note=notes[k],rev=j%2==1)
        # The reverse swell pulls into the following downbeat.
        s.at(j*8+5,2.95,s.pick(2),.49,(-1)**j*.29,note=notes[-1],rev=True,freeze=True,shape='inhale')
        if j in [1,3,5,6]:s.cut(j*8+6.5,j*8+2.5,1.45,1,True,.42)

def almost(s):
    # Same future vocal frozen twice. A symmetric spectral split beats at 1.35 Hz,
    # slowing to unison over eight phrases without moving the backing.
    for j,note in enumerate([52,55,50,51,52,55,59,54]):
        b=j*8+.25
        delta=[1.35,1.35,1.1,.82,.65,.46,.19,0][j]
        start=round(b*s.beat);n=round(6.5*s.beat)
        s.at(b,6.5,s.pick(2,'voice'),.92,0,note=note,freeze=True,rev=j<4,shape='breath')
        z=s.fg[start:start+n]
        # Real multiplier makes equal sidebands at +/- delta/2.
        if delta:z*=np.cos(pi*delta*np.arange(n)[:,None]/R)
        s.events[-1]['split_hz']=delta
        for k in range(3):
            s.at(b+1.5+k*1.5,1.7,s.pick(0),.42,(-1)**k*.48,note=note+[12,19,12][k],rev=k==1,shape='breath',freeze=True)
    s.control['split']='symmetric sidebands, last phrase unmodulated'

def negative(s):
    # A gap in the first rhythm is the entrance of the second.
    for bar in range(16):
        mask=euclidean(3,8,[0,0,2,1][bar//4])
        for slot,yes in enumerate(mask):
            b=bar*4+slot/2
            if yes:
                s.at(b,.46,s.pick(0),1,-.29,rate=1 if slot else .5)
            elif bar%4!=0:
                s.at(b,.23,s.pick(1),.49,.42,rate=2 if slot%2 else 1,rev=True,shape='cut')
            if (bar%4==3 or bar in [4,9,12]) and not yes:
                s.cut(b,bar*4+(7-slot)*.5,.47,1 if slot%2 else .5,True,.76)
        if bar in [3,7,11,15]:
            s.at(bar*4+2,1.95,s.pick(0,'voice'),.65,0,rev=True,freeze=True,shape='inhale')

def sync(s):
    # Five free oscillators gradually couple. Crossings, not quantized bars, trigger replies.
    phase=np.array([.1,.22,.56,.69,.97])*2*pi
    rates=np.array([.474,.491,.5,.509,.526])*2*pi
    trace=[]
    for step in range(64*96):
        b=step/96
        k=np.interp(b,[0,12,39,49,62],[0,0,.91,1.05,0])
        order=np.mean(np.exp(1j*phase))
        vel=rates+k*np.imag(order*np.exp(-1j*phase))
        nxt=phase+vel/96
        if step%24==0:trace.append([b,float(abs(order)),float(k)])
        for i in np.where(np.floor(nxt/(2*pi))>np.floor(phase/(2*pi)))[0].tolist():
            if (step//192+i)%3==0 and b<28:continue
            s.at(b,.62,s.pick(i,'voice'),.45 if i!=2 else .88,(i-2)*.33,
                 note=[51,58,63,65,70][i],freeze=True,rev=i%2==0,shape='breath')
        phase=nxt
    s.control['coherence']=trace
    for b in [9,24,39,54]:
        s.at(b,5.5,s.pick(0,'voice'),.58,-.17,note=51,freeze=True,shape='breath')

def garden(s):
    # Fibonacci substitution: both event count and the interval word grow.
    a,b=[0],[1]
    for j,base in enumerate([55,55,58,55,60,55,55,55]):
        seq=b
        for k,x in enumerate(seq):
            pos=j*8+.25+k*7.25/len(seq)
            note=base+([0,7,12,7,0,12,7,0][k%8] if x else 12)
            s.at(pos,min(1.6,9/len(seq)),s.pick(x),.97/(len(seq)**.17),
                 .64*sin(k*pi*(3-5**.5)),note=note,rev=x==0,shape='pluck')
        s.control[str(j)]=seq
        a,b=b,b+a
        if j==5:a,b=[0,1],[1,0,1]
        if j in [1,3,5,7]:s.at(j*8+3,4.9,s.pick(1,'voice'),.44,.2,note=55,freeze=True,shape='breath')

def recursion(s):
    def cell(start,scale,depth,pan):
        for k,offset in enumerate([0,.75,1.25,2.5]):
            s.at(start+scale*offset,scale*.7,s.pick(k,'voice' if depth==0 else 'tone'),
                 .78*(.74**depth),pan,note=[55,62,60,58][k]+12*depth,rev=depth==1,
                 freeze=depth==0,shape='breath' if not depth else 'pluck')
        if depth<2:
            cell(start+scale*3.25,scale*.5,depth+1,(-1)**depth*.59)
            if depth==0:cell(start+scale*5.25,scale*.5,1,-.49)
    for j in [0,1,2,3]:
        cell(16*j+.25,2,0,0)
        s.cut(16*j+11,16*j+1,1.8,.5,True,.47)
        s.cut(16*j+13,16*j+1,.9,2,False,.48)

def disorder(s):
    def field(p):
        x,y,z=p
        return np.array([10*(y-x),x*(28-z)-y,x*y-8*z/3])
    p=np.array([.1,.2,.3]);dt=.01
    turns=[]
    for n in range(1000+128*9):
        a=field(p);b=field(p+a*dt/2);c=field(p+b*dt/2);d=field(p+c*dt)
        p+=dt*(a+2*b+2*c+d)/6
        if n<1000 or (n-1000)%9:continue
        x,y,z=p
        idx=(n-1000)//9
        turns.append(p.tolist())
        if idx%8==0 or idx<16 or idx>=124:continue
        strength=np.interp(idx,[16,50,91,124],[.12,.61,1,.05])
        if abs(x)<5 and idx%4!=3:continue
        b=idx*.5
        rate=[.5,1,2][int(np.clip((z-10)//9,0,2))]
        pos=(b//4)*4+int(abs(y)*.7)%7*.5
        s.cut(b,pos,.43,rate,x>0,.86*strength)
        s.at(b+.23,.26,s.pick(idx%3),.35+strength*.59,float(np.tanh(y/12)*.62),
             rate=rate,rev=x<0,shape='cut')
    s.control['lorenz']=turns

def flock(s):
    # Seven memories. Neighbors vote for one of four onset slots and pitch degrees.
    rng=np.random.default_rng(528)
    state=rng.integers(0,4,7)
    history=[]
    for bar in range(16):
        next_state=state.copy()
        for j in range(7):
            if rng.random()<.22+.043*bar:
                next_state[j]=state[(j-1)%7]
        state=next_state
        history.append(state.tolist())
        for j in range(min(7,bar//2+1)):
            if (bar+j)%3==0 and bar>2:continue
            target=[55,55,55,55,60,60,53,53,50,50,50,50,55,55,55,55][bar]
            shift=[0,7,12,7][state[j]]
            # Shared state turns staggered fragments into the four-note opening contour.
            b=bar*4+(.25+.5*j if bar>=10 else .25+.75*state[j]+.125*j)
            if bar>=14 and j>2:continue
            s.at(b,.84 if bar<12 else 1.21,s.pick(0,'voice' if j in [1,3,5] else 'tone',j),
                 .65,.55*cos(j*2.4),note=target+shift+(12 if j%3==0 else 0),
                 rev=j%2==1,freeze=j%2==1,shape='breath' if j%2 else 'pluck')
    s.control['votes']=history
    for j in range(4):
        for k,off in enumerate([0,1.5,2.5,4]):
            s.at(32+8*j+off,2.85,s.pick(0,'voice',1 if k!=3 else 5),.54,.23*(-1)**k,
                 note=([50,57,55,50] if j<2 else [55,62,60,55])[k],freeze=True,shape='breath')
    s.at(58,5.85,s.pick(0,'tone',0),.63,0,note=62,freeze=True,rev=True,shape='breath')

pieces=[mirror,almost,negative,sync,garden,recursion,disorder,flock]
