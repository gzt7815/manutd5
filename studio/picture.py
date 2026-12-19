"""Picture edit, evaluated at 25 fps. All text is timed to the dialogue, not a slideshow."""
from footage import *
from edit import make_edit, seconds, frames

SEPARATE={'jan','dec','desk','five','keeper','keeper2','teddy','equal','corner','ole',
          'promise','backpost','moscow','post','sar','cross','cross2','cross3','meme','twoPens','season25',
          'ars','carrick','six','sesko','west','analysis','letter','live','end','credits'}
VICTORIES=[
 ('01.17','曼城','2 : 0','OLD TRAFFORD','end'),
 ('01.25','阿森纳','3 : 2','EMIRATES STADIUM','emirates'),
 ('02.01','富勒姆','3 : 2','OLD TRAFFORD','ars21'),
 ('02.07','热刺','2 : 0','OLD TRAFFORD','home26')]
def endcard(bg,u,text,caption,eng,t=1,p0=None,p1=None):
    im=plate(bg,u,.69,'left',p0,p1)
    slate(im,eng,text,caption,t)
    return im

def stillshot(name,u,a=None,b=None,tag=None,desc=None,t=1):
    im=shadow(still(name,u,a,b))
    if tag:marker(im,*tag,t)
    if desc:
        shadow(im,'floor')
        label(im,*desc,t)
    return im

def camera(r,key,t,u):
    if key=='visit':
        if t<2.75:
            im=movie(r,'tram',49.0+t,(.51,.45,1.13))
            marker(im,'曼彻斯特','MANCHESTER    /    METROLINK',t)
        else:im=shaving(r,(t-2.75)*.63,1)
    elif key=='vow':
        if t<2.45:
            im=shaving(r,t*.495,0)
        else:
            im=plate('scissors',u,.73,'left',(.52,.5,1.05),(.63,.53,1.26))
            label(im,'弗兰克·艾利特','Frank Ilett    /    The United Strand',t-2.45,115,681)
            marker(im,'挑战开始','05 OCT 2024',t-2.45)
    elif key=='firstfour':
        im=plate('ars21',u,.33,'left',(.5,.5,1.1),(.55,.47,1.0))
        kicker(im,'PREMIER LEAGUE     /     2026',140,185)
        txt(im,'前四部',134,336,114,'headline',PAPER)
        for j,(date,op,result,stadium,bg) in enumerate(VICTORIES):
            x=143+417*j
            a=smooth((t-2.80-.46*j)/.24)
            rect(im,x,478,333*a,4,RED)
            txt(im,date,x,549,32,'mono',PALE,a=a)
            txt(im,op,x,655,62,'book',PAPER,a=a)
            txt(im,result,x,784,76,'num',CREAM,a=a)
    elif key=='fifth':
        im=plate('west',u,.42)
        txt(im,'05',960,429,326,'num',PAPER,'c')
        rect(im,847,625,226,7,RED)
        txt(im,'伦敦    /    2026.02.10',960,739,43,'cn',PAPER,'c',smooth(t/.45))
        im=fade(im,min(1,(1-u)*9))
    else:raise KeyError(key)
    return im

def frank(key,u,t):
    p=WORK/'review'/('frank7.jpg' if key=='five' else 'frank8.jpg')
    with Image.open(p) as f:raw=np.array(f.convert('RGB'))
    im=plate('scissors',u,.42,'left',(.53,.53,1.05),(.62,.58,1.16))
    if key=='five':
        w,h=970,660
        paste(im,crop(raw,w,h,(.5,.48,1.0+.066*u)),835,178)
        kicker(im,'THE UNITED STRAND',110,217)
        txt(im,'连赢五场',103,390,123,'headline',PAPER)
        txt(im,'再剪头发',103,550,101,'book',CREAM)
        tally(im,0,x=112,y=782)
    else:
        w,h=497,840
        paste(im,cv2.resize(raw,(w,h),interpolation=cv2.INTER_CUBIC),1190,72)
        kicker(im,'THE UNITED STRAND',148,272)
        txt(im,'第四个自然年',138,460,106,'headline',PAPER)
        txt(im,'2024     2025     2026',148,638,47,'time',PALE)
        txt(im,'2027',875,638,47,'time',RED,a=smooth((t-.72)/.31))
    source(im,'弗兰克·艾利特    /    图据《体坛周报》2026.12.09')
    return im

def history(r,k,t,u):
    if k=='clock':
        im=stillshot('clock2',u,(.5,.44,1.001),(.54,.42,1.095))
        marker(im,'慕尼黑纪念钟','OLD TRAFFORD    /    MANCHESTER',t)
        im=fade(im,t/.38)
    elif k=='date':
        im=stillshot('clock2',u,(.77,.342,1.76),(.75,.282,2.20))
    elif k in ['news','munich']:im=universal(r,k,t)
    elif k=='names':
        im=plate('memorial',u,.55,'left',(.5,.46,1.54),(.52,.49,1.26))
        txt(im,'1958.02.06',113,353,53,'mono',PAPER,a=ease(t/.55))
        txt(im,'慕尼黑',110,516,99,'book',PAPER,a=ease(t/.65))
        rect(im,113,624,69,4,PAPER)
        txt(im,'23 人遇难',112,711,47,'cn',PAPER,a=ease((t-.72)/.75))
    elif k=='busby':
        im=stillshot('busby',u,(.53,.218,1.03),(.5,.204,1.14),desc=('马特·巴斯比','Sir Matt Busby'),t=t)
    elif k=='wembley':
        im=stillshot('team60',u,(.4,.29,1.19),(.51,.408,1.014))
        marker(im,'重建中的曼联','MANCHESTER UNITED    /    1960',t)
    elif k=='bobby':
        im=plate('mosaic',u,.21,'left')
        mounted(im,'bobby',u,775,86,959,767,(.47,.29,1.09),(.285,.275,1.41))
        label(im,'博比·查尔顿','Sir Bobby Charlton   /   摄于 1966 年',t,104,574)
    elif k=='europe68':
        im=plate('trinity',u,.48,None,(.53,.38,1.19),(.5,.49,1.01))
        center_result(im,'曼联','本菲卡','41','温布利    /    1968.05.29','欧洲冠军杯决赛    ·    加时赛后',t)
    elif k=='wait':
        im=plate('door',u,.56,'left')
        slate(im,'FIRST DIVISION  /  PREMIER LEAGUE','1967  –  1993','两次英格兰顶级联赛冠军之间',t,size=129)
    elif k=='bruce':
        if t<3.77:
            im=plate('door',u,.40,'left')
            mounted(im,'young',u,1126,118,546,748,(.51,.44,1.04),(.5,.41,1.12))
            slate(im,'OLD TRAFFORD     /     10 APR 1993','主场，落后','曼联    0 : 1    谢菲尔德星期三',t,size=104,width=905)
            source(im,'弗格森    /    1992 年资料照')
        else:
            im=plate('stand',u,.49)
            center_result(im,'曼联','谢周三','11','1993.04.10     /     OLD TRAFFORD','史蒂夫·布鲁斯    ·    头球',t-3.77)
    elif k=='header':
        im=plate('stand',1-u,.41)
        center_result(im,'曼联','谢周三','21','1993.04.10     /     OLD TRAFFORD','史蒂夫·布鲁斯    ·    96′ 02″',t)
    elif k=='prem':
        im=plate('crowd14',u,.78,'left',(.43,.51,1.33),(.48,.52,1.05))
        slate(im,'PREMIER LEAGUE     /     CHAMPIONS','1992 / 93','英超元年    ·    曼联',t)
    else:raise KeyError(k)
    return im

