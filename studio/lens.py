"""Photography, typography and shot primitives for ManU5. All positions in 1920x1080."""
from functools import lru_cache
import math, os
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
from edit import WORK, ROOT, FPS

W,H=1920,1080
BLACK=(12,14,17)
PAPER=(249,246,231)
PALE=(197,199,192)
RED=(255,62,59)
GOLD=(249,193,119)
GREEN=(154,217,158)
INK=(27,29,31)
cv2.setNumThreads(2)
FONT_DIR=Path(os.environ.get('MANU5_FONTS', 'C:/Windows/Fonts'))
FONT={
    'cn':('NotoSansSC-VF.ttf',550), 'body':('NotoSansSC-VF.ttf',460),
    'semi':('NotoSansSC-VF.ttf',685),'bold':('NotoSansSC-VF.ttf',880),
    'book':('NotoSerifSC-VF.ttf',650),'headline':('NotoSerifSC-VF.ttf',880),
    'poster':('impact.ttf',0),'num':('arialnb.ttf',0),'time':('consolab.ttf',0),
    'mono':('consola.ttf',0),'en':('arialbd.ttf',0),'reg':('arial.ttf',0)
}
@lru_cache(165)
def font(kind,size):
    name,w=FONT[kind]
    path=FONT_DIR/name
    if not path.exists():path=FONT_DIR/('NotoSerifSC-VF.ttf' if kind in ['book','headline'] else 'NotoSansSC-VF.ttf')
    f=ImageFont.truetype(str(path),int(size))
    if w:
        axes=f.get_variation_axes()
        coords=[min(int(a['maximum']),max(w,int(a['minimum']))) if i==0 else a['default'] for i,a in enumerate(axes)]
        f.set_variation_by_axes(coords)
    return f

def clamp(v,lo=0.,hi=1.):
    return max(lo,min(hi,v))
def ease(t):
    t=clamp(t);return t*t*(3-2*t)
def smooth(t):
    return 1-(1-clamp(t))**3
def mix(a,b,t):
    return a+(b-a)*t
def solid(color=BLACK,w=W,h=H):
    return np.full((h,w,3),color,np.uint8)
def rect(im,x,y,w,h,c=PAPER,a=1.):
    if a<=0:return
    x0,y0,x1,y1=max(0,round(x)),max(0,round(y)),min(im.shape[1],round(x+w)),min(im.shape[0],round(y+h))
    if x1<=x0 or y1<=y0:return
    roi=im[y0:y1,x0:x1]
    if a>=.999:roi[:]=c
    else:cv2.addWeighted(roi,1-a,solid(c,x1-x0,y1-y0),a,0,roi)
def line(im,x0,y0,x1,y1,c=PAPER,w=2):
    cv2.line(im,(round(x0),round(y0)),(round(x1),round(y1)),c,int(w),cv2.LINE_AA)
def dot(im,x,y,r,c=PAPER,w=-1):
    cv2.circle(im,(round(x),round(y)),int(r),c,w,cv2.LINE_AA)
def paste(im,p,x,y,a=1):
    x,y=round(x),round(y);hh,ww=p.shape[:2];H0,W0=im.shape[:2]
    l,t,r,b=max(0,x),max(0,y),min(x+ww,W0),min(y+hh,H0)
    if r<=l or b<=t or a<=0:return
    q=p[t-y:b-y,l-x:r-x];target=im[t:b,l:r]
    if a>=1:target[:]=q
    else:cv2.addWeighted(target,1-a,q,a,0,target)

@lru_cache(420)
def glyph(s,size,kind,spacing=0,stroke=0):
    f=font(kind,size);box=f.getbbox(s,stroke_width=stroke)
    extra=max(0,len(s)-1)*spacing
    page=Image.new('L',(max(1,int(box[2]-box[0]+extra+20)),max(1,int(box[3]-box[1]+22))))
    d=ImageDraw.Draw(page)
    if spacing!=0:
        x=8-box[0]
        for ch in s:
            d.text((x,8-box[1]),ch,font=f,fill=255,stroke_width=stroke)
            x+=f.getlength(ch)+spacing
    else:d.text((8-box[0],8-box[1]),s,font=f,fill=255,stroke_width=stroke)
    bb=page.getbbox()
    return np.asarray(page.crop(bb) if bb else page)

