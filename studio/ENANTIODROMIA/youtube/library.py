"""Rebuild the local Finder index without copying or rewriting media."""
import os,json,hashlib,argparse
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'exports/youtube01'
dest=root/'exports/Release'
plan=json.loads((out/'plan.json').read_text())
files={}
def add(group,path,name=None):
    files[dest/group/(name or path.name)]=path
for name in ['ENANTIODROMIA_1080p30.mp4','Album.m4a','Title.txt','Description.txt','Chapters.txt','Track_titles.srt','YouTube.txt']:
    add('01_Publish',out/name)
for i,t in enumerate(plan,1):
    wav=root/t['file']
    key=t['key']
    add('02_Masters',wav,f"{i:02}_{t['title'].replace(' ','_')}.wav")
    add('03_Artwork/Stills',out/(key+'.jpg'))
    add('05_Research/Timelines',wav.parent/(key+'_timeline.json'))
    add('05_Research/Stems',wav.parent/'stems',f'{(i+1)//2:02}')
for name in ['Eight.jpg','ENANTIODROMIA-Cover.png',*[f'ENANTIODROMIA-Cover-V{i}.png' for i in range(2,5)]]:
    add('03_Artwork',out/name)
for i,f in enumerate(['exports/world01/Return.mp4','pair02/exports/echo01/The-Infinite-Room.mp4','pair03/exports/breath02/The-Hollow.mp4','pair04/exports/still01/One-Blue-Stone.mp4','pair03/exports/glass01/The-Glass-Between-Us.mp4'],1):
    add('04_Studies',root/f,('%02d_'%i if i<5 else 'Alternate_')+Path(f).name)
for name in ['QC.json','verification.json','plan.json','measurement.txt']:
    add('05_Research',out/name)
for name in ['RESEARCH.md','DELIVERY.md']:
    add('05_Research',root/'docs'/name)
def digest(p):
    with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--verify',action='store_true')
    args=parser.parse_args()
    for link,target in files.items():
        if not target.exists(): raise FileNotFoundError(target)
        if link.is_symlink() or link.exists():
            if not link.is_symlink() or link.resolve()!=target.resolve():raise FileExistsError(link)
    for link,target in files.items():
        link.parent.mkdir(exist_ok=True,parents=True)
        if not link.is_symlink():link.symlink_to(os.path.relpath(target,link.parent))
    print(len(files),'relative links verified')
    if args.verify:
        qc=json.loads((out/'QC.json').read_text())
        assert digest(out/'ENANTIODROMIA_1080p30.mp4')==qc['sha256']
        originals=[p for folder in [root,*root.glob('pair0?')] for p in (folder/'originals').glob('*') if p.suffix in ('.mp3','.flac')]
        hashes={digest(p) for p in originals}
        for t in plan:
            folder=root/t['folder']
            d=json.loads((folder/(t['key']+'_timeline.json')).read_text())
            assert d.get('source_sha256',d.get('sha256')) in hashes
            report=json.loads((folder/(t['key']+'_report.json')).read_text())
            if 'sha256' in report: assert digest(root/t['file'])==report['sha256']
        print('Movie and eight timeline sources verified, masters checked where hashes available')