def corner_board(k,t,u,ts):
    im=pitch_base('fa99',.26)
    second=k in ['corner','ole']
    label1='第二个角球' if second else '第一个角球'
    kicker(im,'CAMP NOU     /     26 MAY 1999',107,98)
    txt(im,label1,106,249,66,'book')
    txt(im,'进球线路示意',108,337,26,'cn',PALE)
    b=box(im,595,1750,141,853)
    # Path through the six-yard box. Points show a reconstruction, not tracking data.
    beck=b(.987,.974);goal=b(.998,.51)
    player(im,beck,RED,'贝克汉姆','left')
    if not second:
        dy=.77-.21*ease((ts-.35)/4.3)
        p=b(.13+.68*ease((ts-.35)/4.3),dy)
        player(im,p,GOLD,'舒梅切尔','bottom',ts>3.7)
        if ts>4:
            txt(im,'门将',109,570,88,'headline',GOLD,a=smooth((ts-4)/.37))
            txt(im,'Peter Schmeichel',110,675,33,'reg',PALE,a=smooth((ts-4.2)/.37))
        x0=b(.867,.402);x1=b(.659,.316);x2=b(.831,.47)
        player(im,x1,RED,'吉格斯','left')
        player(im,x2,RED,'谢林汉姆','left')
        starts=[7.35,9.28,10.48,12.53];dur=[1.91,1.14,1.67,1.11]
        points=[beck,x0,x1,x2,goal]
    else:
        ted=b(.864,.63);ole=b(.932,.417)
        player(im,ted,RED,'谢林汉姆','left')
        player(im,ole,RED,'索尔斯克亚','top',ts>7)
        starts=[3.7,5.91,8.07];dur=[2.14,2.14,.84];points=[beck,ted,ole,goal]
    p=beck
    for j,st in enumerate(starts):
        if ts>=st:p=path(im,points[j],points[j+1],(ts-st)/dur[j],GOLD,-57 if j!=len(starts)-1 else 0)
    ball(im,p)
    return im

def barcelona(r,k,t,u,ts,ref):
    if k=='barca':
        if t<2.58:
            im=stillshot('pl99',u,(.58,.64,1.25),(.60,.63,1.59))
            marker(im,'英超冠军','OLD TRAFFORD    /    16 MAY 1999',t)
        else:
            im=stillshot('fa99',u,(.47,.62,1.32),(.45,.62,1.70))
            marker(im,'足总杯冠军','WEMBLEY    /    22 MAY 1999',t-2.58)
    elif k=='nine':
        im=plate('cl99',u,.26,None,(.56,.29,1.94),(.56,.31,1.77))
        center_result(im,'曼联','拜仁','01','诺坎普    /    1999.05.26','欧洲冠军联赛决赛    ·    90′',t)
    elif k=='bus' or (k=='ole' and not ref and t>5.39):
        if k=='bus':
            im=stillshot('treble',u,(.43,.465,1.49),(.45,.44,1.005),tag=('三冠王游行','MANCHESTER     /     MAY 1999'),t=t)
        else:
            im=stillshot('cl99',(t-5.39)/4.7,(.54,.63,1.74),(.60,.63,1.28))
            score(im,112,96,'2 : 1',['曼联','拜仁'],t-5.39,'FT')
    elif ref:
        if k=='keeper':
            im=match(r,'corners',48.02+t,'欧冠决赛     /     粤语转播资料','26 MAY 1999')
        elif k=='keeper2':
            im=match(r,'corners',53.70,'舒梅切尔进入禁区    /    定格','26 MAY 1999')
            dot(im,1132,494,58,GOLD,4)
            line(im,1074,508,922,650,GOLD,3)
            line(im,922,650,538,650,GOLD,3)
            txt(im,'舒梅切尔',540,587,56,'book',PAPER,stroke=1)
            txt(im,'01    /    PETER SCHMEICHEL',538,687,23,'en',CREAM,space=2)
        elif k in ['teddy','equal']:
            im=match(r,'corners',53.7+ts-9.32,'曼联   /   拜仁','26 MAY 1999')
        else:
            at=ts-16.52
            im=match(r,'corners',150.72+at,'欧冠决赛    /    粤语转播资料','26 MAY 1999')
    elif k=='equal':
        im=plate('cl99',u,.29)
        center_result(im,'曼联','拜仁','11','诺坎普    /    1999.05.26','谢林汉姆',t)
    else:
        im=corner_board(k,t,u,ts if ts<16.52 else ts-16.52)
    return im


def penalties(r,k,t,u,ref):
    if k=='moscow':
        if t<2.47:
            im=stillshot('night08',u,(.55,.56,1.11),(.49,.55,1.32))
            marker(im,'莫斯科    /    卢日尼基','CHAMPIONS LEAGUE FINAL   /   21 MAY 2008',t)
        else:
            im=stillshot('pens08',u,(.51,.36,1.02),(.50,.34,1.22))
            label(im,'第五轮','切尔西    /    约翰·特里主罚',t-2.47)
            if ref and t>5.41:im=match(r,'moscow',55.6+t-5.41,'欧冠决赛    /    约翰·特里','21 MAY 2008')
    elif k=='post' and ref:
        im=match(r,'moscow',57.59+t,'欧冠决赛    /    约翰·特里','21 MAY 2008')
    elif k=='sar' and ref and t<5.96:
        im=match(r,'moscow',80.56+t,'欧冠决赛    /    尼古拉·阿内尔卡','21 MAY 2008')
    elif k=='post' or (k=='sar' and t<3.39):
        hit=k=='post'
        im=plate('night08',u,.28)
        x=423;y=262;w=1074;h=330
        for i in range(26):
            xx=x+i*w/25;line(im,xx,y,xx,y+h,(80,85,75),1)
        for i in range(9):line(im,x,y+i*h/8,x+w,y+i*h/8,(80,85,75),1)
        for xx in (x,x+w):line(im,xx,y,xx,y+h,PAPER,12)
        line(im,x,y,x+w,y,PAPER,12)
        line(im,x-154,y+h,x+w+154,y+h,PALE,3)
        tx=x+w-10 if hit else x+244
        endy=y+h-95
        v=ease((t-.76)/1.13)
        p=path(im,(960,836),(tx,endy),v,CREAM,-64)
        if v>=.999:
            dot(im,tx,endy,42,RED,4)
            p=path(im,(tx,endy),(tx+97,endy+95),smooth((t-1.89)/.49),RED,13)
        ball(im,p)
        marker(im,'特里   /   中柱' if hit else '范德萨   /   扑救','PENALTY SHOOT-OUT    /    2008',t)
        source(im,'示意图')
    elif k=='sar':
        im=plate('match08',u,.45)
        center_result(im,'曼联','切尔西','65','欧冠决赛   /   莫斯科','点球大战    ·    加时赛后 1 : 1',t)
    elif k=='watch':
        im=stillshot('alex',u,(.47,.37,1.15),(.50,.35,1.37))
    else:raise KeyError(k)
    return im

