"""Archive inserts and the two treatments of the football critic's work."""
from graphics import *

# Offsets for the two parallel edits. None of the external review files is in Git.
EXPERT={
    'jan':     ('2026.01.26','赛后情书','阿森纳  2 : 3  曼联','阿森纳之战','ars21'),
    'dec':     ('2026.12.14','赛后情书','水晶宫  2 : 1  曼联','水晶宫之战','palace2'),
    'meme':    ('2024.08.14','足球梗指南','二次剪辑发布日','帕尔默的边路能力','chelsea'),
    'twoPens': ('2024.04.04','赛后回放','切尔西  4 : 3  曼联','帕尔默的三个进球','bridge'),
    'carrick': ('2026.01.26','赛后情书','阿森纳  2 : 3  曼联','边路防守','ars21'),
    'west':    ('2026.02.11','赛后情书','西汉姆联  1 : 1  曼联','当时的西汉姆联','west'),
    'analysis':('2026.12.14','赛后情书','水晶宫  2 : 1  曼联','海文的回追','palace2'),
    'live':    ('2026.12.13','解说回放','水晶宫  2 : 1  曼联','姆伯莫破门','palace2'),
    'letter':  ('2026.12.14','赛后情书','水晶宫  2 : 1  曼联','积分相同','palace')
}
def identify(im,key,t,private=True):
    date,program,teams,topic,photoid=EXPERT[key]
    x=99;f=smooth((t+.16)/.32)
    txt(im,date,x,199,39,'mono',PALE)
    rect(im,x,303,74*f,6,RED)
    txt(im,'王楚淇',x,399,76,'headline',PAPER,a=f)
    txt(im,program,x,508,41,'cn',PAPER)
    txt(im,teams,x,595,29,'cn',PALE,limit=361)
    txt(im,topic,x,783,35,'semi',CREAM,limit=356)
    note='视频节选' if private else '观点转述'
    if key=='analysis':note='身位为解说估计' if private else '观点转述 · 示意'
    if key=='meme':note='来源  /  足球梗指南bot' if private else '二剪内容转述'
    if key=='live':note='比赛日 · 解说节选' if private else '比赛日 · 解说转述'
    if key=='twoPens':note='比赛日 · 原声节选' if private else '比赛日 · 观点转述'
    txt(im,note,x,850,26,'cn',PALE,limit=360)

def studio_guest(r,e,t):
    key=e['id']
    date,program,teams,topic,name=EXPERT[key]
    s=min(t,max(0,(e['body']-1)/FPS))
    clip=Path(e['file']).stem
    im=plate(name,s/14,.24,'left')
    w,h=1344,756;x=487;y=143
    if key=='twoPens':raise ValueError('Audio-only insert')
    v=r.get(clip,e['offset']+s,True)
    # Preserve the original image, creator's lower thirds, corner bug and aspect.
    vh,vw=v.shape[:2];f=min(w/vw,h/vh)
    p=cv2.resize(v,(round(vw*f),round(vh*f)),interpolation=cv2.INTER_CUBIC)
    rect(im,x,y,w,h,BLACK)
    paste(im,p,x+(w-p.shape[1])/2,y+(h-p.shape[0])/2)
    identify(im,key,t,True)
    return im

def counter(im,t,key,ref):
    identify(im,key,t,ref)
    names=['点球','点球','折射']; times=['19′','90+10′','90+11′']
    for j in range(3):
        x=743+355*j
        a=smooth((t-[.12,.54,1.71][j])/.29)
        txt(im,times[j],x,343,51,'num',PALE,'c',a)
        txt(im,names[j],x,540,104,'book',GOLD if j==2 else PAPER,'c',a)
        rect(im,x-122,664,244*a,5,RED)
    return im

