"""Step 8b: what the years do to a street, as thin see-through pictures just above the asphalt: cracks, tar seals, broken spots, manholes, drains, tyre marks; stall lines in the parking lots.
-> build/west_lafayette/decals.kn5. Nothing here can be touched or driven over: it is only drawn."""
from common import *
import sys,pickle;sys.path.insert(0,'scripts')
from kn5write import KN5,Batch,dds
from gl import Surf
import edges as ED,skin as SK
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as GF,gaussian_filter1d as G1
from shapely.geometry import LineString,Point,Polygon,box
from shapely.ops import unary_union
from shapely.prepared import prep
from shapely import contains_xy,prepare
OUT='build/west_lafayette';S=Surf(np.load('data/surface.npy'));sh=pickle.load(open('data/shapes.pkl','rb'));road,area=sh['road'],sh['area'];inner=area.buffer(-2.);safe=road.buffer(-.05);prepare(safe);prepare(inner);decks={b[0] for b in sh['brs']}
K=KN5();B=Batch(120.);up=np.array([0,1.,0]);g3=lambda p,h:np.column_stack([p[:,0],h,-p[:,1]]);rng=np.random.default_rng(8)
def rgba_(c,a): im=SK.img(c).convert('RGBA');im.putalpha(Image.fromarray((np.clip(a,0,1)*255).astype('u1')));return im
rgba=lambda c,a:dds(rgba_(c,a))
def wob(n,s,r): a=G1(r.normal(size=n),s,mode='wrap');return (a-a.mean())/a.std()
def linepic(seed,seal,n=2048,h=256):
    """4 m x 0.5 m of one crack, repeating along its length: open (thin, branching), sealed with tar (1), or a straight pavement joint (2)"""
    r=np.random.default_rng(seed);x=np.arange(n);y=h/2+(wob(n,120,r)*h*.055+wob(n,16,r)*h*.022+wob(n,4,r)*h*.010)*(1 if seal<2 else .06);Y=np.arange(h)[:,None];a=np.zeros((h,n),'f4')
    if seal:
        w=((8.5+3.2*wob(n,40,r)+2.*wob(n,7,r)) if seal<2 else (6+1.2*wob(n,60,r)+1.*wob(n,8,r)))[None];d=np.abs(Y-y[None]);a=np.clip((w-d)/2.2+.5,0,1)*(.94 if seal<2 else .85);sm=np.clip(1-np.maximum(d-w,0)/9,0,1)**2*.28;a=np.maximum(a,sm);c=np.zeros((h,n,3),'f4')+np.array([29,29,31]);c*=(1+.12*SK.noise((h,n),2.,seed+5)+.10*SK.noise((h,n),24.,seed+6))[...,None]
        if seal==2: e=np.clip(SK.noise((h,n),6.,seed+8)-1.1,0,1)*np.clip(1-d/26,0,1);a=np.maximum(a,np.clip(e*2.2,0,.8))                     # broken edges
    else:
        w=np.clip(2.3+1.2*wob(n,60,r)+.6*wob(n,9,r),.6,6)[None];d=np.abs(Y-y[None]);a=np.maximum(a,np.clip((w-d)/1.2+.5,0,1)*.94);a=np.maximum(a,np.clip(1-d/16,0,1)**2*.26)
        for _ in range(11):                                                          # side branches
            i=int(r.integers(n));m=int(r.integers(60,300));s=r.choice([-1,1]);g=r.uniform(.25,1.1);q=(np.arange(m)*(1 if r.random()<.5 else -1)+i)%n;yy=y[i]+s*np.arange(m)*g+np.cumsum(r.normal(size=m))*.5
            for a0,b0,t in zip(q,yy,np.linspace(1,0,m)):
                j=int(b0)
                if 2<j<h-3: a[j,a0]=max(a[j,a0],.85*min(1,t*2));a[j+1,a0]=max(a[j+1,a0],.5*t)
        c=np.zeros((h,n,3),'f4')+np.array([30,29,28])
    f=np.clip(np.minimum(np.arange(h),np.arange(h)[::-1])/10,0,1)[:,None];return rgba_(c,a*f)
def stack(L): im=Image.new('RGBA',(L[0].width,sum(q.height for q in L)));y=0; [(im.paste(q,(0,sum(z.height for z in L[:i])))) for i,q in enumerate(L)];return dds(im)
def blob(n,s,seed,k=.22): v=SK.noise((n,n),s,seed);y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j];return np.clip((1.-np.hypot(x,y)*1.12+k*v)*4,0,1)
def alligator(n=1024):
    a=SK.cc('Asphalt021',n=n);L=a.mean(2);L=L/SK.wrapblur(L,60);c=np.array([72,72,73],'f4')*np.clip(1+(L-1)*2.3,.12,1.4)[...,None];return rgba(c,blob(n,60,3)*np.clip(1.25-L*.35,0,1))
