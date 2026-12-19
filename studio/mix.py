"""48 kHz stereo dialogue edit, foley, archive production sound, original music."""
import argparse
import hashlib
import math
import subprocess
from pathlib import Path
import imageio_ffmpeg
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, lfilter
from scipy.ndimage import maximum_filter1d, uniform_filter1d
import pyloudnorm as pyln
from edit import *
from music import samples, shape, env, render, score_sheet

METER=pyln.Meter(SR)
FF=imageio_ffmpeg.get_ffmpeg_exe()
PART=WORK/'sound'
PART.mkdir(parents=True,exist_ok=True)

def db_gain(x):
    return 10**(float(x)/20)

def normal(x,level):
    # Short isolated impulses are represented by their peak instead of integrated loudness.
    if len(x)<SR*.42:gain=db_gain(level+9)/(1e-5+np.max(np.abs(x)))
    else:
        measure=METER.integrated_loudness(x)
        gain=db_gain(level-measure) if np.isfinite(measure) else 1
    return np.asarray(x*min(gain,120),dtype='float32')

def decode(asset,start=0,dur=None):
    p=Path(asset);s=start
    if p.suffix=='.mp3':
        x,rate=sf.read(p,dtype='float32',always_2d=True)
        x=x[round(rate*s):round(rate*(s+dur)) if dur else None]
        if rate!=SR:
            g=math.gcd(SR,rate)
            x=resample_poly(x,SR//g,rate//g,axis=0)
        if x.shape[1]==1:x=x.repeat(2,axis=1)
    else:
        cmd=[FF,'-nostdin','-v','error','-ss',str(s),'-i',str(p),'-t',str(dur),'-vn','-ac','2','-ar',str(SR),'-f','f32le','-']
        x=np.frombuffer(subprocess.check_output(cmd),'<f4').copy().reshape((-1,2))
    return x[:samples(dur)] if dur else x

def tick(i=1):
    t=np.arange(samples(.105))/SR
    f=1295 if i%2 else 985
    x=(np.sin(2*np.pi*f*t)+.43*np.sin(2*np.pi*f*2.72*t)+.9*np.random.default_rng(i).normal(size=t.shape))*np.exp(-t*101)
    return env(np.float32(x),.0007,.02)

def hit(n=1):
    rng=np.random.default_rng(417+n)
    t=np.arange(samples(1.57))/SR
    x=np.sin(math.tau*(54*t+6.5*(1-np.exp(-t*17))))*np.exp(-t*3.9)
    x+=.32*np.exp(-t*8.8)*np.sin(math.tau*112*t)
    x+=.75*shape(rng.normal(size=len(t)),840,'lowpass')*np.exp(-t*21.1)
    return env(np.float32(x),.002,.17)

def ping():
    t=np.arange(samples(.47))/SR
    x=(np.sin(math.tau*880*t)+.27*np.sin(math.tau*1760*t))*np.exp(-t*11)
    return env(np.float32(x),.006,.06)

def instrument(style,dur,tonic):
    library=Path(__file__).parent/'music.py'
    sig=hashlib.sha256(library.read_bytes()).hexdigest()[:7]
    path=PART/f'{style}-{tonic}-{samples(dur)}-{sig}.wav'
    if not path.is_file():
        a=render(style,dur,tonic)
        sf.write(path,a,SR,subtype='FLOAT')
        return a
    return sf.read(path,dtype='float32')[0]

def put(buffer,x,start,level=None,bal=0):
    n=samples(start)
    lo,hi=max(n,0),min(n+len(x),len(buffer))
    if hi<=lo:return
    if x.ndim==1:x=np.stack([x,x],axis=1)
    if level is not None:x=normal(x,level)
    if bal:x=x*np.array([1-max(0,bal),1+min(0,bal)],np.float32)
    buffer[lo:hi]+=x[lo-n:hi-n]

def timed(ed):
    sheet={k:seconds(e['frame']) for k,e in ed.items()}
    sheet['END']=seconds(sum(e['n'] for e in ed.values()))
    return sheet

def dialogue(mix,ed):
    for k,e in ed.items():
        if not e['file']:continue
        where=seconds(e['frame']+e['lead']);dur=seconds(e['body'])
        x=decode(e['file'],e['offset'],dur)
        if len(x)<samples(dur-.05):raise ValueError(f'Short source {k}, {len(x)/SR}, need {dur}')
        role=e['speaker']
        if role=='fan':
            # A little telephone bandwidth and a single room reflection distinguish the caller.
            x=shape(shape(x,150),6400,'lowpass')
            d=samples(.035);x[d:]+=.082*x[:-d,::-1]
            x=np.float32(np.tanh(x*2.2))
        elif role in ['guest','saf']:
            x=shape(x,78)
            # Let the picture hold through the pause without catching the next syllable.
            exit_audio={'meme':4.06,'carrick':12.50}.get(k)
            if exit_audio:
                env(x[:samples(exit_audio)],0,.072)
                x[samples(exit_audio):]=0
        elif role in ['vo','news']:
            x=shape(x,68)
        x=env(x,.006 if role=='guest' else .019,.026 if role=='guest' else .043)
        if k=='jan' and role=='guest':env(x,.005,.018)
        put(mix,x,where,-16.0 if role=='vo' else -16.3 if role!='newsreel' else -17.6)

def score(mix,tm):
    for a,d,b,e,style,tr,level in score_sheet():
        k=tm[a]+d;end=tm[b]+e
        print('score',a,b,style,round(end-k,1),flush=True)
        x=instrument(style,end-k,tr)
        put(mix,x,k,level)

def field(mix,tm,cut):
    def ambience(k,d,file,s,duration,level,fi=.47,fo=.8,bal=0):
        pic=WORK/'archive'/file
        x=shape(decode(pic,s,duration),65)
        put(mix,env(x,fi,fo),tm[k]+d,level,bal)
    def stadium(k,d,length,level=-35,s=30):
        ambience(k,d,'villa.webm',s,length,level,.68,.64)
    ambience('visit',-.42,'tram.webm',41,6,-34)
    ambience('clock',-.47,'tram.webm',75,8.55,-37)
    stadium('wembley',.1,13.8,-35,35)
    stadium('bruce',.23,10.45,-34,22.6)
    stadium('header',.91,6.94,-30,8.51)
    stadium('barca',-.32,12.4,-34,39)
    stadium('keeper',-.14,13.68,-33,126)
    stadium('teddy',3.02,5.19,-28.6,141.82)
    stadium('corner',-.11,7.16,-34,44)
    if cut=='studio':
        # The Cantonese call and the stadium are from the very same 1999 broadcast.
        v=decode(WORK/'review/corners.mp4',158.0,7.87)
        v=normal(shape(v,71),-18.1)
        v[:samples(2.45)]*=np.interp(np.arange(samples(2.45))/SR,[0,1.96,2.43],[.18,.2,1.])[:,None]
        put(mix,env(v,.25,.34),tm['ole']+3.32)
    else:
        ambience('ole',2.50,'villa.webm',140.98,8.5,-22,.89,.65)
    ambience('bus',.3,'training.webm',1,7,-33.5)
    stadium('moscow',1.5,8.61,-35,31)
    stadium('sar',-.18,8.47,-30,62)
    stadium('watch',.22,8.5,-35,47)
    ambience('last',-.04,'training.webm',3.2,9.23,-32)
    stadium('handover',.05,6.25,-34,32)
    stadium('moyes',.15,13.35,-35,38)
    stadium('bent',-.3,7.46,-33.4,23)
    stadium('weekend',2.4,4.82,-31,147)
    stadium('euro17',.52,4.42,-33,106)
    stadium('backpost',-.1,5.47,-28,143.2)
    # Continuous 140.8–156.44 s. No other sound replaces the stand microphone.
    ambience('villa',.4,'villa.webm',26.6,3.72,-29,.48,.18)
    ambience('villa2',0,'villa.webm',1.91,7.64,-30,.1,.08)
    ambience('villa3',2,'villa.webm',62.28,2.2,-31,.06,.12)
    x=normal(decode(WORK/'archive/villa.webm',140.8,15.64),-17.8)
    v=np.interp(np.arange(len(x))/SR,[0,2.51,3.23,7.6,8.8,14.8,15.64],[.36,.49,1.,.90,.24,.19,0])
    x*=v[:,None]
    put(mix,env(x,.095,.42),tm['villa4'])
    stadium('bridge',.1,11,-34,32)
    stadium('cup',.35,9.41,-32,155)
    stadium('season25',.22,6,-35,25)
    stadium('jan26',.35,5.27,-33,9)
    stadium('ars',.07,6.33,-31,67)
    stadium('third',-.16,7.78,-31,63.9)
    stadium('fivestart',.2,10,-34.5,112)
    stadium('sesko',-.55,5.58,-30,59)
    stadium('back',.21,5.9,-36,18)
    ambience('spring',-.22,'training.webm',11,8,-34)
    stadium('december',.1,6.5,-35,25)
    stadium('heaven',.2,6.41,-35,35)
    stadium('mateta',-.08,5.75,-34,60)
    if cut=='open':stadium('live',-.1,6,-29,142)
    ambience('notyet',.13,'tram.webm',53,7.8,-38)
    ambience('end',.52,'tram.webm',99,3.2,-37)
    stadium('precredit',1.52,12,-30,144)

def foley(mix,tm):
    snip=shape(decode(WORK/'archive/snip.mp3',0,2.39),210)
    for k,s,l,v in [('vow',-.22,1.31,-28),('five',4.67,.48,-23),('fifth',2.5,.52,-24),
                    ('cutback',-.12,1.03,-24),('one',1.17,.5,-26),('end',2.25,.48,-20)]:
        put(mix,env(snip[:samples(l)].copy(),.012,.048),tm[k]+s,v,.21)
    for i,(key,n) in enumerate([('gap',3),('clock',7),('nine',4),('watch',4),('brom',3),('minute90',5),('calendar',3),('alarm',4)]):
        for j in range(n):put(mix,tick(i*7+j),tm[key]+.11+j,-31.4 if key!='alarm' else -27.5,-.21)
    for i,k in enumerate(['firstfour','stats4','cross','cross2','cross3','count','twoPens','fan3','loss','hair']):
        points={'firstfour':[2.82,3.28,3.74,4.20],'stats4':[.13,.98,1.82],'count':[0,.62,1.07,1.35,1.56,1.74,1.9,2.03,2.16,2.28,2.4,2.52,2.64,2.76,2.88,3],
                'twoPens':[.1,.57,1.71],'fan3':[.94,1.82,2.91],'loss':[.2,.6,1.0,1.4,1.8],'hair':[.41,.80,1.19]}.get(k,[.04])
        for j,sec in enumerate(points):put(mix,tick(i+j),tm[k]+sec,-30 if k!='count' else -36.6,(j%2-.5)*.36)
    for i,(k,s,v) in enumerate([('title',.08,-20),('europe68',.12,-30),('stats5',2.82,-27),
        ('result',.1,-29),('bent2',.08,-31),('side',2.95,-31),('fifteen',.09,-31),('whistle',0,-31),
        ('diff',3.49,-32),('precredit',.08,-24)]):
        put(mix,hit(i),tm[k]+s,v)
    for i,at in enumerate([.10,1.35,2.64,3.96,5.34]):put(mix,tick(i),tm['roll']+at,-27.2)
    put(mix,ping(),tm['alarm']+1.49,-25.5)
    put(mix,ping()*.65,tm['alarm']+1.65,-28.3)

def limit(mix):
    """Linked peak control with look-ahead. Process short blocks with overlap."""
    block=8*SR;pad=samples(.23)
    ring=np.zeros((pad,2),dtype='float32')
    for i in range(0,len(mix),block):
        a=mix[i:i+block+pad];n=min(block,len(mix)-i)
        peak=np.max(np.abs(np.concatenate((ring,a))),axis=1)
        active=maximum_filter1d(peak,samples(.074))
        env0=uniform_filter1d(np.minimum(1,.814/np.maximum(.01,active)),samples(.055))
        ring=a[n-pad:n].copy() if n>=pad else ring
        a[:n]*=env0[pad:pad+n,None]
    return mix

def build(cut):
    ed=write_edit(cut);tm=timed(ed)
    mix=np.zeros((samples(tm['END']),2),np.float32)
    print('dialogue',cut,flush=True)
    dialogue(mix,ed)
    print('location audio',flush=True)
    field(mix,tm,cut)
    foley(mix,tm)
    score(mix,tm)
    limit(mix)
    assert np.isfinite(mix).all()
    print('samples',len(mix),'max',round(float(np.max(np.abs(mix))),4),flush=True)
    sf.write(folder(cut)/'mix.wav',mix,SR,subtype='PCM_24')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('cuts',nargs='*',default=['open'])
    for name in parser.parse_args().cuts:build(name)
