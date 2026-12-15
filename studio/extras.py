"""Produce a continuous preview of the opening two sections plus the searchable reading copy."""
import subprocess as sp
from pathlib import Path
from render import shots
from art import CODE
from score import FPS,stamp
from finish import digest

def transcript():
    notes=['# 仓颉微服务开发 · 从一次请求到独立发布','','每段开头是分镜的起点。表内时间对应每句起音，代码链接指向当时高亮的源码。实验条件见[实验手册](../lab/README.md)。','']
    for s in shots:
        i=s['i'];viz=s['viz'];code=viz in CODE
        if (i-1)%4==0:notes+=['## 第 %d 章　%s'%(s['ch'],s['name']),'']
        notes+=['### %s　%s'%(stamp(s['base']/FPS)[3:8],s['title']),'',
                '| 时间 | 旁白 |'+(' 源码与观察点 |' if code else ''),
                '|---|---|'+('---|' if code else '')]
        for j,line in enumerate(s['lines']):
            text='| %s | %s |'%(stamp((s['base']+s['beats'][j])/FPS)[3:8],line)
            if code:
                name,spans,calls=CODE[viz];a,b=spans[j];path=('' if name=='exercise' else 'src/')+name+'.cj'
                suffix='#L%d'%a+('-L%d'%b if b!=a else '')
                text+=' [%s](../lab/%s%s) |'%(calls[j],path,suffix)
            elif i==1 and j==9:
                text=text.rstrip('|')+' · [订票入口](../lab/src/Main.cj#L50-L58) |'
            notes.append(text)
        notes.append('')
    Path('../notes/transcript.md').write_text('\n'.join(notes))

def preview():
    # Copy the pacing of the actual introduction, including the first code walk.
    duration = shots[2]['base']/FPS
    sp.run(['ffmpeg','-v','error','-y','-threads','3','-i','../film/Microservices.mp4',
            '-t',str(duration),'-map','0:v:0','-map','0:a:0','-map_chapters','-1',
            '-vf','scale=1280:720:flags=lanczos,setsar=1','-c:v','libx264',
            '-crf','18','-preset','veryfast','-threads','4','-r','24','-pix_fmt','yuv420p',
            '-af','afade=t=out:st=%.4f:d=0.1'%(duration-.1),
            '-c:a','aac','-b:a','96k','-movflags','+faststart','../film/Preview.mp4'],check=True)
    files=[Path('../film')/f for f in ['Microservices.mp4','Preview.mp4','Microservices.zh-CN.srt','cover.jpg']]
    Path('../film/SHA256SUMS').write_text(''.join(f'{digest(f)}  {f.name}\n' for f in files))
if __name__=='__main__':
    transcript()
    preview()