def pothole(n=512):
    c=SK.cc('Gravel032',n=n).mean(2);c=c/c.mean();b=blob(n,40,5);e=GF((b>.5).astype('f4'),9);v=np.array([84,80,74],'f4')*c[...,None]*(1-.55*np.clip(1-np.abs(e-.5)*3,0,1))[...,None];return rgba(v,b)
def disc(n=512,kind='sewer'):
    """cast iron cover, 0.62 m, in its frame and a ring of patched asphalt"""
    y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j];d=np.hypot(x,y);k=n/1.36;g=((np.floor((x+2)*11)+np.floor((y+2)*11))%2);v=np.where(d<.56,62+20*g*(d<.47)-14*(np.abs(d-.50)<.018),44.);v=np.where((d>.56)&(d<.585),18,v);v=np.where((d>.585)&(d<.66),70,v);v=np.where(d>.66,50+6*SK.noise((n,n),3.,9),v)
    for q in(0,np.pi): v=np.where(np.hypot(x-.40*np.cos(q),y-.40*np.sin(q))<.035,16,v)
    v=v*(1+.08*SK.noise((n,n),7.,4));c=v[...,None]*np.array([1.04,.98,.92]);return rgba(c,np.clip((.97-d+.02*SK.noise((n,n),12.,6))/.03,0,1))