def tactics(key,t,u):
    im=pitch_base(EXPERT[key][4],.26)
    rect(im,0,0,455,1080,BLACK,.57)
    identify(im,key,t,False)
    b=box(im,526,1766,146,843)
    if key=='carrick':
        f=ease((t-4.28)/2.74)
        rect(im,*b(.46,.14),.45*1240,.167*697,CREAM,.115)
        rect(im,*b(.46,.694),.45*1240,.167*697,CREAM,.115)
        for i in range(4):
            player(im,b(.80,mix(.18+.213*i,.305+.167*i,f)))
            player(im,b(.57,mix(.305+.167*i,.185+.21*i,f)))
        player(im,b(.26,.50))
        if f<1:path(im,b(.57,.138),b(.8,.138),f,GOLD,-15)
        player(im,b(mix(.57,.80,f),.138),RED,'迪亚洛','left',True)
        txt(im,'4 – 5 – 1' if f<.82 else '5 – 4 – 1',1150,901,45,'en',PAPER,'c')
    else:
        v=ease((t-4.88)/3.88)
        x=mix(.45,.79,v);y=mix(.51,.44,v)
        cv2.ellipse(im,tuple(map(round,b(x,y))),(142,142),0,228,285,(60,90,81),-1,cv2.LINE_AA)
        path(im,b(.215,.673),b(.901,.535),v,CREAM,55,3)
        player(im,b(x,y),RED,'海文','top')
        player(im,b(.215+v*.686,.673-.138*v), (54,124,212),'马特塔','bottom',True)
        ball(im,path(im,b(.07,.25),b(.922,.50),ease((t-.56)/7.69),GOLD,-106))
        txt(im,'回追线路示意    /    非追踪数据',1150,901,30,'cn',PALE,'c')
    return im

def open_guest(key,t,u):
    date,program,teams,topic,name=EXPERT[key]
    if key in ['analysis','carrick']:return tactics(key,t,u)
    if key=='twoPens':return counter(plate(name,u,.28,'left'),t,key,False)
    if key in ['jan','dec']:
        im=plate(name,u,.53,'left',(.45,.5,1.0),(.52,.46,1.12))
        rect(im,0,0,W,H,BLACK,.27)
        rect(im,0,0,446,H,BLACK,.37)
        identify(im,key,t,False)
        if key=='jan':
            txt(im,'王者归来',1146,478,162,'headline',PAPER,'c',smooth((t-.66)/.45),8)
            txt(im,'L O N D O N    /    J A N U A R Y',1146,686,25,'en',PALE,'c',1,3)
        else:
            for j in range(3):
                x=752+j*390
                txt(im,'保级',x,477,134,'headline',PAPER if j<2 else RED,'c',smooth((t-2.51-.73*j)/.18))
            txt(im,'L O N D O N    /    D E C E M B E R',1146,686,25,'en',PALE,'c',1,3)
        return im
    if key=='live':
        im=shadow(still('bryan',u,(.49,.40,1.04),(.55,.35,1.14)))
        shadow(im,'left')
        identify(im,key,t,False)
        txt(im,'81′',1776,715,179,'num',PAPER,'r')
        txt(im,'姆伯莫',1776,855,48,'book',PAPER,'r')
        return im
    im=plate(name,u,.49,'left')
    identify(im,key,t,False)
    if key=='letter':
        for j,(s,n) in enumerate([('曼联','−13'),('水晶宫','−16')]):
            x=888+535*j
            txt(im,s,x,327,60,'book',PAPER,'c')
            txt(im,n,x,534,196,'num',PAPER,'c',smooth((t-.49-j*1.49)/.25))
        txt(im,'净胜球',1154,755,43,'cn',PALE,'c',1,5)
    elif key=='west':
        txt(im,'保级队',1153,495,187,'headline',PAPER,'c',smooth((t-1.53)/.25))
        txt(im,'WEST HAM UNITED',1153,673,35,'en',CREAM,'c',1,7)
    elif key=='meme':
        for j,s in enumerate(['突破','传球','组织']):
            x=728+j*413
            txt(im,s,x,515,111,'book',PAPER,'c')
            rect(im,x-137,505,274*smooth((t-2.74-.68*j)/.17),10,RED)
    return im

def guest(r,e,t,u,ref):
    k=e['id']
    if k=='twoPens':return counter(plate('bridge',u,.31,'left'),t,k,ref)
    return studio_guest(r,e,t) if ref else open_guest(k,t,u)

