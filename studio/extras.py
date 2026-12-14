"""Produce a short, standalone cut of four lessons plus the searchable reading copy."""
import subprocess as sp
from pathlib import Path
from render import shots
from art import CODE
from score import FPS,stamp
from finish import digest

def transcript():
    notes=['# 最后一个座位 · 对照讲稿','','每段开头是分镜的起点。表内时间对应每句起音，代码链接指向当时高亮的源码。实验条件见[实验手册](../lab/README.md)。','']
    for s in shots:
        i=s['i'];code=i in CODE
        if (i-1)%4==0:notes+=['## 第 %d 章　%s'%(s['ch'],s['name']),'']
        notes+=['### %s　%s'%(stamp(s['base']/FPS)[3:8],s['title']),'',
                '| 时间 | 旁白 |'+(' 源码与观察点 |' if code else ''),
                '|---|---|'+('---|' if code else '')]
        for j,line in enumerate(s['lines']):
            text='| %s | %s |'%(stamp((s['base']+s['beats'][j])/FPS)[3:8],line)
            if code:
                name,spans,calls=CODE[i];a,b=spans[j];path=('' if name=='exercise' else 'src/')+name+'.cj'
                suffix='#L%d'%a+('-L%d'%b if b!=a else '')
                text+=' [%s](../lab/%s%s) |'%(calls[j],path,suffix)
            notes.append(text)
        notes.append('')
    Path('../notes/transcript.md').write_text('\n'.join(notes))

def preview():
    # Keep the original timing, read aloud without time stretching or interleaving other takes.
    scenes=[(1,0,5),(17,2,8),(14,0,7),(18,0,10)]
    args=[];filters=[];parts=[]
    for j,(idx,start,end) in enumerate(scenes):
        s=shots[idx-1];a=s['beats'][start]-4 if start else 0;b=s['frames'] if end==10 else s['beats'][end]-4
        duration=(b-a)/FPS
        args+=['-ss','%.7f'%((s['base']+a)/FPS),'-t','%.7f'%duration,'-i','../film/Microservices.mp4']
        filters+=['[%d:v]setpts=PTS-STARTPTS,scale=1280:720:flags=lanczos,setsar=1,fade=in:0:4:color=0xf8f5ec,fade=out:%d:5:color=0xf8f5ec[v%d]'%(j,b-a-5,j),
                  '[%d:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st=%.6f:d=0.065[a%d]'%(j,duration-.065,j)]
        parts.append('[v%d][a%d]'%(j,j))
    filters+=[''.join(parts)+'concat=n=4:v=1:a=1[v][a]']
    sp.run(['ffmpeg','-loglevel','error','-y',*args,'-filter_complex_threads','3','-filter_complex',';'.join(filters),
            '-map','[v]','-map','[a]','-map_chapters','-1','-map_metadata','-1','-c:v','libx264','-crf','18','-preset','fast',
            '-threads','4','-r','24','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-movflags','+faststart','../film/Preview.mp4'],check=True)
    files=[Path('../film')/f for f in ['Microservices.mp4','Preview.mp4','Microservices.zh-CN.srt','cover.jpg']]
    Path('../film/SHA256SUMS').write_text(''.join(f'{digest(f)}  {f.name}\n' for f in files))
if __name__=='__main__':
    transcript()
    preview()
