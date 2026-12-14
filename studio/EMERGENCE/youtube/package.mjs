import {chromium} from 'playwright';
import {readFileSync,writeFileSync,mkdirSync,statSync} from 'node:fs';
import {execFileSync as run} from 'node:child_process';
import {fileURLToPath} from 'node:url';
process.chdir(fileURLToPath(new URL('.',import.meta.url)));
const out='../exports/youtube-prism', film='../exports/prism-film/EMERGENCE-1080p30.mp4';
mkdirSync(out,{recursive:true});
const save=(name,data)=>writeFileSync(out+'/'+name,data);
const probe=JSON.parse(run('ffprobe',['-v','error','-show_streams','-show_chapters','-of','json',film]));
const [v,a]=probe.streams,cs=probe.chapters;
if(cs.length!==8||v.nb_frames!=='60561'||v.avg_frame_rate!=='30/1'||a.sample_rate!=='48000')throw Error('check master');
const pad=n=>String(n).padStart(2,'0');
const stamp=n=>pad(Math.floor(n/60))+':'+pad(n%60);
const chapters=cs.map(c=>stamp(Math.round(+c.start_time))+' '+c.tags.title).join('\n');
save('Chapters.txt',chapters+'\n');
const srt=t=>'00:'+stamp(Math.floor(t))+','+String(Math.round(t*1000)%1000).padStart(3,'0');
save('Track_titles.srt',cs.map((c,i)=>[i+1,srt(+c.start_time)+' --> '+srt(+c.start_time+7),pad(i+1)+' · '+c.tags.title,''].join('\n')).join('\n'));
for(const [file,suffix] of [['listing',''],['zh','-zh']]){
 const full=readFileSync(file+'.txt','utf8').replace('{chapters}',chapters);
 const split=full.indexOf('\n\n');
 if(split>100||full.length>5000)throw Error('check copy');
 save('Title'+suffix+'.txt',full.slice(0,split)+'\n');save('Description'+suffix+'.txt',full.slice(split+2));
 save('YouTube'+suffix+'.txt',full);
}
save('Tags.txt','EMERGENCE, theMoon follower, electronic workout music, continuous workout mix, running music, gym music, cycling music, strength training music, cardio workout, electronic music, workout album, mathematical music, crystal kaleidoscope, generative art, Fibonacci spiral, audiovisual album, The Shape of Growth, The Mathematics of Being\n');
save('Pinned-comment.txt',`At 16:42, listen for three notes that sound like rain. By the end of the album, the opening track is answering them. Which moment changed the way you moved? Leave a timestamp and tell me what you were training today.\n\n16:42，听听那三个像雨滴一样的音。到了专辑尾声，第一首歌也来回应它们了。今天你在练什么？哪一刻让你换了步子，或者多做了一组？欢迎留下时间戳。\n`);
save('Community.txt',`What happens when your feet follow one rhythm and your ears follow another?\n\nEMERGENCE — The Mathematics of Being is here. Eight tracks, 34 minutes of continuous electronic workout music, and a crystal kaleidoscope that plays from the same score as the instruments.\n\nStart at 08:22 for the three-against-five conversation, or press play from the beginning for your next session.\n\nMusic for the Body. Art for the Mind.\n`);
save('Upload.md',`# EMERGENCE · 初版 Prism
- 上传原片 EMERGENCE-1080p30.mp4，位于 studio/EMERGENCE/exports/prism-film/。压缩包不含视频。核对大小 ${statSync(film).size} 字节，时长 ${v.duration} 秒，${v.width} × ${v.height}，30 fps，H.264，AAC 48 kHz 立体声。
- 英文主标题用 Title.txt，说明用 Description.txt，内含八章。YouTube.txt 是两者合并的备份。中文本地化用对应的 -zh 文件。
- 主推 A 螺旋，备选 B 水晶花、C 拱门。分类建议选音乐，加入 The Workout Album Series 播放列表。Tags.txt 提供关键词。
- Track_titles.srt 是可选曲名提示，每曲开头显示 7 秒，不含歌词。章节取自成片内嵌交接中点，说明中取最近整秒。
- 发布前核对录音使用授权、内容声明与受众设置。如实标明使用 ACE Music 生成音乐。先设为私享，检查高清画质、八个章节、片头和尾声。
- 公开后可用 Pinned-comment.txt 置顶留言，Community.txt 配合视频链接发动态。
`);
const browser=await chromium.launch({channel:'chrome'});
try{
 const page=await browser.newPage({viewport:{width:1920,height:1080}});
 for(const [name,idx] of [['A-Spiral',4],['B-Bloom',7],['C-Nave',0]]){
  const frame=run('ffmpeg',['-v','error','-ss',String(+cs[idx].start_time+95),'-i',film,'-frames:v','1','-q:v','1','-f','image2pipe','-vcodec','mjpeg','-'],{maxBuffer:8000000});
  await page.setContent(readFileSync('thumbnail.html','utf8').replace('FRAME',frame.toString('base64')));
  await page.evaluate(async()=>{await document.fonts.ready;await document.querySelector('img').decode()});
  save(name+'.jpg',await page.screenshot({type:'jpeg',quality:93}));
 }
}finally{await browser.close()}
