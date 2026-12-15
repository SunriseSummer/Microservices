import os
import subprocess as sp
import numpy as np
from pathlib import Path
import av
os.chdir(Path(__file__).resolve().parent)
from render import shots,frame
sample={}
for shot in shots:
 for j in range(10):
  sample[shot['base']+shot['beats'][j]+14]=(shot,shot['beats'][j]+14)
buf=np.empty((1080,1920,4),np.uint8)
errors=[]
with av.open('../film/Microservices.mp4') as obj:
 v=obj.streams.video[0];v.cctx.thread_type='AUTO'
 for data in obj.decode(video=0):
  t=round(data.pts*data.time_base*24)
  if t not in sample:continue
  s,f=sample.pop(t)
  frame(s,f,buf)
  original=buf[::4,::4,:3].astype(float)
  decoded=data.to_ndarray(format='rgb24')[::4,::4].astype(float)
  errors.append((np.mean(abs(original-decoded)),t))
print('matched',len(errors),'missed',list(sample)[:20],'worst error',max(errors),flush=True)
assert len(errors)==10*len(shots) and not sample and max(errors)[0]<7


# Sample only the teaching area, omitting the title band and subtitles.
v=sp.check_output(['ffmpeg','-loglevel','error','-threads','4','-i','../film/Microservices.mp4','-an','-filter_threads','2','-vf','fps=2,scale=240:135,format=gray','-f','rawvideo','-'])
a=np.frombuffer(v,np.uint8).reshape(-1,135,240)[:,26:110,15:225].astype(np.int16)
d=(abs(a[1:]-a[:-1])>16).mean((1,2))
for thresh in [.001,.005,.01]:
 m=1-d.__ge__(thresh);n=np.where(np.diff(np.r_[0,m,0]))[0].reshape(-1,2);print(thresh,'still_ratio',round(m.mean(),3), 'longest',sorted([(float((j-i)*.5),float(i*.5)) for i,j in n],reverse=True)[:10])