def ink(im,mask,x,y,c,a=1.):
    if a<=0:return
    x,y=round(x),round(y);hh,ww=mask.shape;H0,W0=im.shape[:2]
    l,t,r,b=max(0,x),max(0,y),min(x+ww,W0),min(y+hh,H0)
    if r<=l or b<=t:return
    m=mask[t-y:b-y,l-x:r-x]
    roi=im[t:b,l:r]
    if a>=.999:
        # Using 8-bit masks avoids allocating a floating-point frame for each glyph.
        m3=cv2.cvtColor(m,cv2.COLOR_GRAY2RGB)
        bg=cv2.multiply(roi,cv2.bitwise_not(m3),scale=1/255.)
        fg=cv2.multiply(m3,tuple(float(i)/255 for i in c)+(0.,))
        cv2.add(bg,fg,roi)
    else:
        f=(m.astype('float32')*(a/255.))[:,:,None]
        roi[:]=(roi*(1-f)+np.array(c,'float32')*f).astype('uint8')

def txt(im,s,x,y,size,kind='cn',c=PAPER,align='l',a=1.,space=0,limit=0,stroke=0):
    if a<.005 or not s:return (0,0)
    m=glyph(str(s),int(size),kind,space,stroke)
    if limit and m.shape[1]>limit:
        m=cv2.resize(m,(int(limit),max(1,round(m.shape[0]*limit/m.shape[1]))),interpolation=cv2.INTER_AREA)
    h,w=m.shape;xx=x-(w/2 if align=='c' else w if align=='r' else 0)
    ink(im,m,xx,y-h/2,c,a)
    return w,h

def subtitle(im,words):
    mask=glyph(words,47,'semi',1)
    if mask.shape[1]>1530:
        mask=cv2.resize(mask,(1530,int(mask.shape[0]*1530/mask.shape[1])))
    y=980-mask.shape[0]//2;x=(W-mask.shape[1])//2
    edging=cv2.dilate(cv2.copyMakeBorder(mask,5,5,5,5,cv2.BORDER_CONSTANT,value=0),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    ink(im,edging,x-5,y-4,(4,4,4),.80);ink(im,mask,x,y,(255,254,248))

@lru_cache(7)
def photo(name):
    p=WORK/'archive'/(name+('.png' if name in ('bryan','ruben') else '.jpg'))
    with Image.open(p) as src:
        if src.width>4100 and src.height>2800:src.draft('RGB',(2200,1450))
        src.thumbnail((4096,3456),Image.Resampling.LANCZOS)
        pic=np.array(ImageOps.exif_transpose(src).convert('RGB'))
    if pic.shape[1]<1000:
        pic=cv2.resize(pic,None,fx=1.75,fy=1.75,interpolation=cv2.INTER_CUBIC)
    return grade(pic)
def grade(pic):
    # Low roll-off at both ends keeps old newspaper prints and phone footage together.
    lut=np.arange(256,dtype='float32')/255.
    lut=lut*255 + 12*(lut-.5) - 4
    lut[0:26]=np.linspace(6,lut[26],26)
    lut[205:]=np.linspace(lut[205],248,51)
    maps=np.array([lut*1.012,lut*.995+1,lut*.964+6]).T.round().clip(0,255).astype('uint8')
    return cv2.LUT(pic,maps[None,:,:])
def crop(src,w=W,h=H,cam=(.5,.5,1.)):
    cx,cy,z=cam
    sh,sw=src.shape[:2]
    scale=max(w/sw,h/sh)*max(1,z)
    x=clamp(cx*sw-w/(scale*2),0,max(0,sw-w/scale))
    y=clamp(cy*sh-h/(scale*2),0,max(0,sh-h/scale))
    matrix=np.array([[1/scale,0,x],[0,1/scale,y]],np.float64)
    return cv2.warpAffine(src,matrix,(int(w),int(h)),flags=cv2.WARP_INVERSE_MAP|cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def still(name,t,p0=None,p1=None,w=W,h=H):
    p0=p0 or (.5,.48,1.01);p1=p1 or (p0[0]+.015,p0[1],p0[2]+.085)
    u=.68*clamp(t)+.32*ease(t)
    return crop(photo(name),w,h,tuple(mix(a,b,u) for a,b in zip(p0,p1)))

@lru_cache(7)
def shade(key):
    x=np.linspace(0,1,W,dtype=np.float32)[None,:]
    y=np.linspace(0,1,H,dtype=np.float32)[:,None]
    z=np.ones((H,W),np.float32)
    if key=='left':z*=.18+.82*np.clip((x-.10)*1.2,0,1)**.8
    elif key=='right':z*=.16+.84*np.clip((.96-x)*1.3,0,1)**.8
    elif key=='floor':z*=1-.82*np.clip((y-.40)/.58,0,1)**1.1
    elif key=='ceiling':z*=.35+.65*np.minimum(1,y*3)
    elif key in ['vignette','arch']:
        z*=1-.22*(((x-.50)**2+(y-.46)**2)*1.97)**1.3
        z*=1-.59*np.clip((y-.69)/.31,0,1)**1.35
        z*=1-.26*np.clip((.21-y)/.21,0,1)**1.2
    else:raise ValueError(key)
    return cv2.cvtColor((255*z).round().clip(0,255).astype('uint8'),cv2.COLOR_GRAY2RGB)
def shadow(im,style='vignette'):
    return cv2.multiply(im,shade(style),im,scale=1/255.)
def dark(im,strength=.38):
    return cv2.convertScaleAbs(im,alpha=strength,beta=1)
def darken(im,strength=.38):
    cv2.convertScaleAbs(im,im,alpha=strength,beta=1)
def fade(im,amt):
    return cv2.convertScaleAbs(im,alpha=clamp(amt),beta=0)
def flat(im,factor=.6):
    g=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_RGB2GRAY),cv2.COLOR_GRAY2RGB)
    return cv2.addWeighted(im,1-factor,g,factor,0)
