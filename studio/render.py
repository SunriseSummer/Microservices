"""Compose 24 fps scene animation. Timings are derived from the ten spoken cues in each scene."""
import math,os,sys,json,time,ctypes as ct
from fractions import Fraction
from pathlib import Path
import numpy as np, skia as sk
import art as a
from concurrent.futures import ProcessPoolExecutor
shots=json.loads(Path('work/timeline.json').read_text())
def frame(s,f,target):
    a.cv=sk.Canvas(target,colorType=sk.ColorType.kRGBA_8888_ColorType)
    t=f/24;i=s['i'];starts=s['beats']+[s['frames']]
    b=max([0]+[j for j in range(10) if f>=starts[j]-3])
    st=0 if b==0 else starts[b]-3;stop=starts[b+1]-3
    p=a.cl((f-st)/max(1,stop-st));k=a.ease(p*3.05)
    if i==32 and b in (0,4,9):a.cv.drawImage(a.base(s["ch"]),0,0)
    else:a.header(s,t)
    if i<=4 or i==32:a.stories(i,b,t,p,k)
    elif i<=8:a.contract(i,b,t,p,k)
    elif i<=12 or i in (14,31):a.editor(i,b,t,p,k)
    elif i<=20:a.failure(i,b,t,p,k)
    else:a.clouds(i,b,t,p,k)
    a.caption(s,f)
    if f<12 and i>1:
        q=1-a.ease(f/12);a.r(0,0,1920*q,1080,a.BG);a.r(1920*q,0,16,1080,a.K,0,q)
    if i==32 and f>s['frames']-30:a.r(0,0,1920,1080,a.BG,0,a.ease((f-s['frames']+30)/30))
def preview(ids):
    from PIL import Image
    buf=np.empty((1080,1920,4),np.uint8)
    for n in ids:
        s=shots[n-1];arr=Image.new('RGB',(2240,504))
        for b in range(10):
            start=s['beats'][b];finish=(s['beats']+[s['frames']])[b+1]
            frame(s,round(start+.61*(finish-start)),buf)
            arr.paste(Image.fromarray(buf).convert('RGB').resize((448,252)),(b%5*448,b//5*252))
        arr.save(f'work/plate{n:02}.jpg',quality=93)
def make(n):
    import av
    from ctypes.util import find_library
    s=shots[n-1];path=Path(f'work/part{n:02}.mp4')
    if path.exists():return
    t0=time.time();buf=np.empty((1080,1920,4),np.uint8)
    yuv=ct.CDLL(find_library('yuv')).ABGRToI420 if find_library('yuv') else None
    if yuv:yuv.argtypes=[ct.c_void_p,ct.c_int]*4+[ct.c_int,ct.c_int]
    with av.open(str(path.with_suffix('.tmp.mp4')),'w',options={'video_track_timescale':'24000'}) as out:
        v=out.add_stream('libx264',rate=24)
        v.cctx.width=1920;v.cctx.height=1080;v.cctx.pix_fmt='yuv420p';v.time_base=Fraction(1,24)
        v.cctx.time_base=Fraction(1,24);v.cctx.thread_count=3
        v.cctx.options={'crf':'20' if n in (18,19,25,29,32) else '18','preset':'medium' if n in (18,19,25,29,32) else 'veryfast','tune':'animation','g':'96','bf':'2','x264-params':'aq-mode=2:deblock=-1,-1'}
        for f in range(s['frames']):
            frame(s,f,buf)
            if yuv:
                vf=av.VideoFrame(1920,1080,'yuv420p')
                a1,a2,a3=vf.planes
                if yuv(buf.ctypes.data,7680,a1.buffer_ptr,a1.line_size,a2.buffer_ptr,a2.line_size,a3.buffer_ptr,a3.line_size,1920,1080):raise ValueError(n)
            else:vf=av.VideoFrame.from_ndarray(buf,format='rgba').reformat(format='yuv420p')
            vf.pts=f;vf.time_base=Fraction(1,24)
            for pkt in v.encode(vf):out.mux(pkt)
        for pkt in v.encode():out.mux(pkt)
    path.with_suffix('.tmp.mp4').rename(path)
    print(n,s['frames'],round(time.time()-t0,1),'s',round(path.stat().st_size/1e6,2),'MB',flush=True)
if __name__=='__main__':
    ids=list(range(int(sys.argv[2]),int(sys.argv[3])+1))
    if sys.argv[1]=='preview':preview(ids)
    else:
        with ProcessPoolExecutor(3) as pool:list(pool.map(make,ids))