def two_dates(r,key,t,u,ref):
    im=plate('dugout',u,.22)
    if key=='desk':
        for i,(name,start,sub) in enumerate([('arsenal',11,'01.26'),('letter',476.5,'12.14')]):
            x=95+888*i
            if ref:
                pic=r.get(name,start,True)
                paste(im,crop(pic,844,475),x,238)
            else:
                mounted(im,['ars21','palace2'][i],u,x,238,844,475,rim=0)
            rect(im,x,773,56,5,RED)
            txt(im,'2026.'+sub,x+76,773,30,'mono')
        txt(im,'王楚淇      /      赛后情书',960,128,39,'book',PAPER,'c')
    else:
        txt(im,'2026.01.26',505,490,38,'mono',PALE,'r')
        txt(im,'2026.12.14',1415,490,38,'mono',PALE,'l')
        rect(im,324,581,1272*smooth(t/.98),3,RED)
        txt(im,str(round(322*smooth(t/1.24))),917,446,214,'num',PAPER,'c')
        txt(im,'天',1158,493,62,'book')
    return im

def match(r,clip,at,by='',year='',cap=1600):
    v=r.get(clip,at,True)
    h,w=v.shape[:2]
    f=min(cap/w,870/h)
    q=cv2.resize(v,(round(w*f),round(h*f)),interpolation=cv2.INTER_CUBIC)
    im=solid((10,11,12))
    paste(im,q,(W-q.shape[1])/2,(1010-q.shape[0])/2)
    if by:
        if w<=h:
            txt(im,by.split(' / ')[-1].strip(),266,491,43,'book',PAPER,'c',limit=365)
            rect(im,214,568,104,5,RED)
        txt(im,by,154,42,24,'cn',PALE)
    if year:txt(im,year,1766,42,24,'mono',PALE,'r')
    return im

def movie(r,key,at,cam=(.50,.50,1.0)):
    return shadow(grade(crop(r.get(key,at),W,H,cam)))

def universal(r,key,t):
    offset=36.59 if key=='news' else 40.78
    im=solid(BLACK)
    pic=r.get('news',offset+t)
    paste(im,crop(pic,1440,1080),240,0)
    shadow(im)
    rect(im,90,125,5,120,RED)
    for j,tit in enumerate(['UNIVERSAL','NEWSREEL','10.02.58']):
        txt(im,tit,109,140+j*43,21,'num',PAPER,space=1)
    return im

def shaving(r,t,n=0):
    im=movie(r,'shave',[.07,6.46,78.2,95.55,112.05,40.35,66.1][n]+t,(.5,.402,1.315))
    source(im,'理发店空镜    /    Oxlaey · Penang')
    return im

def villa(r,key,t,u):
    # This phone video was uploaded on a 16:9 canvas. Preserve the full central view.
    if key=='villa':
        im=plate('end',u,.47,'left')
        slate(im,'OLD TRAFFORD     /     BOXING DAY','听。','2023.12.26',t)
        return im
    if key=='villa3':a=7.61+t if t<2 else 62.28+t-2
    elif key=='villa2':a=1.91+t
    elif key=='villa4':a=140.8+t
    elif key=='villa5':a=149.60+t
    else:a=143.03+min(1.19,t*.56)
    raw=r.get('villa',a)
    im=dark(cv2.GaussianBlur(cv2.resize(raw,(240,135)),(31,31),13),.36)
    im=cv2.resize(im,(W,H))
    v=raw[:,438:842,:]
    if key=='villa6':
        scale=smooth((t-1.45)/1.4)
        # Detail from the obscured corner, without compositing a replacement ball.
        p=crop(v,608,1080,(.50+.226*scale,.49+.243*scale,1+.84*scale))
    else:p=crop(v,608,1080)
    paste(im,p,656,0)
    shadow(im)
    label(im,'老特拉福德','2023.12.26',1,106,394)
    code={'villa2':'0 : 2','villa3':'1 : 2' if t<2 else '2 : 2','villa4':'2 : 2' if t<3.52 else '3 : 2','villa5':'3 : 2','villa6':'3 : 2'}[key]
    txt(im,'曼联    /    阿斯顿维拉',1578,362,36,'cn',PAPER,'c')
    txt(im,code,1578,510,133,'num',PAPER,'c')
    txt(im,{'villa2':'下半场','villa3':'加纳乔','villa4':'82′','villa5':'霍伊伦','villa6':'慢动作回放'}[key],1578,660,42,'book',CREAM,'c')
    txt(im,'看台实录',106,763,31,'semi')
    txt(im,'Locked Down Spectator',106,819,27,'reg',PALE)
    return im
