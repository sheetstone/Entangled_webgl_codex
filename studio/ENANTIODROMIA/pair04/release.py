"""Tagged 24-bit listening files alongside the float mixes."""
from full import NAMES, OUT, audio, np, SR, ROOT, read, dump
import subprocess as sp
from zipfile import ZipFile,ZIP_STORED
files=[]
reports=[]
for key,title in NAMES.items():
    r=read(OUT/f'{key}_report.json')
    src=OUT/r['title']
    dest=OUT/(title+'.flac')
    sp.run(['ffmpeg','-n','-v','error','-i',src,'-c:a','flac','-sample_fmt','s32',
        '-bits_per_raw_sample','24','-metadata','artist=theMoon follower',
        '-metadata','album=ENANTIODROMIA','-metadata','track='+title[:2],
        '-metadata','title='+title[3:].replace('_',' '),dest],check=True)
    x=audio.decode(src,length=270)
    y=audio.decode(dest,length=270)
    assert len(y)==r['frames'] and np.max(np.abs(x-y))<2e-7
    assert r['true_peak_dbtp']<=-1 and np.isfinite(y).all()
    print(dest.name,float(abs(x-y).max()),flush=True)
    files.append(dest)
    reports.append(r)
with ZipFile(OUT/'Mountain_and_Lake_24bit.zip','x',compression=ZIP_STORED) as z:
    for f in files:z.write(f,f.name)
with ZipFile(OUT/'Mountain_and_Lake_24bit.zip') as z:assert z.testzip() is None
dump(ROOT/'master_report.json',reports)
