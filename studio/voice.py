"""Render only original lines. Quoted dialogue never goes through the speech engine."""
import argparse
import asyncio
import hashlib
import json
import os
from pathlib import Path
import sys

import edge_tts

ROOT = Path(__file__).resolve().parents[1]
WORK = Path(os.environ.get('MANU5_CACHE', ROOT / '.cache')).resolve()
VOICES = WORK/'voice'
def read_script():
    return json.loads((ROOT / 'film/script.json').read_text(encoding='utf8'))

def voice_settings(item):
    text = item.get('spoken', item['line']).replace('|','')
    voice,rate,pitch = ('zh-CN-YunxiNeural','+12%','-2Hz') if item.get('speaker')=='fan' else ('zh-CN-YunjianNeural','-3%','-6Hz')
    return dict(text=text, voice=item.get('voice',voice), rate=item.get('rate',rate), pitch=item.get('pitch',pitch))

def voice_path(item):
    sig = hashlib.sha256(json.dumps(voice_settings(item),sort_keys=True).encode()).hexdigest()[:10]
    return VOICES/(item['id']+'-'+sig+'.mp3')

async def produce(item,active):
    if not item['line']:
        return
    p = voice_path(item)
    if p.exists() and p.stat().st_size > 1200 and p.with_suffix('.json').exists():
        return
    async with active:
        for attempt in range(5):
            try:
                reader=edge_tts.Communicate(**voice_settings(item),boundary='WordBoundary',connect_timeout=30,receive_timeout=50)
                marks=[]; packet=bytearray()
                async for part in reader.stream():
                    if part['type']=='audio':
                        packet.extend(part['data'])
                    elif part['type']=='WordBoundary':
                        marks.append([part['offset']/1e7,part['duration']/1e7,part['text']])
                if len(packet)<1200:
                    raise ValueError('Empty narration')
                p.write_bytes(packet)
                p.with_suffix('.json').write_text(json.dumps(marks,ensure_ascii=False),encoding='utf8')
                print(item['id'],round(len(packet)/6000,2),len(marks),flush=True)
                await asyncio.sleep(0.65)
                return
            except Exception as err:
                print('retry',item['id'],attempt,type(err).__name__,flush=True)
                await asyncio.sleep(min(26,2**(attempt+1)))
        print('Failed:',item['id'],flush=True)

async def build(only,jobs):
    VOICES.mkdir(parents=True,exist_ok=True)
    group=[e for e in read_script() if e['line'] and (not only or e['id'] in only)]
    active=asyncio.Semaphore(jobs)
    await asyncio.gather(*(produce(item,active) for item in group))
    missing=[e['id'] for e in group if not voice_path(e).is_file()]
    if missing:
        sys.exit('Missing files for '+', '.join(missing))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('lines',nargs='*')
    parser.add_argument('--jobs',type=int,default=3)
    args=parser.parse_args()
    asyncio.run(build(args.lines,args.jobs))
