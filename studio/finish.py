from pathlib import Path
import subprocess as sp, json, hashlib
from fractions import Fraction
import skia as sk
import numpy as np
from render import shots,frame
from score import FPS,SR
import soundfile as sf

def probe(file):
    return json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_chapters','-show_streams','-show_format',str(file)]))
def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def run():
    total=sum(s['frames'] for s in shots)
    assert sf.info('work/mixdown.wav').frames==total*(SR//FPS)
    paths=[Path(f"work/part{s['i']:02}.mp4") for s in shots]
    for s,path in zip(shots,paths):
        v=probe(path)['streams'][0]
        assert Fraction(v['time_base'])*v['duration_ts']==Fraction(s['frames'],FPS),(s['i'],v['duration'])
        assert all(0<=a<b<=s['frames'] for a,b,_ in s['subs'])
    Path('work/edit.txt').write_text(''.join(f"file '{f.name}'\n" for f in paths))
    wav=Path('work/mixdown.wav')
    music=Path('work/music.m4a')
    if not music.exists() or music.stat().st_mtime<wav.stat().st_mtime:
        sp.run(['ffmpeg','-v','error','-i',str(wav),'-af','volume=-2dB','-c:a','aac','-b:a','96k','-y',str(music)],check=True)
    output=Path('work/Microservices.mp4')
    sp.run(['ffmpeg','-v','warning','-y','-f','concat','-safe','0','-i','work/edit.txt','-i','work/music.m4a','-i','work/chapters.txt','-map','0:v','-map','1:a','-map_chapters','2','-map_metadata','2','-metadata:s:a:0','language=zho','-metadata:s:v:0','language=zho','-c:v','copy','-c:a','copy','-movflags','+faststart','-video_track_timescale','24000',str(output)],check=True)
    meta=probe(output)
    assert len(meta['chapters'])==len(shots)//4
    for m in meta['streams'][:2]:
        assert abs(float(m['duration'])-total/FPS)<.05,m['duration']
    assert [round(float(c['start_time'])*FPS) for c in meta['chapters']]==[s['base'] for s in shots if s['i']%4==1]
    sp.run(['ffmpeg','-xerror','-v','error','-i',str(output),'-map','0:v','-map','0:a','-f','null','-'],check=True)
    buf=np.empty((1080,1920,4),np.uint8)
    frame({**shots[0],'subs':[]},min(29,shots[0]['beats'][1]-6),buf)
    sk.Image.fromarray(buf,colorType=sk.ColorType.kRGBA_8888_ColorType).save('../film/cover.jpg',sk.kJPEG,96)
    output=output.replace('../film/Microservices.mp4')
    Path('../film/SHA256SUMS').write_text(''.join(f'{digest(f)}  {f.name}\n' for f in [output,Path('../film/Microservices.zh-CN.srt'),Path('../film/cover.jpg')]))
    print(output,meta['format']['duration'],output.stat().st_size,digest(output))
if __name__=='__main__':run()
