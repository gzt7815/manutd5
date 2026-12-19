"""Render resumable H.264 segments, then mux sample-accurate sound and chapters."""
import argparse
import concurrent.futures
import hashlib
import json
import os
import shutil
import subprocess as sp
import time
from pathlib import Path

import av
import cv2
import imageio_ffmpeg
import soundfile as sf
from edit import *
from picture import Film, SEPARATE, W, H

FF=imageio_ffmpeg.get_ffmpeg_exe()
OUT=ROOT/'outputs'
SEG=WORK/'segments'
CODE=Path(__file__).resolve().parent
FILMS={}

def film(cut):
    if cut not in FILMS:FILMS[cut]=Film(cut)
    return FILMS[cut]

def build_id():
    sha=hashlib.sha256()
    for name in ['edit','picture','graphics','footage','lens','render']:
        sha.update((CODE/(name+'.py')).read_bytes())
    return sha.hexdigest()[:9]

def segment_path(cut,e,tag):
    # Never reuse a research-only image in the public export.
    variant=cut if e['id'] in SEPARATE else 'common'
    desc={k:v for k,v in e.items() if k not in ('frame','file')}
    sig=hashlib.sha256(json.dumps(desc,sort_keys=True).encode()).hexdigest()[:10]
    return SEG/tag/f'{variant}-{e["id"]}-{sig}.mp4'

def encode(job):
    cut,k,path,crf=job
    f=film(cut);e=f.ed[k]
    started=time.perf_counter()
    if path.exists() and path.stat().st_size>2400:
        with av.open(str(path)) as src:
            if src.streams.video[0].frames==e['n']:return k,0.,e['n']
    tmp=path.with_suffix('.making.mp4')
    cmd=[FF,'-nostdin','-loglevel','error','-y','-f','rawvideo','-pixel_format','yuv420p','-s:v',f'{W}x{H}',
         '-r',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-threads','4','-preset','veryfast',
         '-crf',str(crf),'-g',str(FPS*3),'-bf','3','-colorspace','smpte170m','-color_range','tv',
         '-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p','-video_track_timescale','25000',str(tmp)]
    proc=sp.Popen(cmd,stdin=sp.PIPE)
    try:
        for i in range(e['n']):
            rgb=f.frame(k,i)
            proc.stdin.write(cv2.cvtColor(rgb,cv2.COLOR_RGB2YUV_I420).data)
    finally:
        proc.stdin.close()
        res=proc.wait()
    if res:raise RuntimeError(f'Encoder failed at {k}, status {res}')
    with av.open(str(tmp)) as src:
        if src.streams.video[0].frames!=e['n']:raise ValueError('Frame count mismatch at '+k)
    tmp.replace(path)
    return k,time.perf_counter()-started,e['n']

def mux(cut,ed,tag):
    root=folder(cut)
    path=root/'segments.txt'
    rels=[os.path.relpath(segment_path(cut,e,tag),root).replace(os.sep,'/') for e in ed.values()]
    if any("'" in s for s in rels):raise ValueError('Unexpected quote in relative segment name')
    path.write_text(''.join(f"file '{s}'\n" for s in rels),encoding='utf8')
    needed=sum(e['n'] for e in ed.values())
    wav=sf.info(root/'mix.wav')
    if wav.frames!=needed*SR//FPS or wav.samplerate!=SR:raise RuntimeError('Run the sound mix first')
    OUT.mkdir(exist_ok=True)
    stem='ManU5-'+cut+'-1080p'
    final=OUT/(stem+'.mp4')
    temp=OUT/(stem+'.partial.mp4')
    cmd=[FF,'-nostdin','-v','warning','-y','-f','concat','-safe','0','-i',str(path),
         '-i',str(root/'mix.wav'),'-f','ffmetadata','-i',str(root/'metadata.txt'),
         '-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-c:v','copy',
         '-video_track_timescale','25000','-c:a','aac','-b:a','192k','-ar','48000',
         '-metadata:s:a:0','language=zho','-movflags','+faststart',str(temp)]
    sp.run(cmd,check=True)
    with av.open(str(temp)) as mov:
        assert mov.streams.video[0].frames==needed
        assert abs(mov.duration/1e6-needed/FPS)<.05
    temp.replace(final)
    for ext in ('srt','vtt'):shutil.copyfile(root/('ManU5.'+ext),OUT/(stem+'.'+ext))
    print(cut,needed,'frames',round(final.stat().st_size/1e6,2),'MB',final,flush=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('cuts',nargs='*',default=['open'])
    p.add_argument('--jobs',type=int,default=2)
    p.add_argument('--crf',type=int,default=17)
    p.add_argument('--only',nargs='+')
    p.add_argument('--no-mux',action='store_true')
    args=p.parse_args()
    tag=build_id()+'-'+str(args.crf)
    (SEG/tag).mkdir(parents=True,exist_ok=True)
    edits={cut:write_edit(cut) for cut in args.cuts}
    todo={}
    for cut,ed in edits.items():
        for key,e in ed.items():
            if args.only and key not in args.only:continue
            path=segment_path(cut,e,tag)
            if path not in todo:todo[path]=(cut,key,path,args.crf)
    print('build',tag,len(todo),'segments',flush=True)
    start=time.monotonic()
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for i,(k,t,n) in enumerate(pool.map(encode,todo.values())):
            print(f'{i+1:03d}/{len(todo):03d} {k:14s} {n}f  {t:.1f}s   elapsed {time.monotonic()-start:.1f}s',flush=True)
    if not args.no_mux and not args.only:
        for cut,ed in edits.items():mux(cut,ed,tag)

if __name__=='__main__':main()