def farewell(r,k,t,u):
    if k=='last':
        im=plate('street11',u,.53,'left')
        mounted(im,'fergie',u,1090,100,630,766,(.51,.48,1.02),(.46,.39,1.18))
        kicker(im,'SIR ALEX FERGUSON',119,239)
        txt(im,'13',119,491,271,'num')
        txt(im,'座英超冠军',419,537,75,'book')
        txt(im,'1992/93    —    2012/13',119,706,38,'mono',CREAM)
        source(im,'背景    /    2011 年冠军游行')
    elif k=='last2':
        im=plate('assistant',u,.82,'left',(.53,.198,1.04),(.53,.157,1.15))
        kicker(im,'THE HAWTHORNS     /     19 MAY 2013',125,236)
        txt(im,'1,500',117,477,247,'num')
        txt(im,'弗格森执教曼联的最后一场',124,704,52,'book',a=smooth((t-3.51)/.32))
    elif k in ['brom','result']:
        im=plate('bench',.4,.33)
        center_result(im,'曼联','西布朗','52' if k=='brom' else '55','2013.05.19     /     THE HAWTHORNS',
                      '下半场' if k=='brom' else '全场结束',t,emphasis=k=='result')
    elif k=='out':
        im=stillshot('dugout',u,(.49,.57,1.51),(.53,.55,1.02))
        if t>2.1:
            darken(im,1-.53*ease((t-2.1)/1.76))
            txt(im,'往后，哪边怕补时？',960,540,85,'book',PAPER,'c',smooth((t-3.28)/.38),4)
    else:raise KeyError(k)
    return im

def crosses(k,t,u,ts):
    im=pitch_base('end',.29)
    b=box(im,586,1742,158,846)
    kicker(im,'OLD TRAFFORD   /   2014',102,126)
    txt(im,'传中',105,292,91,'book')
    txt(im,'次数示意',105,413,34,'cn',PALE)
    rng=np.random.default_rng(814)
    if k=='count':n=round(3+78*ease(t/3.72))
    else:n=1+(k=='cross2')+2*(k=='cross3')
    for i in range(n):
        sy=.08 if i%2==0 else .92
        p=b(rng.uniform(.31,.87),sy);dest=b(rng.uniform(.68,.99),rng.uniform(.26,.73))
        f=smooth((t-.33)/.91) if i==n-1 and n<4 else 1.
        q=path(im,p,dest,f,CREAM if i==n-1 else (122,141,115),rng.uniform(-122,118),4 if i==n-1 else 2)
        if i==n-1:ball(im,q)
    txt(im,f'{n:02}',105,639,209,'num',RED if n==81 else PAPER)
    source(im,'Opta   /   Sky Sports      线路为示意，非实测')
    return im

def moyes(r,k,t,u,ts,ref):
    if k=='moyes':
        im=plate('end',u,.38,'left')
        mounted(im,'moyes',u,1032,74,617,801,(.51,.36,1.05),(.47,.26,1.37))
        label(im,'大卫·莫耶斯','David Moyes    /    曼联主教练',t,130,521)
        marker(im,'英超    /    曼联对富勒姆','OLD TRAFFORD   /   09 FEB 2014',t)
    elif k in ['cross','cross2','cross3','count']:
        if ref and k!='count':
            x={'cross':9.17,'cross2':12.77,'cross3':37.51}[k]
            im=match(r,'crosses',x+t,'资料    /    英超联赛 · 传中选段','09 FEB 2014')
        else:im=crosses(k,t,u,ts)
    elif k=='bent':
        im=plate('end',u,.49)
        center_result(im,'曼联','富勒姆','21','2014.02.09    /    OLD TRAFFORD','90 + 4′' if t>2.1 else '补时',t)
    elif k=='bent2':
        im=plate('end',1-u,.38)
        center_result(im,'曼联','富勒姆','22','2014.02.09    /    OLD TRAFFORD','达伦·本特    ·    90 + 4′',t,emphasis=True)
    elif k=='seventh':
        im=endcard('dugout',u,'第七名','英超    /    卫冕冠军曼联','PREMIER LEAGUE     /     2013–14',t)
    else:raise KeyError(k)
    return im

def callers(r,k,t,u,s):
    if k=='fan1':
        im=movie(r,'training',5.51+t)
        source(im,'2011 年曼联训练    /    RED BULL ARENA')
    elif k in ['fan2','fan22','fan23']:
        if s<6.12:
            im=movie(r,'training',31.42+s,(.55,.5,1.06))
            source(im,'2011 年曼联训练    /    RED BULL ARENA')
        else:
            im=stillshot('moyes',u,(.57,.135,1.06),(.58,.122,1.15))
            if k=='fan23':
                shadow(im,'right')
                txt(im,'81',1762,678,224,'num',PAPER,'r')
    elif k=='fanPalmer':
        im=plate('bridge',u,.68,'left')
        mounted(im,'palmer2',u,1043,69,600,807,(.53,.36,1.04),(.48,.316,1.13),rim=0)
        txt(im,'突破    /    传球    /    组织',104,315,53,'book',PAPER,a=smooth((t-1.4)/.2))
        txt(im,'点球    /    点球    /    折射',104,465,53,'book',CREAM,a=smooth((t-3.68)/.2))
        source(im,'帕尔默   /   2025 年资料照')
    elif k=='fan3':
        im=plate('scissors',u,.55,'left',(.47,.54,1.19),(.57,.52,1.37))
        for i,(word,at) in enumerate([('五场',.94),('连着',1.82),('还得赢',2.91)]):
            x=216+i*535;a=smooth((t-at)/.22)
            txt(im,f'0{i+1}',x,282,39,'mono',CREAM,a=a)
            rect(im,x,352,83*a,5,RED)
            txt(im,word,x,484,99,'headline',PAPER,a=a)
    elif k in ['fan4','fan42','our']:
        im=plate('home26',min(s/11,1),.59,'left',(.5,.757,1.02),(.45,.759,1.16))
        if k!='fan4':
            f=smooth((s-4.35)/.33)
            txt(im,'我们',1155,485,167,'headline',PAPER,'c',f)
            rect(im,972,617,360*f,7,RED)
            if k=='our':txt(im,'？',1356,488,142,'book',RED,a=smooth(t/.19))
    else:raise KeyError(k)
    shadow(im,'floor')
    if k!='our':fan_tag(im,1 if k in ['fan22','fan23','fan42'] else t)
    else:
        txt(im,'纯路人',116,746,57,'book',PALE)
        rect(im,96,744,218*smooth((t-.2)/.27),7,RED)
    return im


