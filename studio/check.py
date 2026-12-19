"""Read the exported file rather than trusting container duration or the render log."""
import argparse
import json
import math
from pathlib import Path
import re
import subprocess as sp
import av
import imageio_ffmpeg
import numpy as np
from edit import CHAPTERS, FPS, SR, ROOT, WORK, folder, stamp
from credits import build
from fetch import ARCHIVE, valid

def archive():
    assert build()==(ROOT/'CREDITS.md').read_text(encoding='utf8')
    assert all(valid(WORK/key,obj) for key,obj in ARCHIVE.items())
    assert all(x['page'].startswith('https://') and x['license'] for x in ARCHIVE.values())
    print(len(ARCHIVE),'verified archive files')

def movie(name,cut):
    base=folder(cut)
    edit=json.loads((base/'edit.json').read_text(encoding='utf8'))
    total=sum(e['n'] for e in edit.values())
    lines=0;last=0
    for k,e in edit.items():
        assert e['frame']==last,(k,last,e['frame'])
        file=e['file']
        if cut=='open':
            assert e['speaker'] not in ('guest','saf')
            if file:assert 'review' not in Path(file).parts
        a=0
        for start,end,t in e['subs']:
            assert a<=start<end<=e['n'] and t,(k,start,end,t)
            a=end;lines+=1
        last+=e['n']
    if cut=='open':
        segments=(base/'segments.txt').read_text(encoding='utf8')
        assert '/studio-' not in segments
    srt=(base/'ManU5.srt').read_text(encoding='utf8')
    assert srt.count(' --> ')==lines
    f=Path(name) if name else ROOT/'outputs'/('ManU5-'+cut+'-1080p.mp4')
    with av.open(str(f)) as p:
        v=p.streams.video[0];a=p.streams.audio[0]
        assert v.codec_context.name=='h264' and v.average_rate==FPS
        assert a.codec_context.name=='aac' and a.codec_context.sample_rate==SR
        assert abs(float(a.duration*a.time_base)-total/FPS)<.05
        assert abs(float(v.duration*v.time_base)-total/FPS)<.04
        assert v.frames==total
        chapters=p.chapters() if callable(p.chapters) else p.chapters
        assert len(chapters)==len(CHAPTERS),(len(chapters),len(CHAPTERS))
        for j,(k,title) in enumerate(CHAPTERS):
            info=chapters[j];at=info['start']*float(info['time_base'])
            assert abs(at-edit[k]['frame']/FPS)<.03,(k,at)
            assert info['metadata']['title']==title
        print(cut,stamp(total),lines,'subs',len(chapters),'chapters',v.codec_context.width,'x',v.codec_context.height,flush=True)
        v.codec_context.thread_type='AUTO';v.codec_context.thread_count=4
        count=0
        for frame in p.decode(v):
            assert abs(float(frame.pts*frame.time_base)-count/FPS)<.001,(count,frame.pts)
            count+=1
        assert count==total
        print(count,'continuous video frames decoded',flush=True)
    result=sp.run([imageio_ffmpeg.get_ffmpeg_exe(),'-nostdin','-nostats','-i',str(f),'-vn',
                   '-af','silencedetect=noise=-50dB:d=2.0,ebur128=peak=true:framelog=verbose',
                   '-f','null','-'],stderr=sp.PIPE,check=True)
    msg=result.stderr.decode('utf8','replace')
    print(msg.split('Summary:')[-1][-315:])
    print('silence > 2 s',re.findall(r'silence_start: ([0-9.]+)',msg))
    assert not any(x in msg for x in ('Invalid data found','Error while decoding','non monotonically','corrupt decoded frame'))
    return total

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('cuts',nargs='*',default=['open'])
    p.add_argument('--file',type=Path)
    p.add_argument('--archive',action='store_true')
    a=p.parse_args()
    if a.archive:archive()
    if a.file:assert len(a.cuts)==1
    for cut in a.cuts:movie(a.file,cut)
