"""Verify stem sums, preserve the audition clips, export MIDI at the audio timeline."""
from score import *
from sprout import vlq
from zipfile import ZipFile,ZIP_DEFLATED,ZIP_STORED
import struct,subprocess as sp,time,hashlib
def midi(d,s):
    # The actual beat map becomes a tempo track. Express note positions in its local units.
    ppq=960
    b=np.array(s['beat_samples']);step=int(np.median(np.diff(b)))
    xs=np.r_[0,b,b[-1]+step]
    ys=np.r_[0,max(1,round(b[0]*ppq/step))+np.arange(len(b)+1)*ppq]
    assert np.all(np.diff(xs)>0)
    def tick(pos):return round(np.interp(pos,xs,ys))
    def chunk(events):
        last=0;buf=b''
        for t,msg in sorted(events):
            buf+=vlq(t-last)+msg;last=t
        buf+=b'\0\xff\x2f\0'
        return b'MTrk'+struct.pack('>I',len(buf))+buf
    tempi=[]
    for k,delta in enumerate(np.diff(xs)):
        micros=round(1e6*int(delta)*ppq/R/int(ys[k+1]-ys[k]))
        tempi.append((int(ys[k]),b'\xff\x51\x03'+int(micros).to_bytes(3,'big')))
    blocks=[chunk(tempi)]
    for c,part in enumerate(['Lower','Middle','Upper']):
        ev=[e for e in s['events'] if e['part']==part]
        if not ev:continue
        notes=[(0,b'\xff\x03'+vlq(len(part))+part.encode())]
        # Clip MIDI note-offs to the next onset of the same key; audio releases remain intact.
        following={}
        for e in ev[::-1]:
            p=e['note'];start=tick(e['sample'])
            if 'gate' in e:end=tick(e['sample']+e['gate'])
            else:
                source=load(lab/e['excerpt']/'score.json')
                end=tick(source['source']['start']+np.interp(e['local_end']*2,np.arange(129),source['half_beats']))
            end=min(end,following.get(p,end));following[p]=start
            assert end>start
            notes.extend([(start,bytes([144+c,p,e['velocity']])),(end,bytes([128+c,p,0]))])
        blocks.append(chunk(notes))
    (d/'Parts.mid').write_bytes(b'MThd'+struct.pack('>IHHH',6,1,len(blocks),ppq)+b''.join(blocks))
def audit(i):
    d=out/f'{i:02d}';s=load(d/'score.json');q=load(d/'qa.json')
    assert verify(tracks[i-1])==tracks[i-1]['selected_version']
    midi(d,s)
    total=np.zeros((s['frames'],2),np.float32)
    assert all(0<=e['sample']<e['sample']+e['frames']<=len(total) for e in s['events'])
    for part in ['Lower','Middle','Upper']:
        if not (d/(part+'.wav')).exists():continue
        x=audio.decode(d/(part+'.wav'),length=360)
        for tag,piece in anchors(i):
            path=lab/tag/(part+'.wav')
            if path.exists():
                start=piece['source']['start'];clip=audio.decode(path,length=36)
                assert np.array_equal(x[start:start+len(clip)],clip)
        total+=x
    assert np.array_equal(total,audio.decode(d/'Instruments.wav',length=360))
    err=float(np.max(abs((audio.decode(root/tracks[i-1]['source_path'],length=360)+total)*audio.gain(q['gain'])-audio.decode(out/q['wav'],length=360))))
    assert err<1e-6
    for t in ['listen','wav']:
        stream=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',out/q[t]]))['streams'][0]
        assert stream['channels']==2 and int(stream['sample_rate'])==R and abs(float(stream['duration'])-len(total)/R)<.03
        if t=='wav':assert stream['codec_name']=='pcm_s24le'
    q['verified_reconstruction_error']=err
    print(i,q['notes'],err,flush=True)
    return q
if __name__=='__main__':
    report=[]
    for i in range(1,9):
        for _ in range(150):
            if (out/f'{i:02d}'/'qa.json').exists():break
            time.sleep(2)
        report.append(audit(i))
    save(out/'verified.json',report)
    for name in ['MIDI','Listen','WAV']:
        with ZipFile(out/(name+'.zip'),'w',compression=ZIP_DEFLATED if name=='MIDI' else ZIP_STORED) as z:
            for q in report:
                d=out/f"{q['number']:02d}"
                if name=='MIDI':
                    for f in ('Parts.mid','score.json'):z.write(d/f,d.name+' '+q['title']+'/'+f)
                else:
                    f=out/q[name.lower()];z.write(f,f.name)
        with ZipFile(out/(name+'.zip')) as z:assert z.testzip() is None