def pivot(r,k,t,u,ref):
    if k=='euro17':
        im=stillshot('el17',u,(.5,.48,1.03),(.5,.48,1.21),desc=('欧联杯决赛','曼联    2 : 0    阿贾克斯     /     2017.05.24'),t=t)
    elif k=='twice':
        im=plate('end',u,.29)
        for i,(key,name,date) in enumerate([('united18','穆里尼奥','2017/18'),('ole21','索尔斯克亚','2020/21')]):
            x=177+848*i
            mounted(im,key,u,x,92,706,578,(.63,.4,1.03) if i==0 else (.5,.27,1.03),rim=0)
            txt(im,name,x+356,753,55,'book',PAPER,'c')
            txt(im,date+'    英超亚军',x+356,844,33,'cn',PALE,'c')
    elif k.startswith('villa'):im=villa(r,k,t,u)
    elif k=='bridge':
        if t<2.52:im=stillshot('chelsea',u,(.51,.5,1.04),(.62,.54,1.19),tag=('斯坦福桥','LONDON     /     04 APR 2024'),t=t)
        else:
            im=plate('bridge',u,.52)
            center_result(im,'切尔西','曼联','23','斯坦福桥    /    2024.04.04','90′',t-2.52)
    elif k=='repeat':
        im=plate('bridge',u,.48)
        a=t>3.12
        center_result(im,'切尔西','曼联','43' if a else '33','斯坦福桥    /    2024.04.04',
                      '90 + 11′    ·    帕尔默' if a else '90 + 10′    ·    帕尔默（点球）',t if not a else t-3.12)
    elif k=='side':
        im=plate('cl99',u,.35)
        for j,(year,txt1,res) in enumerate([('1999','曼联  /  拜仁','2 : 1'),('2024','切尔西  /  曼联','4 : 3')]):
            x=528+864*j
            txt(im,year,x,263,46,'time',CREAM,'c')
            txt(im,res,x,499,206,'num',PAPER,'c')
            txt(im,txt1,x,743,61,'book',PAPER,'c')
            rect(im,x+60,818,146*smooth((t-2.94)/.28),7,RED)
    elif k=='palmer':
        im=plate('chelsea',u,.44,'left')
        mounted(im,'palmer',u,1035,74,585,799,(.49,.36,1.05),(.5,.26,1.24),rim=0)
        label(im,'科尔·帕尔默','Cole Palmer    /    切尔西',t,118,575)
        source(im,'2025 年资料照')
    elif k=='lesson':
        im=plate('bridge',u,.37)
        txt(im,'球迷给这段点评起的名字',961,322,38,'cn',PAPER,'c',smooth(t/.34),5)
        txt(im,'祖训',960,562,200,'headline',PAPER,'c',ease((t-4.46)/.28),9)
        rect(im,876,754,168*smooth((t-4.56)/.34),6,RED)
    elif k=='oldfan':
        im=plate('palmer2',u,.58,'left',(.50,.143,1.04),(.51,.137,1.11))
        label(im,'帽子戏法','斯坦福桥    /    2024.04.04',t,118,578)
        source(im,'帕尔默    /    2025 年资料照')
    elif k=='cup':
        im=plate('wembley',u,.48)
        center_result(im,'曼联','曼城','21','足总杯决赛    /    2024.05.25','加纳乔   30′         梅努   39′',t)
    elif k=='eighth':
        im=plate('stand',u,.38)
        kicker(im,'PREMIER LEAGUE    /    2023–24',122,166)
        txt(im,'六天前',116,312,97,'book')
        for j,(name,num) in enumerate([('曼城','01'),('曼联','08')]):
            x=330+j*742
            a=smooth((t-2.42-j*1.27)/.25)
            txt(im,num,x,593,196,'num',RED if j else PAPER,a=a)
            txt(im,name,x+256,652,62,'book',PAPER,a=a)
    elif k=='league':
        im=stillshot('stand',u,(.5,.49,1.27),(.47,.55,1.02))
    elif k=='league2':
        im=movie(r,'training',55.62+t,(.47,.48,1.02))
        source(im,'2011 年曼联训练    /    RED BULL ARENA')
    elif k=='season25':
        if ref and t<3.49:im=match(r,'eu25',343.11+t,'欧联杯决赛    /    毕尔巴鄂','21 MAY 2025')
        elif ref:im=match(r,'eu25',410.32+t-3.49,'欧联杯决赛    /    毕尔巴鄂','21 MAY 2025')
        else:
            im=plate('dugout',u,.43)
            center_result(im,'热刺','曼联','10','欧联杯决赛    /    毕尔巴鄂','2025.05.21',t)
    elif k=='fifteen':
        im=endcard('home26',u,'第十五名','英超    /    曼联','PREMIER LEAGUE    /    2024–25',t)
    elif k=='cutback':
        im=shaving(r,t*.82,5)
        label(im,'七个月后','2024.10    —    2025.05',t)
    else:raise KeyError(k)
    return im


