"""Build a sample-accurate score, subtitles and chapters from word cues."""
import re, json, math
from pathlib import Path
import numpy as np
from scipy import signal
import soundfile as sf
from voice import scenes

FPS=24
SR=48000
R=SR//FPS
OUT=Path('work')
OUT.mkdir(exist_ok=True)
def clean(s):return re.sub(r'\W','',s)
def stamp(t):
    u=round(t*1000)
    return f'{u//3600000:02d}:{u//60000%60:02d}:{u//1000%60:02d},{u%1000:03d}'
def split(line):
    # Choose natural, balanced Chinese phrase boundaries using dynamic programming.
    n=len(line)
    cost,prev=[0]+[1e9]*n,[0]*(n+1)
    for i in range(1,n+1):
        for j in range(max(0,i-29),i):
            if not clean(line[j:i]):continue
            breakcost=0 if i==n or line[i-1] in '。！？' else (2 if line[i-1] in '，、' else 33)
            v=cost[j]+breakcost+((i-j-19)/5)**2+(35 if i-j<6 and n>=9 else 0)
            if v<cost[i]:cost[i],prev[i]=v,j
    ret=[]
    while n:
        ret.insert(0,line[prev[n]:n]);n=prev[n]
    return ret
def cue(s,i,lead):
    raw=json.loads(Path(f'voice/{i:02}.json').read_text())['words']
    assert ''.join(w[2] for w in raw)==clean(''.join(s['lines'])),i
    offsets=[]
    for a,d,w in raw:
        offsets.extend([(a+d*k/len(w)+lead,a+d*(k+1)/len(w)+lead) for k in range(len(w))])
    subs=[];beats=[];k=0
    for line in s['lines']:
        beats.append(round(offsets[k][0]*FPS))
        for seg in ([line] if len(line)<=30 else split(line)):
            t=offsets[k][0]; k+=len(clean(seg))
            text=seg.strip('，、。').replace('一点零点六版','1.0.6 版')
            subs.append([max(0,round((t-.08)*FPS)),round((offsets[k-1][1]+.27)*FPS),text])
    for a,b in zip(subs,subs[1:]):a[1]=min(a[1],b[0])
    return subs,beats
def instrument(buf,at,note,vol,duration=3.7,pan=0.,pad=False):
    start=int(at*SR); n=min(len(buf)-start,int(SR*duration))
    if n<=0:return
    t=np.arange(n)/SR; f=440*2**((note-69)/12);p=2*np.pi*f*t
    if pad:
        tone=(np.sin(p)+.38*np.sin(1.003*p)+.18*np.sin(p*2.001))*np.sin(np.pi*t/duration)**1.7
    else:
        tone=(np.sin(p)+.24*np.sin(2.002*p)*np.exp(-t*2)+.092*np.sin(3.013*p)*np.exp(-t*4.2)+.06*np.sin(4.03*p)*np.exp(-t*6))
        tone*=np.exp(-5.7*t/duration)*(1-np.exp(-145*t))*np.minimum(1,(duration-t)*7)
    buf[start:start+n]+=vol*tone[:,None]*np.array([1-pan,1+pan])[None,:]
def make():
    data=scenes(); base=0; captions=[];chapters=[];timeline=[]
    with sf.SoundFile(OUT/'mixdown.wav',mode='w',samplerate=SR,channels=2,subtype='PCM_24') as target:
        for order,s in enumerate(data,1):
            i=s['sid']
            first=(i-1)%4==0; last=i==len(data)
            lead=.35 if i==1 else (1.05 if first else .38)
            x,rate=sf.read(f'voice/{i:02}.mp3')
            x=signal.resample_poly(x,SR,rate)
            x=signal.sosfilt(signal.butter(2,66,fs=SR,btype='highpass',output='sos'),x)
            x*=.088/np.sqrt(np.mean(x*x))
            x=.81*np.tanh(x*1.42)
            frames=math.ceil((lead+len(x)/SR+(2.6 if last else .42 if i%4==0 else .03))*FPS)
            subs,beats=cue(s,i,lead)
            s.update(i=i,frames=frames,base=base,subs=subs,beats=beats)
            if first:chapters.append([base,s['name']])
            buf=np.zeros((frames*R,2),np.float32)
            if first or last:
                root=[45,41,43,40,38,41,43,45][s['ch']-1]
                for j,pitch in enumerate([0,7,14,15 if root in (45,40,38) else 16,22]):
                    instrument(buf,.04+j*.29,root+pitch,.048/(1+j*.28),5,.19*(-1)**j)
                    instrument(buf,.05+j*.18,root+pitch,.010,11,.24*(-1)**j,True)
            if i%4==0:
                for j,p in enumerate([76,71,69,64,57] if last else [67,64,59]):
                    instrument(buf,frames/FPS-(5.6 if last else 3.3)+j*.32,p,.026 if not last else .043,3.5,.16*(-1)**j)
            if i in (1,2,5,6,13,14,15,17,18,19,21,22,23,24,26,28,30,31,32):
                for k,beat in enumerate(beats[1:]):
                    if k in (1,4,7):
                        instrument(buf,beat/FPS,[76,72,69][k//3],.014,.65)
                    if k in (2,6) and i in (1,5,13,14,17,18,22,23,31,32):
                        rng=np.random.default_rng(i*100+k)
                        fx=signal.sosfilt(signal.butter(2,[600,4700],fs=SR,btype='bandpass',output='sos'),rng.normal(size=8100))
                        fx*=.027*np.exp(-np.arange(len(fx))/1300)
                        pos=beat*R+int(.42*SR)
                        buf[pos:pos+len(fx)]+=fx[:,None]
            # Early, quiet reflections on the chapter punctuation only.
            for delay,gain in [(.119,.13),(.227,.09),(.351,.07)]:
                d=int(delay*SR);buf[d:]+=buf[:-d,::-1]*gain
            off=round(lead*SR)
            buf[off:off+len(x)]+=x[:,None]
            buf[-4800:]*=np.linspace(1,0,4800)[:,None]
            target.write(np.clip(buf,-.98,.98))
            for a,b,t in subs:
                captions.append(f'{len(captions)+1}\n{stamp((base+a)/FPS)} --> {stamp((base+b)/FPS)}\n{t}\n')
            timeline.append(f'{stamp(base/FPS)[:8]}  {order:02d}  {s["title"]}')
            base+=frames
    (OUT/'timeline.json').write_text(json.dumps(data,ensure_ascii=False))
    Path('../film/Microservices.zh-CN.srt').write_text('\n'.join(captions))
    Path('../film/chapters.txt').write_text('\n'.join(timeline)+'\n')
    ends=chapters[1:]+[[base,'']]
    (OUT/'chapters.txt').write_text(';FFMETADATA1\ntitle=仓颉微服务开发 · 从一次请求到独立发布\nartist=SunriseSummer\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/24\nSTART={a}\nEND={b}\ntitle={name}\n' for (a,name),(b,_) in zip(chapters,ends)))
    print(stamp(base/FPS),len(captions),'captions',base,'frames')
if __name__=='__main__':make()
