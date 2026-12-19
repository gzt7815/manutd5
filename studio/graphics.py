"""Broadcast graphics. Tables, tactics and the timepieces are drawn from scratch."""
import cv2
import numpy as np
from lens import *

CREAM=(242,233,201)
WINE=(122,24,29)
CHAR=(32,33,34)
SMOKE=(161,162,154)
MOSS=(27,52,48)
FIELD=(123,145,124)
MUTERED=(202,57,46)

def dial(im,x,y,r,t,alpha=1.,needle=True,num=False):
    col=tuple(round(mix(27,x,alpha)) for x in PALE)
    for i in range(60):
        a=2*math.pi*i/60
        dx,dy=math.sin(a),-math.cos(a)
        ri=r-(27 if i%5==0 else 11)
        line(im,x+dx*ri,y+dy*ri,x+dx*r,y+dy*r,col,4 if i%5==0 else 2)
        if i%5==0 and num:txt(im,str(i or 60).zfill(2),x+dx*(ri-40),y+dy*(ri-40),23,'time',col,'c')
    if needle:
        a=math.tau*(math.floor(t)+smooth(t%1/.20))/60
        dx,dy=math.sin(a),-math.cos(a)
        line(im,x-dx*44,y-dy*44,x+dx*(r-3),y+dy*(r-3),RED,3)
        dot(im,x,y,10,RED);dot(im,x,y,4,BLACK)

def title(t,duration=5.16,poster=False):
    u=clamp(t/duration)
    im=shadow(still('mosaic',u,(.48,.52,1.18),(.5,.5,1.005)))
    im=dark(im,.59)
    tint=solid((42,7,10))
    cv2.addWeighted(im,.92,tint,.33,0,im)
    a=1 if poster else ease((t-.2)/.45)
    g=1 if poster else smooth((t-.64)/.58)
    layer=im.copy()
    dial(layer,1330,480,376,55+t,.62,False,False)
    # Five cut marks at the top of the second hand.
    for k in range(5):
        angle=(k-4)*math.tau/60
        xx,yy=math.sin(angle),-math.cos(angle)
        line(layer,1330+xx*342,480+yy*342,1330+xx*378,480+yy*378,RED if k==4 else PAPER,5)
    txt(layer,'5',1313,494,739,'poster',RED,'c',g)
    txt(layer,'曼联',663-37*(1-a),491,338,'headline',PAPER,'c',a,13)
    txt(layer,'M A N C H E S T E R   U N I T E D',663,268,31,'num',PAPER,'c',a,3)
    rect(layer,326,695,668*a,3,PAPER)
    txt(layer,'再 赢 一 场',663,777,57,'book',PAPER,'c',g,13)
    txt(layer,'O N E   M O R E   W I N',663,852,20,'en',PALE,'c',g,3)
    txt(layer,'独立球迷纪录短片     /     截至 2026 年 12 月 19 日',960,994,24,'cn',PALE,'c',g,2)
    if poster:return layer
    return fade(layer,min(1,t/.23,(duration-t)/.48))

def slate(im,tag,value,sub,t,x=116,y=506,width=1320,size=139):
    a=smooth(t/.34)
    kicker(im,tag,x,y-157)
    txt(im,value,x+21*(1-a),y,size,'headline',PAPER,'l',a,1,limit=width)
    txt(im,sub,x,y+145,42,'cn',PAPER,a=smooth((t-.22)/.4),limit=width)

def plate(bg,u,shadeamt=.50,side=None,p0=None,p1=None):
    im=shadow(still(bg,u,p0,p1))
    if side:shadow(im,side)
    darken(im,shadeamt)
    return im

def center_result(im,left,right,score,top,foot,t,tag='',emphasis=False):
    p=smooth(t/.25)
    txt(im,top,960,256,34,'semi',PAPER,'c',1.,4,1510)
    txt(im,left,625,503,71,'book',PAPER,'r',1.,3,524)
    txt(im,right,1295,503,71,'book',PAPER,'l',1.,3,524)
    txt(im,str(score[0]),810,505-10*(1-p),260,'num',PAPER,'c',p)
    dot(im,960,472,11,RED);dot(im,960,535,11,RED)
    txt(im,str(score[1]),1110,505-10*(1-p),260,'num',RED if emphasis else PAPER,'c',p)
    rect(im,877,689,166*p,5,RED)
    txt(im,foot,960,769,40,'cn',PAPER,'c',smooth((t-.18)/.34),2,1540)
    if tag:source(im,tag)