def winning(r,k,t,u,ref):
    if k in ['jan26','ars','third','four']:
        idx=['jan26','ars','third','four'].index(k)
        date,op,res,place,bg=VICTORIES[idx]
        if k=='jan26' and t<3.27:
            im=plate('dugout',u,.42,'left')
            mounted(im,'carrick',u,1013,87,673,782,(.48,.45,1.01),(.53,.445,1.08),rim=0)
            label(im,'迈克尔·卡里克','Michael Carrick    /    2026 年 1 月',t,118,504)
            source(im,'卡里克    /    2025 年资料照')
        elif k=='ars' and ref:
            im=match(r,'ars26',348.37+t,'英超    /    阿森纳对曼联','25 JAN 2026')
        else:
            im=plate(bg,u,.62,'left')
            kicker(im,'2026.'+date+'    /    '+place,119,182)
            txt(im,'曼联    '+res+'    '+op,111,424,110,'headline',PAPER,limit=1550)
            tally(im,idx+1,1,t if k!='jan26' else t-3.27)
            if idx in [1,2]:
                txt(im,'库尼亚    87′' if idx==1 else '舍什科    90 + 4′',119,829,44,'book',CREAM)
    elif k=='reason':
        im=stillshot('emirates',u,(.66,.5,1.12),(.42,.48,1.02))
        label(im,'没有球的时候','阿森纳对曼联    /    防守复盘',t)
    elif k=='fivestart':
        im=stillshot('west2',u,(.50,.42,1.14),(.5,.38,1.02))
        label(im,'第五场','伦敦碗    /    2026.02.10',t,109,741)
    elif k=='minute90':
        im=plate('west',u,.44)
        center_result(im,'西汉姆联','曼联','10','LONDON STADIUM     /     2026.02.10','90′',t)
    elif k in ['six','sesko']:
        z=t if k=='six' else t+3.4
        if ref:im=match(r,'london',180.03+z,'英超    /    西汉姆联对曼联','10 FEB 2026')
        else:
            im=pitch_base('west',.36)
            b=box(im,562,1742,163,851)
            marker(im,'伦敦碗    /    90 + 6′','WEST HAM UNITED    /    MAN UNITED',1)
            txt(im,'扳平一球',101,502,76,'book')
            txt(im,'进攻示意',103,618,34,'cn',PALE)
            p=b(.51,.9);q=b(.846,.58);dest=b(.998,.486)
            player(im,p,RED,'姆伯莫','left')
            player(im,q,RED,'舍什科','top')
            a=path(im,p,q,smooth((z-1.74)/2.59),CREAM,-69)
            if z>=4.3:a=path(im,q,dest,smooth((z-4.3)/.80),GOLD,-36)
            ball(im,a)
    elif k=='one':
        im=plate('west',u,.39)
        center_result(im,'西汉姆联','曼联','11','LONDON STADIUM    /    2026.02.10','全场结束',t)
        tally(im,4,t=t,x=688,y=867,numerals=False,fail=True)
    elif k=='back':
        im=plate('west',u,.57,'left',(.52,.43,1.28),(.55,.49,1.02))
        slate(im,'FEBRUARY 2026     /     LONDON','西汉姆联','身处降级区',t)
    elif k=='spring':
        im=plate('home26',u,.48,'left',(.51,.778,1.00),(.52,.803,1.17))
        kicker(im,'PREMIER LEAGUE     /     2025–26',117,153)
        txt(im,'17 场，12 胜',112,339,95,'book',PAPER,a=smooth((t-.3)/.45))
        txt(im,'71',117,621,235,'num',PAPER,a=smooth((t-3.67)/.33))
        txt(im,'分',350,678,56,'cn',PALE,a=smooth((t-3.88)/.33))
        txt(im,'第三名',555,621,139,'headline',CREAM,a=smooth((t-4.94)/.33))
        txt(im,'赛季末 17 轮战绩    /    下方为全季积分与排名',116,827,34,'cn',PALE)
    elif k=='europe26':
        im=plate('mosaic',u,.59)
        for i,s in enumerate(['15','03']):
            x=[551,1353][i]
            txt(im,['2024 / 25','2025 / 26'][i],x,286,42,'time',PAPER,'c')
            txt(im,s,x,545,303,'num',PAPER,'c',smooth((t-1.74*i)/.28))
        rect(im,852,540,177,6,RED)
        line(im,1026,540,983,511,RED,6);line(im,1026,540,983,569,RED,6)
        txt(im,'重返欧冠',1353,788,48,'book',CREAM,'c',ease((t-2.89)/.25))
    else:raise KeyError(k)
    return im


def league_table(k,t,u):
    im=plate('palace2',u,.28,None,(.49,.58,1.05),(.49,.49,1.16))
    kicker(im,'PREMIER LEAGUE      /      2026–27',128,123)
    txt(im,'英超第 15 轮结束后',123,236,76,'book')
    heads=[('排名',172),('球队',414),('场次',873),('胜场',1092),('净胜球',1344),('积分',1630)]
    for s,x in heads:txt(im,s,x,362,34,'cn',PALE,'c' if x!=414 else 'l')
    rows=[[17,'桑德兰',15,3,'−11',13],[18,'伊普斯维奇',15,3,'−13',12],[19,'曼联',15,2,'−13',11],[20,'水晶宫',15,3,'−16',11]]
    for n,vals in enumerate(rows):
        y=467+n*105
        if n<2 and k!='safe':continue
        if n==0:rect(im,122,y+52,1635,3,GOLD,.88)
        if n==2:rect(im,119,y-48,1645,96,WINE,.85)
        for j,((name,x),val) in enumerate(zip(heads,vals)):
            if k=='math' and j not in [1,2,5]:continue
            if k=='advantage' and j in [0,4]:continue
            textcolor=GOLD if k=='point' and j==4 else PAPER
            txt(im,str(val),x,y,46 if j==1 else 53,'semi' if j==1 else 'time',textcolor,'c' if j!=1 else 'l')
    if k=='math':txt(im,'同分',920,513,71,'book',CREAM,'c',ease((t-2.12)/.52))
    if k=='advantage':txt(im,'？',1344,732,99,'book',GOLD,'c',ease((t-.41)/.36))
    source(im,'数据   /   Premier League')
    return im

