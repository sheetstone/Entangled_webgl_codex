"""Two extra source windows for the outer movements of Rain."""
import grid,runpy
dest=grid.OUT.parent/'voices04'
if __name__=='__main__':
    src=grid.json.loads((grid.OUT/'grid.json').read_text())[4]
    dest.mkdir(exist_ok=True)
    extra=[]
    for tag,start,bpm in [('05a',75.37,128.15),('05c',166.89,129.135)]:
        v={k:src[k] for k in ['file','title','take','sha256']}
        extra.append(dict(**v,id=tag,start=round(start*grid.R),bpm=bpm,n=round(grid.R*3840/bpm)))
    grid.save(dest/'grid.json',extra)
    grid.OUT=dest
    runpy.run_path(str(grid.Path(__file__).with_name('voices.py')))