def mounted(im,k,t,x,y,w,h,a=None,b=None,rim=6):
    rect(im,x-rim,y-rim,w+2*rim,h+rim*2,PAPER)
    paste(im,still(k,t,a,b,w,h),x,y)
def marker(im,text,line2,t,x=102,y=108):
    f=smooth(t/.32)
    masklen=min(890,max(glyph(text,34,'semi').shape[1],glyph(line2,23,'en',2).shape[1])+71)
    if text in {'三冠王游行','重建中的曼联','曼彻斯特','足总杯冠军','英超冠军','莫斯科    /    卢日尼基','慕尼黑纪念钟','塞尔赫斯特公园','斯坦福桥'}:
        rect(im,x-18,y-34,masklen,114,BLACK,.58*f)
    rect(im,x,y-14,5,70*f,RED)
    txt(im,text,x+23,y+4,34,'semi',PAPER,a=f)
    txt(im,line2,x+23,y+48,23,'en',PAPER,space=2,a=f,limit=795)
def label(im,name,desc,at,x=116,y=770,show=True):
    f=smooth(at/.4)
    if not show:return
    txt(im,name,x+20*(1-f),y,69,'book',PAPER,a=f)
    rect(im,x,y+62,51*f,5,RED)
    txt(im,desc,x+72,y+62,29,'cn',PAPER,a=f)
def kicker(im,english,x=112,y=182):
    rect(im,x,y-3,55,6,RED)
    txt(im,english,x+76,y,25,'en',PAPER,space=3)
def source(im,text):
    txt(im,text,1818,887,24,'cn',(227,227,219),'r',limit=1250)

class Reel:
    """Sequential decode with accurate seeking at edits. Cache one decoder per nearby clip."""
    def __init__(self):
        self.files={}
    def get(self,key,t,ref=False):
        if ref:p=WORK/'review'/(key+'.mp4')
        else:p=WORK/'archive'/(key+('.ogv' if key=='news' else '.webm'))
        if p not in self.files:
            if len(self.files)>4:
                self.files.pop(next(iter(self.files)))[0].release()
            cap=cv2.VideoCapture(str(p),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
            if not cap.isOpened():raise RuntimeError('Missing movie '+str(p))
            self.files[p]=[cap,cap.get(cv2.CAP_PROP_FPS),-1,None]
        v=self.files[p];cap=v[0]
        n=round(t*v[1])
        if n==v[2] and v[3] is not None:return v[3]
        if n<v[2] or n>v[2]+6:
            cap.set(cv2.CAP_PROP_POS_FRAMES,n)
        else:
            for _ in range(n-v[2]-1):cap.grab()
        ok,bgr=cap.read()
        if not ok:raise RuntimeError(f'{key} frame {n} at {t}')
        v[2]=n;v[3]=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB)
        return v[3]
    def close(self):
        for v in self.files.values():v[0].release()
        self.files.clear()