def score(im,x,y,score,teams,t=1,clock=''):
    w=156;h=66;w2=134;u=smooth(t/.15)
    rect(im,x,y,w*2+w2,h,BLACK,.93)
    rect(im,x+w,y,w2,h,RED)
    txt(im,teams[0],x+w/2,y+h/2,33,'semi',PAPER,'c',u,0,w-10)
    txt(im,teams[1],x+w+w2+w/2,y+h/2,33,'semi',PAPER,'c',u,0,w-10)
    txt(im,score,x+w+w2/2,y+h/2,38,'en',PAPER,'c',u)
    if clock:
        rect(im,x,y+h,156,45,PAPER)
        txt(im,clock,x+78,y+h+22,28,'time',INK,'c')

def tally(im,n=4,j=0,t=1,x=111,y=727,numerals=True,fail=False):
    for i in range(5):
        xx=x+i*115
        hi=i<n
        col=PAPER if hi else (110,110,105)
        if hi and i==n-1:col=RED
        if i==4 and fail:col=GOLD
        if numerals:txt(im,('W' if hi else 'D' if i==4 and fail else '·'),xx+46,y-58,63,'num',col,'c')
        rect(im,xx,y,92*(smooth(t/.35) if i==n-1 and j else 1),6,col)

def ranking(key,t,u,run):
    im=plate('bench',run,.49,'left',(.44,.52,1.09),(.54,.41,1.22))
    n=['stats2','stats3','stats4','stats5'].index(key)
    kicker(im,'PREMIER LEAGUE     /     1992 – 2013',118,136)
    txt(im,'第 90 分钟及以后的制胜球',117,245,67,'book')
    txt(im,'弗格森执教英超的 21 个赛季',119,335,32,'cn',PALE)
    teams=['利物浦','阿森纳','切尔西','埃弗顿','曼联']
    scores=[24,19,18,17,16]
    for j,(name,no,start) in enumerate(zip(teams,scores,[1,2,2,2,3])):
        local=t-([1.38,.11,.97,1.82,2.76][j] if n==start else 0)
        if n<start or local<0:continue
        f=smooth(local/.32) if start==n else 1
        yy=439+j*92
        txt(im,str(j+1).zfill(2),120,yy,33,'mono',PALE)
        txt(im,name,226,yy,42,'semi',PAPER)
        rect(im,431,yy-13,29*no*f,26,RED if j==4 else PAPER)
        txt(im,str(no),469+29*no,yy,54,'num',PAPER,a=f)
    if key=='stats2':
        txt(im,'曼联',115,585,78,'book')
        txt(im,'16',358,578,199,'num',PAPER,a=ease((t-3.72)/.52))
        txt(im,'球',578,625,43,'cn',PALE,a=ease((t-3.72)/.52))
    source(im,'数据   /   Premier League · Fergie Time')
    return im

def box(im,l=184,r=1740,y=162,b=855,flip=0,grid=True):
    """Top-down view of the final third. Attack runs to the right."""
    w=r-l; h=b-y;cy=(y+b)/2
    if grid:
        for i in range(10):
            if i%2==0:rect(im,l+i*w/10,y,w/10,h,(50,88,72),.22)
    def L(u,v,i,j,z=3):line(im,l+u*w,y+v*h,l+i*w,y+j*h,FIELD,z)
    L(0,0,1,0);L(1,0,1,1);L(1,1,0,1);L(0,1,0,0)
    for u,v in [(.73,.19),(.905,.36)]:
        L(u,v,1,v);L(u,v,u,1-v);L(u,1-v,1,1-v)
    L(1,.445,1.045,.445);L(1,.555,1.045,.555);L(1.045,.445,1.045,.555)
    dot(im,l+.821*w,cy,5,FIELD)
    cv2.ellipse(im,(round(l+.821*w),round(cy)),(round(.14*w),round(.14*h)),0,130,230,FIELD,3,cv2.LINE_AA)
    cv2.ellipse(im,(l,round(cy)),(round(.13*w),round(.155*h)),0,-90,90,FIELD,3,cv2.LINE_AA)
    return lambda x,y0: (l+w*x,y+h*y0)

