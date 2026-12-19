"""Original score in five-note cells. No recorded music or sampled TV themes."""
import math
from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
import tinysoundfont as ts
from edit import WORK, SR

def samples(x):
    return round(SR*x)

def env(a,attack=.05,release=.2):
    for dur,back in [(attack,False),(release,True)]:
        m=min(len(a),max(0,samples(dur)))
        if m:
            v=(.5-.5*np.cos(np.linspace(0,math.pi,m,dtype='float32')))
            if a.ndim==2:v=v[:,None]
            if back:a[-m:]*=v[::-1]
            else:a[:m]*=v
    return a
def shape(a,cut,mode='highpass',order=2):
    return sosfilt(butter(order,cut,btype=mode,fs=SR,output='sos'),a,axis=0).astype('float32')

# Form, tempo and arrangement change at scene cuts. Pitches are MIDI numbers.
THEMES={
    'paper': (104,[0,3,2,7,-2], [0,-2,-5,-7], 4),
    'rain':  ( 62,[7,5,3,2,0], [0,-4,-7,-2], 4),
    'lift':  (108,[0,7,5,3,10],[0,-4,3,-2],4),
    'clock': (119,[0,2,7,3,2],[0,-4,-2,-7],4),
    'road':  (115,[3,2,0,7,10],[0,3,-2,-7],4),
    'end':   ( 82,[0,7,5,3,2],[0,-4,3,-2,0,-4,-7,-2],4),
    'loop':  (143,[0,0,2,3,2],[0,-2,-4,-5],3),
    'one':   ( 90,[0,7,5,3,2],[0,-4,-7,-2],4)
}
# Harmony lives in D minor. Preserve chord quality when the root moves.
CHORDS={0:[0,3,7,14],-4:[0,4,7,11],3:[0,4,7,14],-2:[0,4,7,14],-7:[0,3,7,14],-5:[0,3,7,10]}
PRESETS=[0,49,45,42,60,11,47,48,71,9,43,46] # piano, strings, pizz., cello, horn...

class Phrase:
    def __init__(self,dur):
        self.n=samples(dur)
        self.events=[]
    def note(self,at,length,c,n,v):
        st=max(0,samples(at));en=min(self.n,samples(at+length))
        if en<=st:return
        self.events.extend([(st,1,c,int(n),min(115,int(v))),(en,0,c,int(n),0)])
    def sound(self):
        soundfont=WORK/'general.sf2'
        if not soundfont.exists():raise FileNotFoundError('Missing GeneralUser GS. Run studio/fetch.py first.')
        s=ts.Synth(samplerate=SR);sf=s.sfload(str(soundfont))
        for channel,program in enumerate(PRESETS):s.program_select(channel,sf,0,program)
        out=np.zeros((self.n,2),np.float32);pos=0
        self.events.append((self.n,0,-1,0,0))
        for i,action,c,n,v in sorted(self.events):
            if i>pos:
                out[pos:i]=np.frombuffer(s.generate(i-pos),dtype='float32').reshape(-1,2)
                pos=i
            if c<0:break
            if action:s.noteon(c,n,v)
            else:s.noteoff(c,n)
        return out

