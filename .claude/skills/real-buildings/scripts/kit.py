"""Shared kit for houses (level B): the parts most houses on a street have, so a spec only says where they are and how big.
from kit import *   inside data/buildings/<id>/spec.py
Frame(azimuth, origin)  right-angled house axes: s = to the house's right when you look along its long axis (about east), t = along the long axis (about north); f(s, t) -> [east, north]
Kit(frame) collects walls, extras and pictures:  k.roof, k.rake, k.bracket, k.downspout, k.chimney, k.steps, k.rail, k.dormer;  window() / pictures() make the openings
No measured numbers belong here, only shapes. Sizes come from the spec."""
import numpy as np,os
from PIL import Image,ImageDraw
import mats as MK
class Frame:
    def __init__(f,az,o=(0.,0.)): a=np.radians(az);f.A=np.array([np.cos(a),-np.sin(a)]);f.T=np.array([np.sin(a),np.cos(a)]);f.o=np.array(o,float)
    def __call__(f,s,t): return (f.o+f.A*s+f.T*t).tolist()
    def inv(f,p): d=np.asarray(p,float)[:2]-f.o;return float(d@f.A),float(d@f.T)
    def vec(f,s,t): return (f.A*s+f.T*t).tolist()
def pictures(D,frame=(236,234,228),dark=(34,36,44)):
    """window pictures, written to <building>/img: dh<k> double-hung white sash, dk<k> dark sash with three upright bars above, screen<k> porch screen, door6 white door with six panes, louver"""
    os.makedirs(D+'/img',exist_ok=True)
    def sash(n,k,c,bars,curtain=0):
        im=MK.glass(k,256,420);d=ImageDraw.Draw(im,'RGBA')
        if curtain: d.rectangle((0,0,256,200),fill=(196,198,206,70));[d.line((x,0,x,200),fill=(90,92,100,60),width=3) for x in range(10,256,17)]
        d.rectangle((0,203,256,219),fill=c)
        for i in range(1,bars+1): x=256*i/(bars+1);d.rectangle((x-4,0,x+4,203),fill=c)
        im.save(f'{D}/img/{n}.png')
    sash('dh0',0,frame,0);sash('dh1',2,frame,0);sash('dk0',1,dark,3,1);sash('dk1',3,dark,3)
    for k in range(2): im=Image.blend(MK.glass(k+1,256,256),Image.new('RGB',(256,256),(44,44,44)),.62);im.save(f'{D}/img/screen{k}.png')
    im=Image.new('RGB',(256,560),(40,40,38));d=ImageDraw.Draw(im);d.rectangle((22,10,256,500),fill=(196,194,188));d.rectangle((52,40,226,170),fill=(38,42,46))
    for i in (1,2): d.rectangle((52+58*i-3,40,52+58*i+3,170),fill=(196,194,188))
    d.rectangle((52,102,226,108),fill=(196,194,188));d.rectangle((52,220,226,460),outline=(168,166,160),width=5);d.rectangle((0,500,256,560),fill=(34,32,30));im.save(D+'/img/door6.png')
    im=Image.new('RGB',(128,128),(206,204,198));d=ImageDraw.Draw(im)
    for i in range(6): d.rectangle((8,10+i*19,120,20+i*19),fill=(92,90,86))
    im.save(D+'/img/louver.png')
PICS={n:dict(img=f'img/{n}.png',gloss=n!='louver' and n!='door6') for n in('dh0','dh1','dk0','dk1','screen0','screen1','door6','louver')}
def window(r,pic,n=1,frame='white',casing=.10,cmat='trim',recess=.09,mw=.10,**k):
    """one window, or n side by side; r = the glass with its sash, the casing goes around it"""
    o=dict(r=list(map(float,r)),frame=frame,reveal=frame,fw=.05,recess=recess,casing=[casing,cmat,.03],sill=[.05,cmat,.07,casing]);o.update(dict(lights=n,mw=mw,mmat=cmat,pics=[pic] if isinstance(pic,str) else pic) if n>1 else dict(glass=pic));o.update(k);return o
