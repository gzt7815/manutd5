"""Single frame-accurate edit map shared by picture, mix and captions."""
import math
import json
import re
from pathlib import Path

from voice import ROOT, WORK, read_script, voice_path

FPS = 25
SR = 48000
CHAPTERS = [
    ('jan','同一张桌子'),('clock','墙上的钟'),('barca','两个角球'),('stats','弗格森时间'),
    ('last','最后一个五'),('handover','六年合同'),('moyes','第八十一次'),('weekend','星期一'),('villa','看台上的镜头'),
    ('bridge','祖训'),('extension','续约'),
    ('jan26','前四部'),('fivestart','第五场'),('autumn','谁在保级'),
    ('thirteen','先丢一球'),('alarm','纯路人'),('credits','片尾')
]

def seconds(frame):
    return frame/FPS

def frames(t):
    return int(round(t*FPS))

def stamp(f,sep=','):
    ms=round(1000*f/FPS)
    return f'{ms//3600000:02d}:{(ms//60000)%60:02d}:{(ms//1000)%60:02d}{sep}{ms%1000:03d}'

def folder(cut):
    path=WORK/'build'/cut
    path.mkdir(exist_ok=True,parents=True)
    return path

def clean(s):
    return re.sub(r'[^a-zA-Z0-9一-龥〇]','',s)

def transcript(item,marks,body):
    """Map editorial phrase breaks to the word boundaries in the actual recording."""
    parts=item['line'].split('|')
    words=''.join(clean(w[2]) for w in marks)
    total=clean(item['line'])
    ends=[]
    for i in range(1,len(parts)):
        n=len(clean(''.join(parts[:i])))
        if total!=words:
            n=round(len(words)*n/len(total))
        count=0
        for j,(start,dur,word) in enumerate(marks[:-1]):
            count+=len(clean(word))
            if count>=n:
                stop=start+dur
                ends.append(frames(max(stop,min(stop+.32,marks[j+1][0]-.05))))
                break
    assert len(ends)==len(parts)-1, item['id']
    starts=[0]+ends
    return [(x,y,t.rstrip('，。')) for x,y,t in zip(starts,ends+[body],parts)]

def make_edit(cut='open'):
    assert cut in ('open','studio')
    dialog=WORK/'review/dialogue.json'
    quotes=json.loads(dialog.read_text(encoding='utf8')) if cut=='studio' and dialog.is_file() else {}
    ed={}; pos=0
    for cue in read_script():
        key=cue['id']
        assert key not in ed
        speaker=cue.get('speaker','vo')
        lead=frames(cue.get('lead',.06))
        tail=frames(cue['tail'])
        subs=[]; asset=None; start=0
        if cue.get('insert') and cut=='studio':
            q=cue['insert']
            asset=WORK/'review'/(q['clip']+'.mp4')
            if not asset.exists():raise FileNotFoundError(asset)
            body=frames(q['seconds']);start=q['start'];speaker='guest'
            lead=0
            tail={'jan':0,'dec':6,'west':10,'analysis':8,'letter':4,'live':6,
                  'meme':8,'twoPens':19,'carrick':9,'promise':2}[key]
            subs=[(frames(x),min(body,frames(y)),s) for x,y,s in quotes.get(key,[])]
            if key=='promise':
                speaker='saf'
                subs=[(frames(.43),frames(2.14),'你们现在的任务'),(frames(2.14),frames(5.48),'就是支持我们的新主教练')]
        elif cue['line']:
            asset=voice_path(cue)
            marks=json.loads(asset.with_suffix('.json').read_text(encoding='utf8'))
            body=math.ceil((marks[-1][0]+marks[-1][1]+.15)*FPS)
            subs=transcript(cue,marks,body)
        elif key=='news':
            lead=0; tail=3
            asset=WORK/'archive/news.ogv';start=36.59;body=101;speaker='newsreel'
            subs=[(0,body,'乘客名单上，有曼联足球队')]
        else:
            body=0;lead=0
        # Let the Cantonese commentary breathe between the narrator's two sentences.
        if key=='corner':tail+=frames(.36)
        if key=='ole':
            tail+=frames(3.08)
            if cut=='studio':
                tail+=frames(1.48)
                subs.extend([(frames(5.96)-lead,frames(7.13)-lead,'角球开出来了！'),
                             (frames(7.61)-lead,frames(8.88)-lead,'补时阶段'),
                             (frames(8.92)-lead,frames(10.84)-lead,'索尔斯克亚！')])
        if key=='keeper2':tail+=frames(.64)
        if key=='last2':tail+=frames(.50)
        if key=='fan1':lead+=frames(.42)
        if key=='fan2':lead+=frames(.35)
        if key=='villa4':tail+=frames(1.45)
        if key=='two':lead+=frames(.32)
        if key=='fan4':lead+=frames(.38)
        if key=='time':lead+=frames(.50)
        n=lead+body+tail
        assert n>0
        ed[key]=dict(id=key,frame=pos,n=n,lead=lead,body=body,tail=tail,
            file=str(asset) if asset else None,offset=start,speaker=speaker,subs=[
            (x+lead,y+lead,s) for x,y,s in subs])
        pos+=n
    return ed

def captions(ed):
    for row in ed.values():
        for x,y,t in row['subs']:
            yield row['frame']+x,row['frame']+y,t,('cantonese' if row['id']=='ole' and x>=frames(5.96) else row['speaker'])

def write_edit(cut):
    ed=make_edit(cut)
    path=folder(cut)
    (path/'edit.json').write_text(json.dumps(ed,ensure_ascii=False,indent=1),encoding='utf8')
    subtitles=list(captions(ed))
    for ext,d in [('srt',','),('vtt','.')]:
        data='WEBVTT\n\n' if ext=='vtt' else ''
        for i,(a,b,s,role) in enumerate(subtitles):
            prefix={'saf':'弗格森　','guest':'王楚淇　','fan':'纯路人　','newsreel':'新闻片　','cantonese':'粤语解说　'}.get(role,'')
            data+=f'{i+1}\n{stamp(a,d)} --> {stamp(b,d)}\n{prefix}{s}\n\n'
        (path/('ManU5.'+ext)).write_text(data,encoding='utf-8')
    ends=[ed[k]['frame'] for k,title in CHAPTERS]+[sum(x['n'] for x in ed.values())]
    metadata=';FFMETADATA1\ntitle=曼联5 · 再赢一场\nartist=ManU5\ndate=2026-12-19\n'
    for i,(key,title) in enumerate(CHAPTERS):
        metadata+=f'[CHAPTER]\nTIMEBASE=1/{FPS}\nSTART={ends[i]}\nEND={ends[i+1]}\ntitle={title}\n'
    (path/'metadata.txt').write_text(metadata,encoding='utf8')
    print(cut, len(ed),len(subtitles),stamp(ends[-1]),'frames',ends[-1])
    print(' '.join(f'{k}={stamp(ed[k]["frame"])[3:8]}' for k,t in CHAPTERS))
    return ed

if __name__=='__main__':
    import sys
    write_edit(sys.argv[1] if len(sys.argv)>1 else 'open')
