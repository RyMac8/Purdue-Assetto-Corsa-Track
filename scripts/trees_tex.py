"""Leaf, needle and bark pictures, drawn leaf by leaf by this script."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
def cluster(n,base,rng,kind,bright):
    """round spray of leaves on twigs with gaps, lit from above"""
    q=n*2;im=Image.new('RGBA',(q,q),(0,0,0,0));d=ImageDraw.Draw(im);c=q/2
    tw=[]
    for k in range(13):                                             # twigs
        a=rng.uniform(0,2*np.pi);L=q*rng.uniform(.28,.46);p=np.array([c,c]);pts=[tuple(p)]
        for i in range(7): a+=rng.normal()*.28;p=p+L/7*np.array([np.cos(a),np.sin(a)]);pts.append(tuple(p));tw.append((p.copy(),a))
        d.line(pts,fill=(62,50,38,255),width=max(2,q//190))
    N=620 if kind!='fine' else 900;P=[]
    for i in range(N):
        t,a=tw[rng.integers(len(tw))];p=t+rng.normal(size=2)*q*.052
        if np.hypot(*(p-c))<q*.475: P.append((p,a))
    P.sort(key=lambda z:-z[0][1]+rng.normal()*q*.12)
    for p,a in P:
        s=q*rng.uniform(.020,.034)*(1.25 if kind=='maple' else .8 if kind=='fine' else 1.);a+=rng.normal()*.9;u=np.array([np.cos(a),np.sin(a)]);v=np.array([-u[1],u[0]])*rng.uniform(.45,1.)
        g=bright*(1.12-.42*(p[1]/q))*rng.uniform(.74,1.2);j=rng.normal(size=3)*[7,5,4];col=tuple(int(np.clip(x*g+y,0,255)) for x,y in zip(base,j))+(255,)
        if kind=='maple': sh=[(1.5,0),(.75,.35),(.8,1.),(.2,.55),(-.6,.75),(-.45,.1),(-.45,-.1),(-.6,-.75),(.2,-.55),(.8,-1.),(.75,-.35)]
        else: sh=[(1.5,0),(.8,.5),(0,.62),(-.8,.35),(-1.1,0),(-.8,-.35),(0,-.62),(.8,-.5)]
        d.polygon([tuple(p+u*x*s+v*y*s) for x,y in sh],fill=col)
    a=np.asarray(im.resize((n,n),Image.LANCZOS)).copy();r=np.hypot(*(np.mgrid[0:n,0:n]-n/2+.5));a[r>n*.49,3]=0;return Image.fromarray(a)
def spruce(n,base,rng,bright=1.):
    """conifer bough: needles along drooping side twigs, 2:1 wide"""
    q=n*2;im=Image.new('RGBA',(q,q),(0,0,0,0));d=ImageDraw.Draw(im)
    for k in range(52):
        t=k/51;x=q*(.04+.92*t);w=q*.46*(1-t*.82)*rng.uniform(.8,1.05)
        for sg in(-1,1):
            p0=np.array([x,q/2]);a=sg*(1.15-.25*t)+rng.normal()*.08
            for i in range(26):
                p=p0+np.array([np.cos(a),np.sin(a)])*w*i/26;g=bright*rng.uniform(.7,1.2)*(1.1-.3*p[1]/q)
                for s2 in(-1,1): b=a+s2*.85+rng.normal()*.2;e=p+np.array([np.cos(b),np.sin(b)])*q*.026;d.line((*p,*e),fill=tuple(int(np.clip(z*g+rng.normal()*5,0,255)) for z in base)+(255,),width=max(3,q//150))
    d.line((q*.02,q/2,q*.97,q/2),fill=(70,54,40,255),width=q//90);return im.resize((n,n),Image.LANCZOS)
def leaves(seed=4,n=512):
    """4 x 2 sheet: oak, maple, ash, spruce ; top row sunlit, bottom row shaded"""
    r=np.random.default_rng(seed);S=Image.new('RGBA',(4*n,2*n),(60,80,40,0))
    for j,b in enumerate((1.,.66)):
        S.paste(cluster(n,(86,108,48),r,'oak',b),(0,j*n));S.paste(cluster(n,(98,124,54),r,'maple',b),(n,j*n));S.paste(cluster(n,(116,134,66),r,'fine',b),(2*n,j*n));S.paste(spruce(n,(56,80,58),r,b),(3*n,j*n))
    a=np.asarray(S).astype(float);from scipy.ndimage import gaussian_filter as G
    w=a[...,3:]/255;bl=np.dstack([G(a[...,k]*w[...,0],7) for k in range(3)])/np.maximum(G(w[...,0],7),.02)[...,None];a[...,:3]=np.where(w>.5,a[...,:3],bl);return Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA')    # leaf colour carried past the edges, so no dark rims
def bark(n=256,seed=2):
    from scipy.ndimage import gaussian_filter as G
    r=np.random.default_rng(seed);a=G(r.normal(size=(n,n)),(14,1.3),mode='wrap');a/=a.std();b=G(r.normal(size=(n,n)),(3,.7),mode='wrap');b/=b.std();return Image.fromarray(np.clip(np.array([104,92,78.])*(1+.2*a+.12*b)[...,None],0,255).astype('uint8'))
if __name__=='__main__':
    L=leaves();B=Image.new('RGBA',L.size,(150,180,215,255));B.alpha_composite(L);B.convert('RGB').resize((1400,700)).save('data/leaves.jpg')