def recent(r,k,t,u):
    if k=='autumn':
        if t<2.67:
            im=plate('carrick',u,.76,'left',(.5,.34,1.09),(.47,.33,1.16))
            label(im,'卡里克离任','2026.11.12',t,118,650)
            source(im,'2025 年资料照')
        else:
            im=plate('poch2',u,.87,'right',(.48,.51,1.03),(.46,.46,1.18))
            label(im,'波切蒂诺上任','2026.11.18',t-2.67,1210,617)
            source(im,'资料照    /    2026 年 6 月，执教美国队期间')
    elif k=='loss':
        im=plate('dugout',u,.40,'left')
        kicker(im,'MAURICIO POCHETTINO',125,265)
        txt(im,'执教前五场英超',123,404,84,'book')
        txt(im,'1 胜',123,649,133,'headline',PAPER,a=smooth(t/.33))
        txt(im,'4 负',577,649,133,'headline',RED,a=smooth((t-1.32)/.33))
    elif k=='december':
        if t<3.39:
            im=stillshot('palace',u,(.49,.48,1.01),(.53,.5,1.09),tag=('塞尔赫斯特公园','SOUTH LONDON    /    13 DEC 2026'),t=t)
        else:
            im=plate('palace2',u,.71,'left')
            label(im,'水晶宫','赛前排名    /    英超第 20',t-3.39)
    elif k=='context':
        im=plate('west2',u,.23,None,(.51,.47,1.08),(.55,.47,1.23))
        txt(im,'保级队',960,477,166,'headline',PAPER,'c',1.,3)
        txt(im,'二月    /    西汉姆联',960,688,42,'cn',PALE,'c',1-ease((t-.15)/.49))
        txt(im,'十二月    /    ？',960,688,42,'cn',RED,'c',ease((t-1.02)/.32))
    elif k=='heaven':
        im=pitch_base('palace2',.40)
        b=box(im,570,1746,146,832)
        x=.45+.067*u
        player(im,b(x,.53),RED,'海文','top',True)
        player(im,b(.19+u*.115,.67),(55,120,202),'马特塔','bottom')
        ball(im,path(im,b(.063,.27),b(.888,.48),ease((t-2.74)/5.9),GOLD,-87))
        marker(im,'水晶宫    1 : 0    曼联','SELHURST PARK    /    13 DEC 2026',t)
        txt(im,'看哪边？',108,516,72,'book')
        txt(im,'防守位置示意',109,643,32,'cn',PALE)
    elif k=='mateta':
        im=plate('palace2',u,.44)
        center_result(im,'水晶宫','曼联','20' if t<3.85 else '21','2026.12.13    /    SELHURST PARK',
                        '马特塔    ·    梅开二度' if t<3.85 else '姆伯莫    ·    81′',t if t<3.85 else t-3.85)
    elif k=='whistle':
        im=plate('palace',u,.23)
        txt(im,'FT',960,348,56,'mono',PALE,'c',1,7)
        txt(im,'2 : 1',960,567,211,'num',PAPER,'c')
        txt(im,'水晶宫        曼联',960,773,54,'book',PAPER,'c')
    elif k in ['math','point','advantage','safe']:im=league_table(k,t,u)
    elif k=='thirteen':
        im=stillshot('alex',u,(.5,.41,1.09),(.48,.355,1.27))
        marker(im,'弗格森的最后一个赛季','PREMIER LEAGUE    /    2012–13',t)
        source(im,'弗格森    /    2011 年资料照')
    elif k=='notyet':
        im=stillshot('trafford',u,(.55,.51,1.07),(.49,.51,1.005))
        label(im,'还剩 23 场','截至 2026.12.19    /    联赛第 15 轮后',t)
    elif k=='what':im=shaving(r,t*.61,3)
    elif k=='calendar':
        im=plate('stand',u,.32,'left')
        kicker(im,'DECEMBER     /     2026',136,126)
        txt(im,'年内剩余赛程',134,253,79,'book')
        for i,(s,name,place) in enumerate([('12.20','阿森纳','客场'),('12.27','诺丁汉森林','主场'),('12.30','桑德兰','主场')]):
            y=453+151*i;a=smooth((t-1.27-i*1.16)/.27)
            rect(im,137,y-71,1564*a,2,PALE,.63)
            txt(im,s,134,y,64,'time',PALE,a=a)
            txt(im,name,601,y,59,'book',PAPER,a=a)
            txt(im,place,1522,y,42,'cn',CREAM,a=a)
        source(im,'英国当地日期    /    Manchester United')
    elif k=='hair':
        im=plate('scissors',u,.69,'left')
        kicker(im,'THE UNITED STRAND',115,193)
        txt(im,'就算全赢',113,412,110,'headline')
        tally(im,3,x=116,y=670,t=1)
        txt(im,'最多三连胜',114,807,42,'book',CREAM)
    elif k=='end':
        im=plate('scissors',u,.57,'left',(.50,.50,1.35),(.50,.50,1.09))
        kicker(im,'THE UNITED STRAND',115,219)
        txt(im,'第四个自然年',107,422,114,'headline')
        txt(im,'2024    2025    2026',115,605,56,'time',PAPER)
        txt(im,'2027',884,605,56,'time',RED,a=smooth((t-1.02)/.27))
    else:raise KeyError(k)
    return im


def alarm(r,k,t,u,s):
    im=plate('emirates',min(1,s/14),.42,None,(.51,.5,1.19),(.45,.5,1.0))
    if k=='alarm':im=fade(im,clamp(t/.57))
    # Crisp bedside clock on a dark stand. The broadcast time is revealed a beat later.
    z=clamp((s-.17)/.64)
    txt(im,'12 月 21 日     星期一     /     北京时间',952,222,38,'semi',PAPER,'c',z,2)
    txt(im,'00',915,486,258,'time',PAPER,'r',z)
    txt(im,'25',1003,486,258,'time',PAPER,'l',z)
    if s%.99<.69:
        dot(im,960,451,14,RED);dot(im,960,532,14,RED)
    txt(im,'闹钟',951,669,43,'book',PAPER,'c',z,5)
    if s>1.41:
        f=ease((s-1.41)/.28)
        x=1049;y=669
        rect(im,x,y-20,82,40,(64,132,91) if f>.5 else SMOKE)
        dot(im,x,y,20,(64,132,91) if f>.5 else SMOKE)
        dot(im,x+82,y,20,(64,132,91) if f>.5 else SMOKE)
        dot(im,x+82*f,y,17,PAPER)
    if k=='fan5':fan_tag(im,t)
    if s>3.69:
        a=smooth((s-3.69)/.43)
        rect(im,582,756,756,2,PALE,a*.6)
        txt(im,'00:30     阿森纳   vs   曼联',960,833,44,'semi',PAPER,'c',a)
    if k=='time':im=fade(im,clamp((1-u)*4.1))
    return im

def credits(r,k,t,u,studio):
    if k=='precredit':
        im=title(2.5,poster=True)
        return fade(im,min(1,t/.14,(1-u)*5))
    pages=[
        ('再赢一场','独立球迷纪录短片',[
          '策划、编写、画面与配乐制作    /    曼联5计划 · Codex',
          '合成旁白及原创球迷角色    /    云健、云希',
          '截至 2026 年 12 月 19 日    ·    英超第 15 轮后']),
        ('赛后情书','王楚淇    /    足球评论',[
          '2026 年 1 月 26 日、2 月 11 日、12 月 14 日三期',
          '另参考王楚淇解说回放、足球梗指南bot 与球迷剪辑',
          '原声节选仅供本地审片，非本片专访' if studio else '本版由旁白转述，未使用或模仿本人声音']),
        ('看台上的镜头','摄影与影像档案',[
          '维拉一役    /    Locked Down Spectator    ·    CC BY 3.0',
          '慕尼黑新闻片    /    Universal Studios，1958',
          '三冠王影像    /    Seán Murray    ·    CC BY-SA 2.0']),
        ('曼彻斯特的声音','现场声、空镜与音乐',[
          '训练    cbetancourt     /     电车    G-13114     /     理发店    Oxlaey',
          '剪刀    Breviceps    ·    CC0     /     演奏音源    GeneralUser GS',
          '部分看台环境声跨场使用，战术示意图未采用追踪数据']),
        ('比赛档案','资料与统计',[
          'Manchester United    /    Premier League    /    UEFA    /    The FA',
          'Opta Analyst    /    Sky Sports    /    Chelsea FC',
          '独立制作，与俱乐部、播出机构及受引作者无隶属关系']),
        ('曼联5','再赢一场',[
          '下一场    /    阿森纳对曼联',
          '影像署名、许可及完整来源见仓库 CREDITS.md',
          'github.com/gzt7815/manutd5'])]
    j=min(len(pages)-1,int(t/4))
    head,sub,lines=pages[j]
    im=plate(['stand','dugout','cl99','scissors','night08','mosaic'][j],(t%4)/4,.24,'left')
    f=clamp(min(1,t%4/.22,(4-t%4)/.30))
    txt(im,head,126,281,100,'headline',PAPER,a=f)
    rect(im,129,415,67,6,RED,f)
    txt(im,sub,221,413,43,'semi',CREAM,a=f)
    for n,s in enumerate(lines):
        txt(im,s,129,586+103*n,37 if j<5 or n<2 else 44,'cn' if j<5 or n<2 else 'mono',PAPER,a=f,limit=1680)
    if j==2:
        txt(im,'Photo/Map: Arne Müseler  /  arne-mueseler.com  /  CC-BY-SA-3.0  /  https://creativecommons.org/licenses/by-sa/3.0/de/deed.de',129,934,25,'reg',PALE,a=f,limit=1660)
    return fade(im,clamp((24-t)/.75))