class Kit:
    def __init__(k,f): k.f=f;k.x=[];k.walls=[]
    def P(k,s,t,h): return [*k.f(s,t),float(h)]
    def poly(k,L,mat,out,lod=0,**q): o=k.f.vec(*out[:2]);k.x.append(dict(k='poly',p=[k.P(*p) for p in L],mat=mat,lod=lod,out=[*o,float(out[2])],**q))
    def roof(k,faces,mat='shingle',thick=.16,under='soffit'):
        """faces = [(polygon [(s,t,h)...], slope direction (ds,dt))]; each gets shingles on top and boards below, which people see under the overhang"""
        for L,(a,b) in faces: k.poly(L,mat,(a,b,1.));k.poly([(s,t,h-thick) for s,t,h in L],under,(-a*.2,-b*.2,-1.),1)
    def rake(k,a,b,out,thick=.16,mat='trim',lod=0): k.poly([(a[0],a[1],a[2]-thick),(b[0],b[1],b[2]-thick),b,a],mat,(*out,0.),lod)
    def gutter(k,a,b,out,mat='trim'): o=np.array(out)*.1;A=(a[0]+o[0],a[1]+o[1]);B=(b[0]+o[0],b[1]+o[1]);h=a[2];k.poly([(*A,h-.14),(*B,h-.14),(*B,h-.02),(*A,h-.02)],mat,(*out,0.),1);k.poly([(*A,h-.02),(*B,h-.02),(b[0],b[1],h-.02),(a[0],a[1],h-.02)],mat,(0,0,1.),2);k.poly([(*A,h-.14),(*B,h-.14),(b[0],b[1],h-.14),(a[0],a[1],h-.14)],mat,(0,0,-1.),2)
    def bracket(k,s,t,out,h,d=.5,drop=.5,r=.045,mat='trim'): k.x+=[dict(k='tube',path=[k.P(s,t,h-drop),k.P(s+out[0]*d,t+out[1]*d,h-.06)],r=r,n=4,mat=mat,lod=1),dict(k='tube',path=[k.P(s+out[0]*.04,t+out[1]*.04,h-drop-.1),k.P(s+out[0]*.04,t+out[1]*.04,h-.05)],r=r,n=4,mat=mat,lod=2)]
    def downspout(k,path,r=.045,mat='trim'): k.x.append(dict(k='tube',path=[k.P(*p) for p in path],r=r,n=4,mat=mat,lod=1))
    def block(k,s0,s1,t0,t1,y0,y1,mat,lod=0,**q): k.x.append(dict(k='prism',ring=[k.f(s0,t0),k.f(s1,t0),k.f(s1,t1),k.f(s0,t1)],y=[float(y0),float(y1)],mat=mat,lod=lod,**q))
    def chimney(k,s0,s1,t0,t1,top,y0=-1.,base=None,mat='brick',cap='cap'):
        """base = (t0, t1, h_low, h_high, s_in, s_out): wide lower part whose shoulder slopes between the two heights"""
        k.block(s0,s1,t0,t1,y0,top,mat);k.block(s0-.06,s1+.06,t0-.06,t1+.06,top,top+.10,cap,1);k.x.append(dict(k='lathe',p=k.f((s0+s1)/2,(t0+t1)/2),prof=[[.13,top+.1],[.13,top+.28],[.17,top+.3],[0,top+.36]],n=6,mat='metal',lod=1))
        if base:
            b0,b1,hl,hh,si,so=base
            for a,b in((t1,b1),(t0,b0)):
                if abs(a-b)<.05: continue
                v=1. if b>a else -1.;lo,hi=min(a,b),max(a,b);k.poly([(so,a,y0),(so,b,y0),(so,b,hl),(so,a,hh)],mat,(1.,0,0));k.poly([(si,b,y0),(so,b,y0),(so,b,hl),(si,b,hl)],mat,(0,v,0));k.poly([(si,a,hh),(so,a,hh),(so,b,hl),(si,b,hl)],cap,(0,v,1.))
    def steps(k,s0,s1,t,h,n=3,tread=.3,landing=.9,y0=-1.,mat='concrete'):
        """landing at height h in front of the door (door wall at t, going to larger t), then n-1 lower steps"""
        for i in range(n): k.block(s0,s1,t,t+landing+tread*i,y0,h*(1-i/n) if i else h,mat,0,**(dict(solid=True) if i==0 else {}))
    def rail(k,pts,h=.85,mat='metal'):
        k.x.append(dict(k='tube',path=[k.P(s,t,z+h) for s,t,z in pts],r=.02,n=4,mat=mat,lod=2));k.x+=[dict(k='tube',path=[k.P(s,t,z-.1),k.P(s,t,z+h)],r=.018,n=4,mat=mat,lod=2) for s,t,z in pts]
    def dormer(k,sf,tc,half,h0,h1,plane,side=-1,over=.3,wall='boards',thick=.14):
        """small gable on a roof slope: front wall at s=sf, centre tc, foot h0, top h1; plane(h) -> s where the big roof has that height; side = -1 on the west (left) slope, 1 on the east"""
        k.poly([(sf,tc-half,h0),(sf,tc+half,h0),(sf,tc,h1-thick)],wall,(side,0,0));so=sf+side*over
        for v in(-1,1):
            e=(so,tc+v*(half+.1),h0-.02);r=(so,tc,h1);k.roof([([e,r,(plane(h1),tc,h1),(plane(h0),tc+v*(half+.1),h0-.02)],(0,v))],thick=thick);k.rake(e,r,(side,0),thick)
