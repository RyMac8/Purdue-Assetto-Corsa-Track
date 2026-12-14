"""House textures, all drawn by this script (no outside pictures)."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter as GF
R=np.random.default_rng(11)
def N(n,s,w=None): a=GF(R.normal(size=(n,w or n)),s,mode='wrap');return (a-a.mean())/a.std()
I=lambda a:Image.fromarray(np.clip(a,0,255).astype('uint8'))
def siding(c,n=256,boards=16):
    """lap siding, 2 m square"""
    y=(np.arange(n)*boards/n)%1;sh=np.where(y>.88,.62,1-.10*(1-y))[:,None];a=np.array(c,float)*(sh*(1+.02*N(n,6)+.012*GF(R.normal(size=(n,n)),(.5,9),mode='wrap')*9))[...,None];return I(a)
def brick(c,mortar=(168,160,148),n=512,rows=24):
    """running-bond brick, 1.63 m square"""
    h=n/rows;w=n/8;im=np.zeros((n,n,3));im[:]=mortar;v=np.array(c,float)
    for r in range(rows):
        for k in range(-1,9):
            x0=int(k*w+(r%2)*w/2)+1;x1=int((k+1)*w+(r%2)*w/2)-2;y0,y1=int(r*h)+1,int((r+1)*h)-2;f=1+R.normal()*.11;im[y0:y1+1,max(x0,0):max(min(x1+1,n),0)]=v*f+R.normal(size=3)*4
    im[:,:int(w/2)]=np.where(True,im[:,:int(w/2)],0);return I(im*(1+.05*N(n,1.)+.03*N(n,30))[...,None])
def shingle(c,n=512,rows=28):
    """asphalt shingles, 4 m square"""
    h=n/rows;im=np.zeros((n,n));
    for r in range(rows):
        y0,y1=int(r*h),int((r+1)*h);x=int(R.integers(0,20))
        while x<n+20:
            w=int(R.integers(14,30));im[y0:y1,max(x-20,0):min(x-20+w,n)]=1+R.normal()*.10;x+=w
        im[y0:y0+2]*=.72
    return I(np.array(c,float)*(im*(1+.07*N(n,.6)+.06*N(n,40)))[...,None])
def flat(c,amp=.04,n=256): return I(np.array(c,float)*(1+amp*N(n,1.)+amp*N(n,20))[...,None])
def metal(c,n=256):
    x=(np.arange(n)/n*6)%1;s=np.where(x<.05,1.18,np.where(x<.09,.72,1.))[None,:];return I(np.array(c,float)*(s*(1+.015*N(n,12)))[...,None])
def glass(d,x0,y0,x1,y1,dark=(38,46,56),refl=(96,116,138),curtain=0.):
    h=y1-y0
    for y in range(y0,y1): t=(y-y0)/h;k=(1-t)**1.6*.75;d.line((x0,y,x1-1,y),fill=tuple(int(a*(1-k)+b*k) for a,b in zip(dark,refl)))
    if curtain:
        w=(x1-x0)*curtain*.5
        for a,b in((x0,x0+w),(x1-w,x1)): d.rectangle((a,y0,b,y1-1),fill=(176,172,160))
def atlas(n=1024):
    """4 x 4 cells: windows (row 0-1), doors (row 2), shop and flat windows (row 3)"""
    im=Image.new('RGB',(n,n),(200,200,196));d=ImageDraw.Draw(im);c=n//4
    trims=[(232,231,225),(226,222,208),(92,80,66),(60,62,64)]
    for r in(0,1):
        for k in range(4):
            x,y=k*c,r*c;t=trims[k];d.rectangle((x,y,x+c-1,y+c-1),fill=t);m=26;d.rectangle((x+3,y+3,x+c-4,y+c-4),outline=tuple(int(q*.86) for q in t),width=3)
            glass(d,x+m,y+m,x+c-m,y+c-m-6,curtain=[0,.45,.25,.0][(k+r)%4])
            md=y+c//2-3;d.rectangle((x+m,md-6,x+c-m,md+6),fill=t);d.line((x+m,md+7,x+c-m,md+7),fill=(40,40,40),width=2)
            if r==1: d.rectangle((x+c//2-4,y+m,x+c//2+4,md),fill=t)
            d.line((x+m,y+m,x+c-m,y+m),fill=(50,52,54),width=4);d.rectangle((x,y+c-16,x+c-1,y+c-1),fill=tuple(min(255,int(q*1.05)) for q in t));d.line((x,y+c-17,x+c-1,y+c-17),fill=(90,88,82),width=2)
    for k,col in enumerate([(120,44,36),(232,230,222),(52,66,84),(72,54,40)]):
        x,y=k*c,2*c;d.rectangle((x,y,x+c-1,y+c-1),fill=(228,226,219));a,b=x+26,x+c-26;d.rectangle((a,y+22,b,y+c),fill=col);q=tuple(int(v*.74) for v in col)
        for i in(0,1):
            for j in(0,1): w=(b-a)//2;d.rectangle((a+16+i*w,y+118+j*70,a+w-14+i*w,y+170+j*70),outline=q,width=4)
        glass(d,a+18,y+38,b-18,y+104);d.ellipse((b-22,y+150,b-10,y+162),fill=(190,170,110))
    x,y=0,3*c;d.rectangle((x,y,x+c-1,y+c-1),fill=(70,72,74))                      # shopfront
    glass(d,x+10,y+10,x+c//2-5,y+c-34,(30,36,42),(110,126,140));glass(d,x+c//2+5,y+10,x+c-10,y+c-34,(30,36,42),(110,126,140));d.rectangle((x,y+c-32,x+c,y+c),fill=(96,92,86))
    x=c;d.rectangle((x,y,x+c-1,y+c-1),fill=(214,212,204));glass(d,x+16,y+16,x+c//2-5,y+c-18,curtain=.3);glass(d,x+c//2+5,y+16,x+c-16,y+c-18,curtain=.2)   # double flat window
    x=2*c;d.rectangle((x,y,x+c-1,y+c-1),fill=(222,220,212))                        # garage door
    for j in range(4): d.rectangle((x+12,y+14+j*60,x+c-12,y+68+j*60),outline=(176,174,166),width=4)
    x=3*c;d.rectangle((x,y,x+c-1,y+c-1),fill=(66,68,70));glass(d,x+12,y+12,x+c-12,y+c-14,(34,44,54),(120,140,158))                                   # dark office window
    a=np.asarray(im).astype(float);return I(a*(1+.02*N(n,1.2))[...,None])
cell=lambda r,k:(k/4+.002,r/4+.002,(k+1)/4-.002,(r+1)/4-.002)
def baydoor(n=512):
    """white sectional roll-up door, 4.6 x 4.1 m, with a row of small windows"""
    im=Image.new('RGB',(n,n),(206,207,204));d=ImageDraw.Draw(im);k=7;h=n/k
    for r in range(k):
        y=int(r*h);d.rectangle((0,y,n,y+3),fill=(120,122,122));d.rectangle((0,y+4,n,y+7),fill=(228,229,226))
        for q in range(1,6): d.line((0,y+8+q*h/6,n,y+8+q*h/6),fill=(192,194,191),width=2)
    for q in range(4): glass(d,int(40+q*115),int(2*h+14),int(40+q*115+86),int(3*h-12));d.rectangle((40+q*115-4,int(2*h+10),40+q*115+90,int(3*h-8)),outline=(150,152,152),width=4)
    d.rectangle((n//2-18,n-int(h*.5)-5,n//2+18,n-int(h*.5)+5),fill=(60,60,62));d.rectangle((0,n-9,n,n),fill=(40,40,42));a=np.asarray(im).astype(float);return I(a*(1+.02*N(n,2)+.02*N(n,40))[...,None])
