"""Check supplied MP3s against the recorded hashes and ACE comment IDs offline."""
import hashlib,json,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent
catalog=root/'config/sources.json'

def verify(track):
    p=root/track['source_path']
    if hashlib.sha256(p.read_bytes()).hexdigest()!=track['source_sha256']:
        raise ValueError(f'Changed source: {p.name}')
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0',
        '-show_entries','stream=channels,sample_rate:format=duration:format_tags=comment','-of','json',p]))
    comment=meta['format'].get('tags',{}).get('comment','')
    found=[k for k,v in track['candidates'].items() if v['ace_id'] in comment]
    stream=meta['streams'][0]
    if len(found)!=1 or int(stream['sample_rate'])!=48000 or stream['channels']!=2:
        raise ValueError(f'Check format or ID: {p.name}')
    if abs(float(meta['format']['duration'])-track['duration_seconds_container'])>.001:
        raise ValueError(f'Check duration: {p.name}')
    return found[0]

if __name__=='__main__':
    for item in json.loads(catalog.read_text())['tracks']:
        take=verify(item)
        print(item['experiment'],item['title'],take)
        if item.get('selected_version') not in [take,None]:
            raise ValueError(item['title'])
