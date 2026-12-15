import asyncio, edge_tts, json, re, hashlib, sys
from pathlib import Path

ILLUSTRATIONS = [1, 9, 12, 7, 5, 8, 10, 11, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32]

def scenes():
    out=[]; ch=0
    for block in Path('script.txt').read_text().strip().split('\n\n'):
        lines=block.strip().splitlines()
        if not lines: continue
        if lines[0].startswith('# '):
            ch+=1
            name,english=lines.pop(0)[2:].split(' / ')
        mode,title,*tags=lines.pop(0).split('|')
        assert len(lines)==10, (title, lines)
        sid=len(out)+1
        out.append(dict(sid=sid,viz=ILLUSTRATIONS[sid-1],ch=ch,name=name,en=english,mode=mode,title=title,tags=tags,lines=lines))
    return out

async def record(i,s,sem):
    spoken=''.join(s['lines'])
    voice='zh-CN-YunyangNeural'
    rate='+1%'
    key=hashlib.sha256((spoken+voice+rate).encode()).hexdigest()
    f=Path(f'voice/{i:02d}')
    meta=f.with_suffix('.json')
    if meta.exists() and json.loads(meta.read_text())['hash']==key and f.with_suffix('.mp3').exists():return
    async with sem:
        for t in range(6):
            try:
                data=bytearray()
                marks=[]
                stream=edge_tts.Communicate(spoken,voice,rate=rate,boundary="WordBoundary")
                async for msg in stream.stream():
                    if msg['type']=='audio': data.extend(msg['data'])
                    else: marks.append([msg['offset']/1e7,msg['duration']/1e7,msg['text']])
                assert len(data)>40000 and len(marks)>10
                f.with_suffix('.mp3').write_bytes(data)
                meta.write_text(json.dumps(dict(hash=key,voice=voice,rate=rate,words=marks),ensure_ascii=False))
                print(i,s['title'],len(data)//6000,len(marks),flush=True)
                return
            except Exception as e:
                print(i,type(e).__name__,str(e)[:110],flush=True)
                await asyncio.sleep(t*4+2)
        raise ValueError(i)
async def main():
    Path("voice").mkdir(exist_ok=True)
    sem=asyncio.Semaphore(3)
    await asyncio.gather(*(record(s["sid"],s,sem) for s in scenes()))
if __name__=='__main__':asyncio.run(main())