class Film:
    def __init__(self,cut):
        self.cut=cut
        self.ref=cut=='studio'
        self.ed=make_edit(cut)
        self.r=Reel()
    def frame(self,k,i):
        ed=self.ed;e=ed[k]
        if not 0<=i<e['n']:raise IndexError((k,i))
        t=i/FPS;u=i/max(1,e['n']-1)
        ref=self.ref;r=self.r
        def since(key):return (e['frame']+i-ed[key]['frame'])/FPS
        def run(a,b):return since(a)/max(.1,(ed[b]['frame']-ed[a]['frame'])/FPS)
        if k in NEW_SHOTS:im=succession(r,k,t,u,e,ref)
        elif k in EXPERT:im=guest(r,e,t,u,ref)
        elif k in ['desk','gap']:im=two_dates(r,k,t,u,ref)
        elif k in ['visit','vow','firstfour','fifth']:im=camera(r,k,t,u)
        elif k=='five':
            if ref:im=frank(k,u,t)
            else:
                im=plate('scissors',u,.72,'left',(.57,.58,1.2),(.49,.50,1.0))
                slate(im,'THE UNITED STRAND','连赢五场','再剪头发',t)
                tally(im,0,x=118,y=804,numerals=False)
        elif k=='title':im=title(t,e['n']/FPS)
        elif k in 'clock date news munich names busby wembley bobby europe68 wait bruce header prem'.split():
            im=history(r,k,t,u)
        elif k in 'barca nine keeper keeper2 teddy equal corner ole bus'.split():im=barcelona(r,k,t,u,since('keeper'),ref)
        elif k in ['moscow','post','sar','watch']:im=penalties(r,k,t,u,ref)
        elif k=='stats':
            im=stillshot('bench',u,(.49,.49,1.64),(.47,.50,1.16))
            label(im,'弗格森时间','Fergie Time    /    1992–2013',t)
        elif k.startswith('stats'):im=ranking(k,t,u,run('stats2','fan1'))
        elif k in ['last','last2','brom','result','out']:im=farewell(r,k,t,u)
        elif k in 'moyes cross cross2 cross3 count bent bent2 seventh'.split():im=moyes(r,k,t,u,since('cross'),ref)
        elif k in ['alarm','fan5','time']:im=alarm(r,k,t,u,since('alarm'))
        elif k.startswith('fan') or k=='our':im=callers(r,k,t,u,since('fan2') if k.startswith('fan2') else since('fan4'))
        elif k in 'euro17 twice bridge repeat side palmer lesson oldfan cup eighth league league2 season25 fifteen cutback'.split() or k.startswith('villa'):
            im=pivot(r,k,t,u,ref)
        elif k in 'jan26 ars reason third four fivestart minute90 six sesko one back spring europe26'.split():
            im=winning(r,k,t,u,ref)
        elif k in 'then now twelve two points13 points26 diff'.split():im=comparison(k,t,u,run('then','safe'))
        elif k=='end' and ref:im=frank(k,u,t)
        elif k in ['precredit','credits']:im=credits(r,k,t,u,ref)
        else:im=recent(r,k,t,u)
        for a,b,words in e['subs']:
            if a<=i<b:subtitle(im,words)
        return im
    def close(self):self.r.close()


NEW_SHOTS=set('handover promise gill term exit weekend monday paper roll backpost solskjaer fanYears extension october nextboss system bruno'.split())

def setup_tactics(k,t,u):
    im=pitch_base('end',.30)
    b=box(im,627,1764,151,867)
    if k=='system':
        old=t<3.49
        rows=[3,4,2,1] if old else [4,2,3,1]
        xs=[.81,.58,.36,.16]
        for x,n in zip(xs,rows):
            for j in range(n):
                y=.5 if n==1 else .17+j*.66/(n-1)
                player(im,b(x,y),RED if x==.81 else PALE)
        marker(im,'阿莫林    /    最后一场' if old else '卡里克    /    首战',
               'LEEDS UNITED   /   04 JAN 2026' if old else 'MANCHESTER CITY   /   17 JAN 2026',t)
        txt(im,'3–4–2–1' if old else '4–2–3–1',108,469,113,'num')
        txt(im,'三中卫' if old else '四后卫',110,642,56,'book',CREAM)
    else:
        f=ease((t-2.34)/1.99)
        marker(im,'布鲁诺·费尔南德斯','BRUNO FERNANDES',t)
        txt(im,'位置前移',106,525,80,'book')
        for j in range(4):player(im,b(.81,.17+j*.22),PALE)
        player(im,b(.14,.49),RED,'中锋','bottom')
        player(im,b(.56,.66),PALE)
        if f>.93:player(im,b(.56,.34),PALE)
        for y in [.16,.84]:player(im,b(.35,y),PALE)
        path(im,b(.60,.45),b(.34,.49),f,GOLD,-26)
        player(im,b(.60-.26*f,.45+.04*f),RED,'布鲁诺','top',True)
        txt(im,'进攻方向',103,681,32,'cn',PALE)
        cv2.arrowedLine(im,(504,681),(314,681),GOLD,5,cv2.LINE_AA,tipLength=.15)
    source(im,'首发阵型及位置示意    /    Premier League')
    return im