def player(im,p,col=RED,name='',side='bottom',ring=False):
    x,y=p
    if ring:dot(im,x,y,37,GOLD,3)
    dot(im,x,y+4,22,(8,19,18))
    dot(im,x,y,20,col)
    dot(im,x,y,21,PAPER,2)
    if name:
        xx=x+{'left':-42,'right':42}.get(side,0)
        yy=y+{'bottom':61,'top':-61}.get(side,0)
        txt(im,name,xx,yy,30,'semi',PAPER,{'left':'r','right':'l'}.get(side,'c'),stroke=1)
def path(im,p,q,t=1,col=GOLD,arch=-105,w=4):
    x0,y0=p;x1,y1=q
    def point(u):
        return (mix(x0,x1,u),mix(y0,y1,u)+4*arch*u*(1-u))
    v=clamp(t)
    xy=np.float64([point(u) for u in np.linspace(0,v,50)])
    cv2.polylines(im,[np.rint(xy).astype('int32')],False,col,w,cv2.LINE_AA)
    return point(v)
def ball(im,p):
    x,y=p
    dot(im,x,y,16,BLACK);dot(im,x,y,13,PAPER);dot(im,x,y,5,BLACK)
def pitch_base(archive='end',brightness=.33):
    im=dark(flat(still(archive,0),.78),brightness)
    im=cv2.addWeighted(im,.45,solid((18,47,39)),.65,0)
    return shadow(im)

def fan_tag(im,t,k=0,right=False):
    x=116 if not right else 1410;y=727
    a=smooth(t/.24)
    rect(im,x-18,y-54,396,164,BLACK,.68*a)
    txt(im,'纯路人',x+13,y,54,'book',PAPER,a=a)
    for j in range(15):
        length=6+abs(math.sin(j*.6+2.1*t)*math.cos(13*t-j*.21))**.72*43
        rect(im,x+218+8*j,y-length/2,4,length,RED,a)
    txt(im,'球迷来电    /    原创反串',x+14,y+72,24,'cn',PALE,a=a)

def marks(im,x,y,total,won,t,show=1,cols=15,step=76,size=53,co=RED):
    for j in range(total):
        a=smooth((t-j*.037)/.22)
        rect(im,x+(j%cols)*step,y+(j//cols)*step,size,size,co if j<won else (103,106,105),a*show)

def comparison(key,t,u,run):
    idx=['then','now','twelve','two','points13','points26','diff'].index(key)
    im=plate('stadium',run,.26,None,(.46,.53,1.21),(.5,.5,1.0))
    tag=0 if idx<2 else 1 if idx<4 else 2
    kicker(im,'PREMIER LEAGUE     /     MATCHWEEK 15',130,139)
    txt(im,['先丢球的场次','赢球的场次','积分'][tag],127,252,73,'book')
    txt(im,'英超前 15 场',130,334,35,'cn',PALE)
    for j in range(2):
        v=t if idx%2==j and idx!=6 else 8
        if idx in [0,2,4] and j==1:continue
        if idx==3 and j==1:v=t-2.77
        y=489+j*193
        txt(im,['2012/13','2026/27'][j],132,y,54,'time',PAPER)
        data=[[10,11],[12,2],[36,11]][tag][j]
        if tag!=2:
            marks(im,470,y-26,15,data,v,step=72,co=CREAM if not j else RED)
        else:
            rect(im,470,y-28,1060,56,(65,68,67))
            rect(im,470,y-28,1060*(data/45)*smooth((v-.44)/.97),56,CREAM if not j else RED)
        txt(im,str(data),1760,y,107,'num',PAPER,'r',smooth((v-.44)/.35))
    if idx==6:
        txt(im,'先丢球  +1 场',469,847,42,'semi',PALE,a=ease((t-.15)/.35))
        txt(im,'积分  −25',1040,841,61,'bold',GOLD,a=ease((t-3.35)/.35))
    elif idx==2:
        txt(im,'12 胜  −  5 场未先丢球  =  至少 7 场逆转',469,847,37,'cn',GOLD,a=smooth((t-3.15)/.35))
    source(im,'Opta Analyst   /   Premier League')
    return im