def render(style,duration,transpose=0):
    rng=np.random.default_rng(7191+transpose)
    bpm,motif,roots,meter=THEMES[style]
    beat=60/bpm
    ph=Phrase(duration)
    bright=style in ('lift','road','end')
    bottom=38+transpose
    last=duration-(2.9 if style in ('end','rain','one') else .81)
    for j,start in enumerate(np.arange(.07,last,beat*meter)):
        off=roots[j%len(roots)]
        r=bottom+off
        tones=CHORDS[off]
        def n(c,when,dur,p,vel):
            if start+beat*when<last:
                ph.note(start+beat*when+float(rng.uniform(.001,.016)),beat*dur,c,p,vel+rng.integers(-3,4))
        if style not in ('paper','loop'):
            n(3,0,meter-.14,r,48 if style=='rain' else 58)
            for i,p in enumerate(tones[1:]):
                n(1,.01*i,meter+.2,r+p+12,34+4*i if style=='rain' else 45+3*i)
        if style in ('loop','paper','clock'):
            n(2,0,.5,r+12,79)
            n(2,1,.4,r+19,69)
            n(2,2,.4,r+tones[1]+12,64)
            n(8,.55,.36,r+24+tones[1],45)
            if j%2==0:n(5,.49,.5,r+31,36)
            if style=='loop':
                n(2,2.5,.25,r+24,64)
                n(2,1.5,.25,r+24+tones[1],52)
        if style in ('rain','end','one','road'):
            n(0,0,2.4,r+12,60)
            n(0,.47,1.6,r+19,45)
            n(0,1.11,1.8,r+24+tones[1],43)
            if j%2:n(0,2.51,1.35,r+tones[3]+12,38)
        if style in ('clock','lift','road'):
            for z in range(meter*2):
                m=[0,7,12,7,tones[1],7,12,14][z]
                n(2 if style=='clock' else 7,z*.5,.31,r+12+m,49 if z%2 else 65)
            n(6,0,.73,r,65 if j%2==0 else 47)
            if j%2:n(6,3.52,.34,r+7,46)
        if bright and (j>=1 or style=='lift'):
            n(4,0,2.84,r+12+tones[1],56)
            n(4,3,1,r+19,49)
        if j%2==0:
            for v,(m,offset) in enumerate(zip(motif,[0,1.52,2.51,3,5.0])):
                c=0 if style in ('one','end','rain','road') else (4 if style=='lift' else 2)
                n(c,offset,[1.38,.81,.38,1.77,1.83][v],bottom+24+m,64 if c!=4 else 73)
                if style=='end' and j>0:n(5,offset+.018,1.42,bottom+36+m,32)
                if style=='lift':n(0,offset,1.13,bottom+36+m,44)
    if style in ('one','rain','end') and duration>5:
        pos=duration-2.69
        for i,o in enumerate([0,7,12,15,26]):
            ph.note(pos+.068*i,2.3,0,bottom+o,57-4*i)
    audio=shape(ph.sound(),46)
    # Very short wall reflections and a subdued tail in the side channel.
    for lag,gain in [(.039,.104),(.073,.114),(.145,.09),(.257,.066),(.392,.049)]:
        d=samples(lag);audio[d:]+=gain*audio[:-d,::-1]
    return env(audio,.13,min(1.82,duration*.19))

def score_sheet():
    # start and end cue IDs, offsets in seconds, arrangement, transposition, target LUFS
    return [
        ('desk',0,'firstfour',-.28,'paper',0,-30),
        ('firstfour',0,'title',-.36,'clock',0,-28),
        ('title',0,'clock',.73,'lift',0,-21),
        ('names',.17,'wait',.06,'rain',0,-30),
        ('wait',.12,'nine',.1,'road',0,-28),
        ('nine',.2,'ole',4.8,'clock',-2,-29),
        ('bus',-.55,'post',-.6,'lift',0,-27),
        ('sar',1.45,'stats',.1,'one',0,-28),
        ('stats',.1,'stats5',2.38,'paper',5,-30),
        ('last',.12,'result',.05,'rain',0,-29),
        ('out',-.33,'promise',-.16,'one',-5,-31),
        ('gill',.11,'cross',-.15,'paper',-2,-30),
        ('cross',0,'fan2',-.22,'loop',0,-27),
        ('bent',.06,'bent2',.16,'clock',-2,-29),
        ('exit',0,'weekend',.12,'rain',-2,-31),
        ('weekend',0,'monday',-.22,'lift',0,-28),
        ('euro17',-.11,'paper',.02,'one',0,-29),
        ('paper',0,'backpost',-.04,'loop',-2,-30),
        ('bridge',-.1,'side',.23,'clock',0,-28),
        ('palmer',0,'meme',0,'loop',5,-31),
        ('cup',0,'extension',-.06,'road',3,-29),
        ('extension',0,'october',.14,'paper',-2,-31),
        ('season25',1.21,'cutback',0,'rain',0,-30),
        ('jan26',-.13,'system',-.1,'lift',0,-28),
        ('system',.1,'ars',.2,'paper',0,-31),
        ('ars',.05,'carrick',-.24,'road',0,-29),
        ('third',-.19,'one',-.12,'clock',2,-27),
        ('back',-.06,'west',-.14,'paper',2,-32),
        ('spring',-.12,'autumn',.44,'lift',0,-28),
        ('autumn',.4,'context',0,'rain',0,-29),
        ('heaven',.25,'analysis',0,'clock',-2,-32),
        ('math',.1,'letter',-.16,'paper',-2,-32),
        ('thirteen',-.02,'two',-.16,'clock',0,-31),
        ('points13',.17,'what',-.22,'one',0,-29),
        ('calendar',.2,'alarm',-.54,'paper',0,-31),
        ('precredit',-.13,'END',-.22,'end',0,-23)]