def succession(r,k,t,u,e,ref):
    if k=='handover':
        if t<2.16:im=stillshot('empty',u,(.49,.47,1.02),(.55,.51,1.09))
        else:
            im=plate('crowd14',u,.58,'left')
            label(im,'最后一个主场','老特拉福德    /    2013.05.12',t-2.16,120,646)
    elif k=='promise':
        im=plate('alex',u,.35,'left',(.47,.36,1.03),(.48,.34,1.12))
        kicker(im,'SIR ALEX FERGUSON    /    12 MAY 2013',122,207)
        if ref:
            raw=r.get('farewell',e['offset']+min(t,(e['body']-1)/FPS),True)
            paste(im,raw,1237,48)
            txt(im,'Your job now',120,395,81,'en',PAPER,a=smooth((t-.36)/.27))
            txt(im,'is to stand by',120,512,81,'en',PAPER,a=smooth((t-2.09)/.27))
            txt(im,'our new manager.',120,627,81,'en',CREAM,a=smooth((t-2.95)/.30))
            txt(im,'老特拉福德现场原声    /    来源  篮球竞界',123,807,29,'cn',PALE)
        else:
            txt(im,'支持新教练',120,481,128,'headline',PAPER,a=smooth((t-.4)/.29))
            txt(im,'弗格森告别演说    /    大意',123,686,38,'cn',PALE)
    elif k=='gill':
        if t<3.53:
            im=movie(r,'tram',65.6+t,(.48,.48,1.15))
            marker(im,'曼彻斯特    /    资料画面','METROLINK     /     2018',1)
        else:
            im=plate('empty',u,.43,'left')
            mounted(im,'gill',u,936,89,817,791,(.48,.49,1.02),(.43,.5,1.09),rim=0)
            kicker(im,'MANCHESTER UNITED',122,252)
            txt(im,'大卫·吉尔',115,421,104,'headline')
            txt(im,'David Gill    /    首席执行官',123,572,41,'cn',CREAM)
            txt(im,'2003  –  2013',123,746,58,'time',a=smooth((t-7.02)/.35))
    elif k=='term':
        im=plate('moyes',u,.67,'left',(.52,.151,1.03),(.54,.149,1.12))
        kicker(im,'DAVID MOYES     /     2013',123,197)
        txt(im,'六年',117,475,208,'headline',PAPER,a=smooth((t-2.56)/.27))
        txt(im,'合同期限',127,718,54,'cn',CREAM,a=smooth((t-2.73)/.27))
    elif k=='exit':
        if t<2.71:im=endcard('dugout',u,'莫耶斯离任','2014.04.22','MANCHESTER UNITED',t)
        else:
            im=plate('end',u,.38,'left')
            mounted(im,'giggsy',u,1014,93,599,773,(.51,.45,1.0),(.53,.45,1.06),rim=0)
            label(im,'瑞安·吉格斯','Ryan Giggs    /    临时主教练',t-2.71,125,563)
            source(im,'吉格斯    /    2015 年资料照')
    elif k in ['weekend','monday']:
        im=plate('wembley',u,.38,'left')
        mounted(im,'vangaal',u,1108,94,551,760,(.5,.4,1.04),(.54,.36,1.19),rim=0)
        saturday=k=='weekend'
        kicker(im,'LOUIS VAN GAAL',128,199)
        txt(im,'星期六' if saturday else '星期一',116,379,125,'headline',PAPER)
        txt(im,'2016.05.21' if saturday else '2016.05.23',123,545,48,'mono',CREAM)
        words='足总杯决赛    /    曼联    2 : 1    水晶宫' if saturday else '范加尔离任'
        txt(im,words,128,716,46,'cn',PAPER,a=smooth((t-(3.4 if saturday else .78))/.30),limit=862)
        source(im,'范加尔    /    2014 年资料照')
    elif k=='paper':
        im=plate('dugout',u,.34,'left',(.55,.47,1.29),(.52,.49,1.06))
        kicker(im,'DAVID MOYES     /     SIX YEARS',125,200)
        txt(im,'2013',121,465,189,'num')
        a=smooth((t-1.93)/1.05)
        rect(im,602,467,629*a,5,RED)
        txt(im,'2019',1336,465,189,'num',PAPER,a=a)
        txt(im,'莫耶斯合同原定期限',126,731,52,'book',CREAM)
    elif k=='roll':
        im=plate('stand',u,.24)
        kicker(im,'OLD TRAFFORD   /   2013 – 2019',115,131)
        for j,(p,name,xx,yy) in enumerate([
            ('moyes','莫耶斯',.54,.30),('giggsy','吉格斯（临时）',.49,.49),
            ('vangaal','范加尔',.51,.45),('united18','穆里尼奥',.77,.44),
            (None,'？',.5,.5)]):
            at=[.07,1.31,2.6,3.92,5.3][j]
            x=114+j*347
            if t<=at:
                rect(im,x,238,303,466,BLACK,.52)
                continue
            if p:mounted(im,p,clamp((t-at)/4),x,238,303,466,(xx,yy,1.03),(xx,yy,1.11),rim=0)
            else:
                rect(im,x,238,303,466,WINE)
                txt(im,'？',x+168,473,129,'book',PAPER,'c')
            txt(im,name if p else '',x+151,786,39,'book',PAPER,'c',limit=300)
    elif k=='backpost':
        if ref:im=match(r,'corners',159.01+t,'欧冠决赛    /    回看后点','26 MAY 1999')
        else:
            im=plate('cl99',u,.69,'left',(.43,.62,1.92),(.53,.63,1.44))
            label(im,'后门柱','巴塞罗那    /    1999.05.26',t)
    elif k=='solskjaer':
        im=plate('dugout',u,.32,'left')
        mounted(im,'ole21',u,1075,118,475,695,(.48,.34,1.02),(.5,.33,1.09),rim=0)
        label(im,'索尔斯克亚','2019 年 3 月    /    由临时主帅转正',t,119,558)
        source(im,'2021 年资料照')
    elif k=='fanYears':
        im=plate('dugout',u,.75,'left',(.44,.47,1.0),(.55,.51,1.17))
        txt(im,'2013   –   2019',116,276,69,'time')
        txt(im,'六年',109,466,115,'headline',PAPER)
        txt(im,'五个人',461,466,115,'headline',GOLD,a=smooth((t-4.18)/.26))
        fan_tag(im,t)
    elif k in ['extension','october']:
        im=plate('erik',u,.85,'left',(.533,.426,1.48),(.598,.429,1.67))
        label(im,'滕哈格续约' if k=='extension' else '滕哈格离任',
              '2024.07.04    /    合同延至 2026 年 6 月' if k=='extension' else '2024.10.28',t)
        source(im,'2022 年资料照')
    elif k=='nextboss':
        im=plate('dugout',u,.29,'left')
        mounted(im,'ruben',u,1066,96,553,762,(.48,.47,1.04),(.5,.49,1.09),rim=0)
        label(im,'鲁本·阿莫林','Ruben Amorim    /    2024.11.11',t,115,569)
    elif k in ['system','bruno']:im=setup_tactics(k,t,u)
    else:raise KeyError(k)
    return im
