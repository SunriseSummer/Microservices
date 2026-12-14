"""Render each shot separately. All edit points and caption boundaries use a 24 Hz time base."""
import os,sys,math,time,json
from pathlib import Path
from fractions import Fraction
import numpy as np, skia as sk
import art as a
from concurrent.futures import ProcessPoolExecutor
shots=json.loads(Path('work/timeline.json').read_text())
def frame(s,f,target):
    a.cv=sk.Canvas(target,colorType=sk.ColorType.kRGBA_8888_ColorType)
    i=s['i'];t=f/24;ends=s['beats']+[s['frames']]
    b=max([0]+[j for j,q in enumerate(s['beats']) if f>=q])
    start=ends[b];p=a.clamp((f-start)/(ends[b+1]-start));k=a.ease((f-start)/21)
    a.titleframe(s,f)
    if i in [1,40]:a.marquee(s,b,t,p,k)
    elif i in [2,3,4,6,10,11,29,31,33]:a.triplet(s,b,t,p,k)
    elif i==5:a.hall(s,b,t,p,k)
    elif i in [7,8,9]:a.slip(s,b,t,p,k)
    elif 12<=i<=19:a.editor(s,b,t,p,k)
    elif i==41:a.pool_story(s,b,t,p,k)
    elif 20<=i<=28:a.labs(s,b,t,p,k)
    else:a.production(s,b,t,p,k)
    edge=min(t,(s['frames']-1-f)/24)
    if edge<.39:a.rect(0,0,1920,1080,a.DEEP,0,1-a.ease(edge/.39))
def preview(ids):
    buf=np.empty((1080,1920,4),np.uint8)
    for n in ids:
        s=next(x for x in shots if x['i']==n)
        for j in range(4):
            f=s['beats'][j]+42
            frame(s,f,buf)
            sk.Image.fromarray(buf,colorType=sk.ColorType.kRGBA_8888_ColorType).save(f'work/{n:02}-{j}.jpg',sk.kJPEG,91)
def make(n):
    import av
    s=next(x for x in shots if x['i']==n);path=Path(f'work/part{n:02}.mp4')
    if path.exists():return
    t0=time.time();buf=np.empty((1080,1920,4),np.uint8)
    pts=set([0,s['frames']-1])
    # VFR keeps held drawings lossless in time without wasting frames on a still.
    motion=n in [1,2,4,6,7,8,10,11,20,22,24,29,31,33,39,40]
    for f in range(0,s['frames'],2 if motion else 12):pts.add(f)
    for base in [0,s['frames']-13]+s['beats']:
        pts.update(range(base,min(base+26,s['frames'])))
    for x,y,_ in s['subs']:pts.update([x,y])
    with av.open(str(path.with_suffix('.tmp.mp4')),'w',options={'video_track_timescale':'24000'}) as out:
        v=out.add_stream('libx264',rate=24)
        v.cctx.width=1920;v.cctx.height=1080;v.cctx.pix_fmt='yuv420p';v.time_base=Fraction(1,24)
        v.codec_context.time_base=Fraction(1,24);v.cctx.thread_count=3
        v.cctx.options={'crf':'16','preset':'veryfast','tune':'animation','bf':'0','g':'96','x264-params':'aq-mode=2:deblock=-1,-1'}
        for f in sorted(pts):
            if f>=s['frames']:continue
            frame(s,f,buf)
            vf=av.VideoFrame.from_ndarray(buf,format='rgba');vf.pts=f;vf.time_base=Fraction(1,24)
            for pkt in v.encode(vf):out.mux(pkt)
        for pkt in v.encode():out.mux(pkt)
    path.with_suffix('.tmp.mp4').rename(path)
    print(n,len(pts),round(time.time()-t0,1),'s',round(path.stat().st_size/1e6,2),'MB',flush=True)
if __name__=='__main__':
    ids=list(range(int(sys.argv[2]),int(sys.argv[3])+1))
    if sys.argv[1]=='preview':preview(ids)
    else:
        with ProcessPoolExecutor(3) as pool:list(pool.map(make,ids))