def grate(n=256):
    """storm drain at the curb, 0.9 x 0.5 m"""
    v=np.full((n//2,n),58.);v[8:-8,10:-10]=70
    for i in range(14): a=18+i*(n-36)//14;v[16:-16,a:a+9]=12;v[16:20,a:a+9]=26
    return rgba(v[...,None]*np.array([1.03,.98,.93])*(1+.06*SK.noise((n//2,n),4.,2))[...,None],np.ones((n//2,n)))
def skid(n=1024,h=64):
    r=np.random.default_rng(6);x=np.linspace(0,1,n);e=np.clip(np.minimum(x/.25,(1-x)/.06),0,1)[None];y=np.linspace(-1,1,h)[:,None];w=np.clip((.86-np.abs(y))*6,0,1);t=.62+.38*(np.sin(y*14)>-.2);return rgba(np.full((h,n,3),26.),e*w*t*.50*(1+.25*SK.noise((h,n),2.,3)))
def rim(n,m=14): e=np.minimum(np.arange(n),np.arange(n)[::-1]);return np.clip(np.minimum.outer(e,e)/m,0,1)
def oilpic(seed,n=512):
    """one place where cars dripped: a soft old stain, darker drops of every size, splashes round them"""
    r=np.random.default_rng(seed);y,x=np.mgrid[:n,:n];a=GF(blob(n,40,seed,.40)*np.clip(.55+.3*SK.noise((n,n),18.,seed+1),0,1),6)*.34
    for i in range(int(r.integers(7,16))):
        R_=n*.5*.62*np.sqrt(r.random())*(.5 if i<3 else 1);t=r.uniform(0,6.28);cx,cy=n/2+R_*np.cos(t),n/2+R_*np.sin(t);q=r.uniform(16,44) if i<3 else r.lognormal(1.9,.5);d=np.hypot(x-cx,y-cy)+q*.22*SK.noise((n,n),9.,seed*7+i);a=np.maximum(a,np.clip((q-d)/3.5+.5,0,1)*r.uniform(.45,.82))
    c=np.full((n,n,3),26.)*np.array([1.03,1.,.97]);return rgba_(c,a*rim(n))
def fanpic(seed,n=512):
    """dirt and rust washed round a drain or cover: grey brown, streaks running towards the middle"""
    y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j];d=np.hypot(x,y);t=np.arctan2(y,x);k=SK.noise((n,n),30.,seed);s=.5+.5*np.sin(t*9+seed)*np.sin(t*23+seed*3.);a=np.clip(1.02-d+.16*k,0,1)**1.2*(.48+.30*s*np.clip(d*2,0,1)+.12*SK.noise((n,n),5.,seed+2));c=np.array([54,47,38],'f4')*(1+.12*k)[...,None];return rgba_(c,np.clip(a,0,.72)*rim(n))
def patchpic(seed,tone,seal,n=512):
    """a square repair: its own finer asphalt, slightly rough outline, sealed or open joint round it"""
    a=SK.neutral(SK.cc('Asphalt025A',n=n),1.5,.06,.2);r=np.random.default_rng(seed);y,x=np.mgrid[:n,:n];ed=np.minimum(np.minimum(x,n-1-x)-(15+2.6*wob(n,45,r))[:,None]-.8*wob(n,5,r)[:,None],np.minimum(y,n-1-y)-(15+2.6*wob(n,45,r))[None]-.8*wob(n,5,r)[None]);v=np.array(tone,'f4')*a*(1+.07*SK.noise((n,n),50.,seed)+.04*SK.noise((n,n),8.,seed+1))[...,None];w=11 if seal else 5
    j=np.clip(1-np.abs(ed-w/2)/(w/2+1.5),0,1);j=np.clip(j*1.6,0,1);v=v*(1-j[...,None])+np.array([27,27,29],'f4')*j[...,None];return rgba_(v,np.clip(ed/2+.5,0,1)*(.93 if seal else .88))
def grid4(L):
    im=Image.new('RGBA',(2048,2048))
    for i,q in enumerate(L): im.paste(q,(i%4*512,i//4*512))
    return dds(im)
def lanepic(seed,n=2048,h=256):
    """12 m x 1 m of the stain between the wheels of a queue of cars"""
    r=np.random.default_rng(seed);Y=np.linspace(-1,1,h)[:,None];w=(.40+.10*wob(n,150,r)+.05*wob(n,30,r))[None];c=(.10*wob(n,200,r))[None];b=np.clip(1-np.abs(Y-c)/w,0,1)**.8*np.clip(.52+.25*SK.noise((h,n),22.,seed)+.16*SK.noise((h,n),5.,seed+1),0,1)*.36;y,x=np.mgrid[:h,:n]
    for i in range(110): q=r.lognormal(1.25,.6);cx=r.uniform(0,n);cy=h/2+r.normal()*h*.15;X=(np.abs(np.arange(n)-cx));X=np.minimum(X,n-X);k=np.nonzero(X<q+4)[0];d=np.hypot(X[k][None],np.arange(h)[:,None]-cy);b[:,k]=np.maximum(b[:,k],np.clip((q-d)/3+.5,0,1)*r.uniform(.25,.55))
    f=np.clip(np.minimum(np.arange(h),np.arange(h)[::-1])/14,0,1)[:,None];return rgba_(np.full((h,n,3),32.),b*f)
def gritpic(seed,n=2048,h=256):
    """12 m x 1 m of grit, sand and bits of leaf along a curb; the curb side is the top"""
    r=np.random.default_rng(seed);t=np.linspace(0,1,h)[:,None];reach=(.42+.16*wob(n,120,r)+.07*wob(n,25,r))[None];b=np.clip(1-t/np.clip(reach,.1,.9),0,1);g=SK.noise((h,n),1.4,seed);a=np.clip(b*.95+.30*g*(b>0)*b**.4-.05+.18*SK.noise((h,n),14.,seed+1)*b,0,1)*.70;c=np.array([88,77,60],'f4')*(1+.22*g+.10*SK.noise((h,n),12.,seed+4))[...,None]
    for i in range(420):
        cx,cy=int(r.integers(n)),int(abs(r.normal())*h*.30)+4
        if cy>h-8: continue
        L_,W_=r.uniform(3,9),r.uniform(1.5,3.5);yy,xx=np.mgrid[-9:10,-9:10];u=r.uniform(0,3.14);k=((xx*np.cos(u)+yy*np.sin(u))/L_)**2+((yy*np.cos(u)-xx*np.sin(u))/W_)**2<1;Y_,X_=cy+yy[k],(cx+xx[k])%n;m=(Y_>=0)&(Y_<h);c[Y_[m],X_[m]]=np.array([(104,84,52),(76,60,40),(120,102,70),(66,68,44)][int(r.integers(4))])*r.uniform(.8,1.1);a[Y_[m],X_[m]]=np.maximum(a[Y_[m],X_[m]],.85)
    a*=np.clip(np.arange(h)[::-1]/20,0,1)[:,None]*np.clip(np.arange(h)/3,0,1)[:,None];return rgba_(c,a)
AL=dict(shader='ksPerPixelAlpha',blend=1,depth=1,ksAmbient=.40,ksDiffuse=.40,ksSpecular=.04);M={}
SPOTS=[oilpic(11),oilpic(12),oilpic(13),oilpic(14),fanpic(3),fanpic(5),fanpic(8),oilpic(15),patchpic(1,(58,58,60),1),patchpic(2,(70,70,71),1),patchpic(3,(50,51,54),0),patchpic(4,(112,111,107),0),patchpic(5,(64,64,66),0),patchpic(6,(80,80,79),1),patchpic(7,(54,55,57),1),patchpic(8,(98,98,96),0)]
for nm,t,kw in (('spots',grid4(SPOTS),{}),('strips',stack([lanepic(1),lanepic(2),gritpic(3),gritpic(4)]),{}),('crack1',stack([linepic(1,0),linepic(2,0),linepic(5,0),linepic(7,2)]),{}),('tar1',stack([linepic(3,1),linepic(4,1),linepic(6,1),linepic(9,1)]),dict(ksSpecular=.12,ksSpecularEXP=25.)),('alligator',alligator(),{}),('pothole',pothole(),{}),('manhole',disc(),dict(ksSpecular=.12)),('drain',grate(),{}),('skid',skid(),{})): K.texture(f'dc_{nm}.dds',t);M[nm]=K.material('dc_'+nm,f'dc_{nm}.dds',**{**AL,**kw})
K.texture('stall.dds',SK.paintwide((206,206,198),seed=21));M['stall']=K.material('stall','stall.dds',shader='ksPerPixelAT',at=1,ksAlphaRef=.5,ksAmbient=.40,ksDiffuse=.40)
cnt={}
def ok(p,reg=safe): return contains_xy(reg,p[:,0],p[:,1]).all()
BASE=.006  # added to every lift below: keeps the stacking order, lifts every decal at least 1.1 cm (depth flicker), still under the road paint (08_streets lifts paint .020)
R4=lambda r:(r/4,(r+1)/4)                                              # one of four rows of a picture
import roadlook as RL
def line(m,p,wid,u0=0.,tile=4.,lift=.007,reg=safe,vs=(0,1),taper=0.,step=.5,zf=None):
    """picture strip along a path, wid metres wide; taper = metres over which it narrows to a point at both ends; zf = own height function (bridges)"""
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    if d[-1]<.4: return
    q=np.linspace(0,d[-1],max(2,int(np.ceil(d[-1]/step))+1));p=np.column_stack([np.interp(q,d,p[:,k]) for k in(0,1)]);f=np.gradient(p,axis=0);f/=np.linalg.norm(f,axis=1)[:,None]+1e-9;n=np.column_stack([-f[:,1],f[:,0]]);hw=np.full(len(q),wid/2.)
    if taper: hw=hw*np.clip(np.minimum(q,d[-1]-q)/taper+.04,.04,1)
    a,b=p+n*hw[:,None],p-n*hw[:,None]
    if reg is not None and not ok(p,reg): return
    if zf: z=zf(p);za=zb=z
    else: z,za,zb=S(p),S(a),S(b)
    if not(np.isfinite(z).all() and np.isfinite(za).all() and np.isfinite(zb).all()) or np.abs(za-zb).max()>.25: return
    lift+=BASE;za,zb=np.maximum(za,z-.01)+lift,np.maximum(zb,z-.01)+lift;n_=len(q);V=np.vstack([g3(a,za),g3(b,zb)]);i=np.arange(n_-1);T=np.vstack([np.column_stack([i,i+n_,i+n_+1]),np.column_stack([i,i+n_+1,i+1])]);vc,vd=(vs[0]+vs[1])/2,(vs[0]-vs[1])/2;k=hw/(wid/2.)
    B.add(M[m],V,np.tile(up,(2*n_,1)),np.vstack([np.column_stack([u0+q/tile,vc+vd*k*s_]) for s_ in(1,-1)]),T);cnt[m]=cnt.get(m,0)+1
def quad(m,c,f,hx,hy,lift=.006,reg=safe,nx=1,zf=None):
    """flat picture: f = direction its length points in"""
    f=np.array(f,float)/np.linalg.norm(f);r=np.array([f[1],-f[0]]);line(m,np.array([c-f*hx,c+f*hx]),2*hy,0.,2*hx,lift,reg,zf=zf)
def spot(i,c,f,hx,hy,lift=.0055,reg=safe,zf=None):
    """one of the 16 pictures on the spots sheet"""
    f=np.array(f,float)/np.linalg.norm(f);line('spots',np.array([c-f*hx,c+f*hx]),2*hy,(i%4)/4,8*hx,lift,reg,R4(i//4),zf=zf)
OIL,FAN,PATCH=(0,1,2,3,7),(4,5,6),(8,9,10,11,12,13,14,15)
def crack(p,r,tar,**k): line('tar1' if tar else 'crack1',p,.5,r.random(),vs=R4(int(r.integers(4 if tar else 3))),**k)
deep=road.buffer(-1.3);prepare(deep)
def atcurb(p): return contains_xy(deep,p[:,0],p[:,1]).mean()<.2                     # where two halves of a divided road touch there is no curb
def grit(P,N,o,left,r,wd,**k):
    """a run of grit along the curb line at offset o"""
    e=R4(2+int(r.integers(2)))
    if not atcurb(P+N*np.asarray(o)[:,None]): return
    line('strips',P+N*(o+(-1 if left else 1)*(wd/2-.03))[:,None],wd,r.random(),12.,.0052,vs=e if left else e[::-1],taper=2.5,step=1.,**k)
seen=[];I=RL.info()
for w in ways():
    if not ED.has(w['id']) or w['id'] in decks or w['tags'].get('bridge')=='yes' or w['id'] not in I: continue
    l=LineString(w['g'])
    if l.length<8 or not l.intersects(inner): continue
    q_=I[w['id']];r=np.random.default_rng(w['id']%2**32);age=.12+.78*q_['wear'];conc=q_['conc'];sealed=r.random()<.6
    at=lambda s:(lambda P,N,e:(P[0],N[0],float(e[0][0]),float(e[1][0])))(*ED.along(w['g'],np.array([s])),ED.lr(w['id'],np.array([s])))
    run=lambda s0,s1,st=1.5:(lambda q:(*ED.along(w['g'],q),*ED.lr(w['id'],q)))(np.linspace(s0,s1,max(3,int((s1-s0)/st)+1)))
    if conc:                                                                         # concrete: straight joints every 4.6 m and between the lanes, some sealed, a few broken slabs
        nj=max(q_['nl'],round(q_['w']/3.6))
        for s in np.arange(1.,l.length-.5,4.6): c,n,a,b=at(s);x=r.random();line('tar1' if x<.45 else 'crack1',np.array([c+n*(b+.5),c+n*(a-.5)]),.5,r.random(),vs=R4(int(r.integers(4)) if x<.12 else 3),step=1.2)
        for j in range(1,nj):
            for s in np.arange(1.,l.length-5,18.4): P,N,a,b=run(s,min(s+18.4,l.length-.5));line('crack1',P+N*(b+(a-b)*j/nj)[:,None],.5,r.random(),vs=R4(3),step=1.5)
    s=r.uniform(2,8)
    while s<l.length-2:                                                              # cracks across the street, a Midwestern winter's work
        c,n,a,b=at(s);d=np.array([n[1],-n[0]]);k=12;t=np.linspace(b+.5,a-.5,k) if r.random()<.6 else np.linspace(*((b+.5,(a+b)/2+r.uniform(-.4,.4)) if r.random()<.5 else ((a+b)/2,a-.5)),k);off=np.cumsum(r.normal(size=k))*.16+r.normal()*.5;p=c+n*t[:,None]+d*(off-off.mean())[:,None];crack(p,r,sealed and r.random()<.8);s+=(r.exponential(1)*(19-16*age)+3.)*(4 if conc else 1)
    s=0.
    while s<l.length-6 and not conc:                                                 # along the seams between lanes and in the wheel tracks
        ln=r.uniform(6,30);e=min(s+ln,l.length-1)
        if r.random()<.25+.6*age:
            P,N,a,b=run(s+.5,e,2.);cl=RL.lanes(q_,a,b);x=r.random();o=(a+b)/2 if x<.45 else cl[int(r.integers(len(cl)))][0]+r.choice([-.82,.82]) if x<.8 else (a+b)/2+r.uniform(-.35,.35)*float((a-b).mean());crack(P+N*(o+G1(r.normal(size=len(P)),1.5)*(.06 if x<.45 else .16))[:,None],r,sealed and r.random()<.75,step=.8)
        s=e+r.uniform(0,18)
    pick=lambda a,b:RL.lanes(q_,np.array([a]),np.array([b]))
    if not conc:
        for _ in range(r.poisson(l.length/110*age)): c,n,a,b=at(r.uniform(2,l.length-2));cl=pick(a,b);o=float(cl[int(r.integers(len(cl)))][0][0])+r.choice([-.85,.85]);quad('alligator',c+n*o,(n[1],-n[0]),r.uniform(.9,2.4),r.uniform(.45,.85),.005)
        for _ in range(r.poisson(l.length/420*age)): c,n,a,b=at(r.uniform(2,l.length-2));quad('pothole',c+n*r.uniform(b+.9,max(a-.9,b+1.)),(n[1],-n[0]),r.uniform(.22,.5),r.uniform(.18,.35),.0065)
    for _ in range(r.poisson(l.length/(32+45*(1-age))*(.4 if conc else 1))):         # utility cuts and patches
        c,n,a,b=at(r.uniform(3,max(l.length-3,3.1)));f=np.array([n[1],-n[0]]);x=r.random()
        if x<.35: hx,hy=r.uniform(.45,.8),r.uniform(.6,1.5)
        elif x<.8: hx,hy=r.uniform(.7,1.7),r.uniform(.5,1.1)
        else: hx,hy=r.uniform(1.8,3.2),r.uniform(.45,.75)
        if a-b>2*hy+1.4: spot(PATCH[int(r.integers(8))] if age>.4 else PATCH[int(r.choice([0,2,4,6]))],c+n*r.uniform(b+.6+hy,a-.6-hy),f,hx,hy,.0048)
    s=r.uniform(10,50)
    while s<l.length-4:
        c,n,a,b=at(s);q=c+n*((a+b)/2+r.choice([-1,1])*r.uniform(.6,1.9))
        if all(np.hypot(*(q-z))>22 for z in seen): spot(PATCH[int(r.choice([1,5,7]))] if r.random()<.3 else FAN[int(r.integers(3))],q,(n[1],-n[0]),*((r.uniform(.72,.95),)*2),.0049);quad('manhole',q,(n[1],-n[0]),.46,.46,.0085);seen.append(q)
        s+=r.uniform(55,120)
    s=r.uniform(8,20)
    while s<l.length-4:
        c,n,a,b=at(s)
        for sd,o in((-1,a-.27),(1,b+.27)):
            if not atcurb((c+n*o)[None]): continue
            spot(FAN[int(r.integers(3))],c+n*(o+sd*.35),(n[1],-n[0]),r.uniform(1.1,1.9),.72,.005,road);quad('drain',c+n*o,(n[1],-n[0]),.45,.23,.0095,road)
        s+=r.uniform(60,110)
    zs=np.array(q_['stop'])
    for j,(co,d) in enumerate(RL.lanes(q_,*(np.array([v]) for v in ED.lr(w['id'],np.array([l.length/2]))))):          # oil where cars wait, a strip up to every stop line
        for z in zs:
            s0,s1=sorted((z-d*r.uniform(7,9.5),z-d*r.uniform(20,36)))
            if s0<.5 or s1>l.length-.5 or s1-s0<6: continue
            P,N,a,b=run(s0,s1);o=RL.lanes(q_,a,b)[j][0];line('strips',P+N*(o+r.normal()*.1)[:,None],1.25,r.random(),12.,.0053,vs=R4(int(r.integers(2))),taper=5.,step=1.)
            for _ in range(int(r.integers(1,4))): c,n,a1,b1=at(z-d*r.uniform(8,18));spot(OIL[int(r.integers(5))],c+n*(float(o.mean())+r.normal()*.15),(n[1],-n[0]),*((r.uniform(.35,.75),)*2))
    for _ in range(r.poisson(l.length/32)): c,n,a,b=at(r.uniform(2,l.length-2));cl=pick(a,b);spot(OIL[int(r.integers(5))],c+n*(float(cl[int(r.integers(len(cl)))][0][0])+r.normal()*.2),(n[1],-n[0]),*((r.uniform(.25,.65),)*2))
    if q_['rank']<=3 and q_['w']>7:                                                  # parked cars drip near the curb
        for _ in range(r.poisson(l.length/22)): c,n,a,b=at(r.uniform(2,l.length-2));spot(OIL[int(r.integers(5))],c+n*(r.choice([a-1.35,b+1.35])+r.normal()*.15),(n[1],-n[0]),*((r.uniform(.25,.6),)*2))
    for left in(True,False):                                                         # grit and leaves along the gutter
        s=r.uniform(0,10)
        while s<l.length-6:
            e=min(s+r.uniform(9,42),l.length-.5);P,N,a,b=run(s+.5,e);grit(P,N,(a-.40) if left else (b+.40),left,r,r.uniform(.55,1.15));s=e+r.uniform(1,14)
    for _ in range(r.poisson(l.length/260)):
        s0=r.uniform(4,max(l.length-14,5));ln=min(r.uniform(5,11),l.length-s0-1)
        if ln<4: continue
        q=np.linspace(s0,s0+ln,8);P,N=ED.along(w['g'],q);a,b=ED.lr(w['id'],q);sd=r.choice([-1,1]);o=(a+b)/2+sd*min(float((a-b).mean())/4,1.9)+np.linspace(0,r.normal()*.35,8)
        for k in(-.78,.78): line('skid',(P+N*(o+k)[:,None])[::int(sd)],.22,0.,ln,.0075)
print('streets',cnt,flush=True)
# ---- bridges: expansion joints, cracks, stains and grit on the decks
for bid,d,c,nl,tot,pr,ti,H in sh['brs']:
    dl=LineString(c);r=np.random.default_rng(bid%2**32);d=np.asarray(d,float);c=np.asarray(c,float);nl=np.asarray(nl,float);zf=lambda p,dl=dl,d=d,pr=pr:np.interp([dl.project(Point(*v)) for v in p],d,pr)
    at=lambda s:tuple(np.array([np.interp(s,d,v[:,k]) for k in(0,1)]) for v in(c,nl));E_=H-.45;kw=dict(reg=None,zf=zf,lift=.009);n_l=2 if 2*E_<9.6 else int(round(2*E_/3.7))
    for s in np.r_[.8,np.arange(18,d[-1]-9,18.),d[-1]-.8]: p,n=at(s);line('tar1',np.array([p-n*E_,p+n*E_]),.5,r.random(),vs=R4(3),step=1.2,**kw)
    s=6.
    while s<d[-1]-4: p,n=at(s);f=np.array([n[1],-n[0]]);t=np.linspace(-E_,E_*r.uniform(-.2,1),10);crack(p+n*t[:,None]+f*(np.cumsum(r.normal(size=10))*.12)[:,None],r,r.random()<.4,**kw);s+=r.uniform(7,26)
    for j in range(1,n_l):
        q=np.linspace(1,d[-1]-1,max(3,int(d[-1]/2)));P,N=(np.column_stack([np.interp(q,d,v[:,k]) for k in(0,1)]) for v in(c,nl));line('crack1',P+N*(-E_+2*E_*j/n_l),.5,r.random(),vs=R4(3),step=1.5,**kw)
    for j in range(n_l):                                                             # darker track of drips along every lane
        s=r.uniform(1,6)
        while s<d[-1]-8: e=min(s+r.uniform(20,45),d[-1]-1);q=np.linspace(s,e,max(3,int((e-s)/2)));P,N=(np.column_stack([np.interp(q,d,v[:,k]) for k in(0,1)]) for v in(c,nl));line('strips',P+N*(-E_+2*E_*(j+.5)/n_l),1.2,r.random(),12.,.0092,None,R4(int(r.integers(2))),6.,1.,zf);s=e+r.uniform(-4,3)
    for _ in range(int(d[-1]/14)): p,n=at(r.uniform(2,d[-1]-2));j=r.integers(n_l);spot(OIL[int(r.integers(5))],p+n*(-E_+2*E_*(j+.5)/n_l+r.normal()*.2),(n[1],-n[0]),*((r.uniform(.3,.7),)*2),lift=.009,reg=None,zf=zf)
    for left in(True,False):
        s=1.
        while s<d[-1]-6: e=min(s+r.uniform(12,45),d[-1]-1);q=np.linspace(s,e,max(3,int((e-s)/2)));P,N=(np.column_stack([np.interp(q,d,v[:,k]) for k in(0,1)]) for v in(c,nl));v_=R4(2+int(r.integers(2)));w_=r.uniform(.6,1.1);line('strips',P+N*((E_-w_/2) if left else (-E_+w_/2)),w_,r.random(),12.,.009,None,v_ if left else v_[::-1],2.5,1.,zf);s=e+r.uniform(2,12)
print('bridges',len(sh['brs']),cnt,flush=True)
# ---- stall lines in the mapped parking lots, on both sides of every aisle
import ground as GR
E=GR.osm();lots=[];ais=[]
for x in E:
    t=x.get('tags',{})
    if x['type']!='way' or len(x.get('geometry',[]))<2: continue
    if t.get('highway')=='service' and t.get('service') not in('driveway','alley','drive-through'): (lots if t.get('service')=='parking_aisle' else ais).append(LineString(ll([(p['lat'],p['lon']) for p in x['geometry']])))
bl=unary_union([g.buffer(.4) for g in pickle.load(open('data/houses.pkl','rb'))['polys']]);tr=np.array(pickle.load(open('data/trunks.pkl','rb')));ns=0;no_=0;pav=__import__('pave')
PA=np.load('data/pave_at.npy');free=inner.difference(bl).difference(road.buffer(1.));prepare(free);used=unary_union([a.buffer(2.7) for a in lots+ais if a.intersects(inner)]);prepare(used);from shapely.strtree import STRtree as T_
def paved(st): x0,y0,x1,y1=st.bounds;e,n=np.meshgrid(np.linspace(x0,x1,7),np.linspace(y0,y1,7));k=contains_xy(st,e.ravel(),n.ravel());return k.any() and (PA[np.clip(((n.ravel()[k]-Y0)*2).astype(int),0,PA.shape[0]-1),np.clip(((e.ravel()[k]-X0)*2).astype(int),0,PA.shape[1]-1)]>.45).mean()>.93
if 1:
    boxes=[]
    for a in sorted([a for a in lots if a.intersects(inner)],key=lambda a:-a.length):
        for g in getattr(a.intersection(inner),'geoms',[a.intersection(inner)]):
            if g.geom_type!='LineString' or g.length<6: continue
            for sd in(1,-1):
                run=[]
                for s in np.arange(1.2,g.length-1.,2.6):
                    p0=np.array(g.interpolate(max(s-.5,0)).coords[0]);p1=np.array(g.interpolate(min(s+.5,g.length)).coords[0]);f=(p1-p0)/(np.linalg.norm(p1-p0)+1e-9);n=np.array([-f[1],f[0]])*sd;c=(p0+p1)/2;u,v=c+n*3.1,c+n*8.1;st=Polygon([u-f*1.25,u+f*1.25,v+f*1.25,v-f*1.25]);mid=c+n*5.6
                    good=free.contains(st) and not used.intersects(st) and not any(st.intersects(z) for z in boxes) and (len(tr)==0 or np.hypot(*(tr[:,:2]-mid).T).min()>2.2) and paved(st);run.append((good,u,v,f,st))
                for i,(good,u,v,f,st) in enumerate(run):
                    if not good: continue
                    boxes.append(st)
                    for e in((-1.3,1.3) if i==0 or not run[i-1][0] else (1.3,)): y_=rng.random();line('stall',np.array([u+f*e,v+f*e]),.10,rng.random(),8.,.012,inner,(y_,y_+.0125));ns+=1
                    if rng.random()<.62: g_=v-u;g_=g_/np.linalg.norm(g_);spot(OIL[int(rng.integers(5))],u+g_*rng.uniform(1.1,3.6)+f*rng.normal()*.2,g_,*((rng.uniform(.28,.7),)*2),reg=inner);no_+=1
# ---- bays painted along the curbs (angled on Waldron Street and Oval Drive, ticks where you park in line), read off the 2023 photo
nb=0
for q in json.load(open('scripts/bays.json')):
    q=np.array(q)
    q=LineString(q).intersection(road.buffer(-.08)) if len(q)>1 else None;q=np.array(q.coords) if q is not None and q.geom_type=='LineString' and q.length>.35 else None
    if q is not None: y_=rng.random();line('stall',q,.10,rng.random(),8.,.012,inner,(y_,y_+.0125));nb+=1
# ---- lots, aisles and alleys: cracks along and across the way they were paved, patches, potholes, drips
frp=lambda p:contains_xy(free,p[:,0],p[:,1]).all() and (PA[np.clip(((p[:,1]-Y0)*2).astype(int),0,PA.shape[0]-1),np.clip(((p[:,0]-X0)*2).astype(int),0,PA.shape[1]-1)]>.6).all()
nl_=0
for q,(g0,hw_) in enumerate([(a,7.5) for a in lots]+[(a,2.3) for a in ais]):
    if not g0.intersects(inner): continue
    for g in getattr(g0.intersection(inner),'geoms',[g0.intersection(inner)]):
        if g.geom_type!='LineString' or g.length<8: continue
        r=np.random.default_rng(7000+q);tar=r.random()<.5;A=lambda s:(lambda a,b:(a,(b-a)/(np.linalg.norm(b-a)+1e-9)))(np.array(g.interpolate(min(max(s-.5,0),g.length-1)).coords[0]),np.array(g.interpolate(min(max(s+.5,1),g.length)).coords[0]))
        for _ in range(r.poisson(g.length/(2.6 if hw_>5 else 5.))):
            c_,f=A(r.uniform(1,g.length-1));n=np.array([-f[1],f[0]]);o=r.uniform(-hw_,hw_);al_=r.random()<.45;L_=r.uniform(4,14) if hw_>5 or al_ else 2*hw_;k=np.linspace(-L_/2,L_/2,9);w_=np.cumsum(r.normal(size=9))*.13;w_-=w_.mean();p=c_+n*(o if al_ or hw_>5 else 0)+((f if al_ else n)*k[:,None]+(n if al_ else f)*w_[:,None])
            if frp(p): crack(p,r,tar and r.random()<.7,reg=None,step=.8);nl_+=1
        for _ in range(r.poisson(g.length/(13. if hw_>5 else 18.))):
            c_,f=A(r.uniform(1,g.length-1));n=np.array([-f[1],f[0]]);c_=c_+n*r.uniform(-hw_,hw_);x=r.random();hx,hy=r.uniform(.6,2.4),r.uniform(.5,1.3)
            if frp(np.array([c_+f*i*hx+n*j*hy for i in(-1,1) for j in(-1,1)])): (spot(PATCH[int(r.integers(8))],c_,f,hx,hy,.0048,None) if x<.5 else quad('alligator',c_,f,hx,hy,.005,None) if x<.85 else quad('pothole',c_,f,.35,.28,.0065,None));nl_+=1
        for _ in range(r.poisson(g.length/9.)):
            c_,f=A(r.uniform(1,g.length-1));n=np.array([-f[1],f[0]]);c_=c_+n*r.normal()*.5
            if frp(np.array([c_])): spot(OIL[int(r.integers(5))],c_,f,*((r.uniform(.25,.6),)*2),reg=None);nl_+=1
print('stall oil',no_,'lot and alley details',nl_)
print('street parking lines',nb)
print('aisles',len(lots),'stall lines',ns,cnt);n=B.write(K,'decal',near=0.,far=170.,shadow=False);K.save(f'{OUT}/decals.kn5','decals');print('decals.kn5 %.1f MB'%(os.path.getsize(f'{OUT}/decals.kn5')/2**20),n,'triangles',len(K.nodes),'meshes')
