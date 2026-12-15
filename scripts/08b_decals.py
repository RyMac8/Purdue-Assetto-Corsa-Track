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
def rgba(c,a): im=SK.img(c).convert('RGBA');im.putalpha(Image.fromarray((np.clip(a,0,1)*255).astype('u1')));return dds(im)
def wob(n,s,r): a=G1(r.normal(size=n),s,mode='wrap');return (a-a.mean())/a.std()
def linepic(seed,seal,n=2048,h=256):
    """4 m x 0.5 m of one crack, repeating along its length: open (thin, branching) or sealed with tar"""
    r=np.random.default_rng(seed);x=np.arange(n);y=h/2+wob(n,90,r)*h*.10+wob(n,16,r)*h*.030+wob(n,4,r)*h*.010;Y=np.arange(h)[:,None];a=np.zeros((h,n),'f4')
    if seal:
        w=(13+3.5*wob(n,40,r)+2*wob(n,7,r))[None];d=np.abs(Y-y[None]);a=np.clip((w-d)/2.2+.5,0,1)*.93;c=np.zeros((h,n,3),'f4')+np.array([31,31,33]);c*=(1+.10*SK.noise((h,n),3.,seed+5)+.08*SK.noise((h,n),24.,seed+6))[...,None]
    else:
        w=np.clip(2.1+1.1*wob(n,60,r)+.5*wob(n,9,r),.5,5)[None];d=np.abs(Y-y[None]);a=np.maximum(a,np.clip((w-d)/1.3+.5,0,1)*.92);a=np.maximum(a,np.clip(1-d/14,0,1)**2*.22)
        for _ in range(9):                                                           # side branches
            i=int(r.integers(n));m=int(r.integers(60,260));s=r.choice([-1,1]);g=r.uniform(.25,1.1);q=(np.arange(m)*(1 if r.random()<.5 else -1)+i)%n;yy=y[i]+s*np.arange(m)*g+np.cumsum(r.normal(size=m))*.5
            for a0,b0,t in zip(q,yy,np.linspace(1,0,m)):
                j=int(b0)
                if 2<j<h-3: a[j,a0]=max(a[j,a0],.85*min(1,t*2));a[j+1,a0]=max(a[j+1,a0],.5*t)
        c=np.zeros((h,n,3),'f4')+np.array([30,29,28])
    f=np.clip(np.minimum(np.arange(h),np.arange(h)[::-1])/10,0,1)[:,None];return rgba(c,a*f)
def blob(n,s,seed): v=SK.noise((n,n),s,seed);y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j];return np.clip((1.-np.hypot(x,y)*1.12+.22*v)*4,0,1)
def alligator(n=1024):
    a=SK.cc('Asphalt021',n=n);L=a.mean(2);L=L/SK.wrapblur(L,60);c=np.array([78,78,79],'f4')*np.clip(1+(L-1)*2.,.15,1.4)[...,None];return rgba(c,blob(n,60,3)*np.clip(1.25-L*.35,0,1))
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
def oil(n=256): b=blob(n,22,11);return rgba(np.full((n,n,3),30.),GF(b,5)*.45)
AL=dict(shader='ksPerPixelAlpha',blend=1,depth=1,ksAmbient=.40,ksDiffuse=.40,ksSpecular=.04);M={}
for nm,t,kw in(('crack1',linepic(1,0),{}),('crack2',linepic(2,0),{}),('tar1',linepic(3,1),dict(ksSpecular=.12,ksSpecularEXP=25.)),('tar2',linepic(4,1),dict(ksSpecular=.12,ksSpecularEXP=25.)),('alligator',alligator(),{}),('pothole',pothole(),{}),('manhole',disc(),dict(ksSpecular=.12)),('drain',grate(),{}),('skid',skid(),{}),('oilspot',oil(),{})): K.texture(f'dc_{nm}.dds',t);M[nm]=K.material('dc_'+nm,f'dc_{nm}.dds',**{**AL,**kw})
K.texture('stall.dds',SK.paintmark((206,206,198),seed=21));M['stall']=K.material('stall','stall.dds',shader='ksPerPixelAT',at=1,ksAlphaRef=.5,ksAmbient=.40,ksDiffuse=.40);cnt={}
def ok(p,reg=safe): return contains_xy(reg,p[:,0],p[:,1]).all()
BASE=.006  # added to every lift below: keeps the stacking order, lifts every decal at least 1.1 cm (depth flicker), still under the road paint (08_streets lifts paint .020)
def line(m,p,wid,u0=0.,tile=4.,lift=.007,reg=safe,vs=(0,1)):
    """picture strip along a path, wid metres wide"""
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    if d[-1]<.4: return
    q=np.linspace(0,d[-1],max(2,int(np.ceil(d[-1]/.5))+1));p=np.column_stack([np.interp(q,d,p[:,k]) for k in(0,1)]);f=np.gradient(p,axis=0);f/=np.linalg.norm(f,axis=1)[:,None]+1e-9;n=np.column_stack([-f[:,1],f[:,0]]);a,b=p+n*wid/2,p-n*wid/2
    if not ok(p,reg): return
    z,za,zb=S(p),S(a),S(b)
    if not(np.isfinite(z).all() and np.isfinite(za).all() and np.isfinite(zb).all()) or np.abs(za-zb).max()>.25: return
    lift+=BASE;za,zb=np.maximum(za,z-.01)+lift,np.maximum(zb,z-.01)+lift;n_=len(q);V=np.vstack([g3(a,za),g3(b,zb)]);i=np.arange(n_-1);T=np.vstack([np.column_stack([i,i+n_,i+n_+1]),np.column_stack([i,i+n_+1,i+1])]);B.add(M[m],V,np.tile(up,(2*n_,1)),np.vstack([np.column_stack([u0+q/tile,np.full(n_,v)]) for v in vs]),T);cnt[m]=cnt.get(m,0)+1
def quad(m,c,f,hx,hy,lift=.006,reg=safe,nx=1):
    """flat picture: f = direction its length points in"""
    f=np.array(f,float)/np.linalg.norm(f);r=np.array([f[1],-f[0]]);line(m,np.array([c-f*hx,c+f*hx]),2*hy,0.,2*hx,lift,reg)
seen=[]
for w in ways():
    if not ED.has(w['id']) or w['id'] in decks or w['tags'].get('bridge')=='yes': continue
    l=LineString(w['g'])
    if l.length<8 or not l.intersects(inner): continue
    r=np.random.default_rng(w['id']%2**32);hw=w['tags'].get('highway','');age=float(np.clip(r.normal(.55 if hw in('residential','unclassified','tertiary') else .30,.2),.05,.95));sealed=r.random()<.55
    at=lambda s:(lambda P,N,e:(P[0],N[0],float(e[0][0]),float(e[1][0])))(*ED.along(w['g'],np.array([s])),ED.lr(w['id'],np.array([s])))
    s=r.uniform(2,8)
    while s<l.length-2:                                                              # cracks across the street, a Midwestern winter's work
        c,n,a,b=at(s);d=np.array([n[1],-n[0]]);k=12;t=np.linspace(b+.5,a-.5,k) if r.random()<.6 else np.linspace(*((b+.5,(a+b)/2+r.uniform(-.4,.4)) if r.random()<.5 else ((a+b)/2,a-.5)),k);off=np.cumsum(r.normal(size=k))*.16+r.normal()*.5;p=c+n*t[:,None]+d*(off-off.mean())[:,None];line(('tar' if sealed and r.random()<.85 else 'crack')+str(r.integers(1,3)),p,.5,r.random());s+=r.exponential(1)*(26-20*age)+4
    s=0.
    while s<l.length-6:                                                              # along the seams between lanes and in the wheel tracks
        ln=r.uniform(5,26);e=min(s+ln,l.length-1)
        if r.random()<.18+.5*age:
            q=np.linspace(s+.5,e,max(3,int(ln/2)));P,N=ED.along(w['g'],q);a,b=ED.lr(w['id'],q);o=(a+b)/2+r.choice([0.,0.,r.uniform(-.3,.3)*float((a-b).mean())])+G1(r.normal(size=len(q)),1.2)*.22;line(('tar' if sealed and r.random()<.8 else 'crack')+str(r.integers(1,3)),P+N*o[:,None],.5,r.random())
        s=e+r.uniform(0,22)
    for _ in range(r.poisson(l.length/170*age)): c,n,a,b=at(r.uniform(2,l.length-2));f=np.array([n[1],-n[0]]);quad('alligator',c+n*r.uniform(b+1.2,max(a-1.2,b+1.3)),f,r.uniform(.8,1.9),r.uniform(.6,1.1),.005)
    for _ in range(r.poisson(l.length/420*age)): c,n,a,b=at(r.uniform(2,l.length-2));quad('pothole',c+n*r.uniform(b+.9,max(a-.9,b+1.)),(n[1],-n[0]),r.uniform(.22,.5),r.uniform(.18,.35),.0065)
    s=r.uniform(10,50)
    while s<l.length-4:
        c,n,a,b=at(s);q=c+n*((a+b)/2+r.choice([-1,1])*r.uniform(.6,1.9))
        if all(np.hypot(*(q-z))>22 for z in seen): quad('manhole',q,(n[1],-n[0]),.46,.46,.0085);seen.append(q)
        s+=r.uniform(55,120)
    s=r.uniform(8,20)
    while s<l.length-4:
        c,n,a,b=at(s)
        for o in((a-.27),(b+.27)): quad('drain',c+n*o,(n[1],-n[0]),.45,.23,.0095,road)
        s+=r.uniform(60,110)
    for _ in range(r.poisson(l.length/60)): c,n,a,b=at(r.uniform(2,l.length-2));quad('oilspot',c+n*((a+b)/2+r.choice([-1,1])*min((a-b)/4,1.9)+r.normal()*.2),(n[1],-n[0]),r.uniform(.15,.5),r.uniform(.12,.3),.0055)
    for _ in range(r.poisson(l.length/260)):
        s0=r.uniform(4,max(l.length-14,5));ln=min(r.uniform(5,11),l.length-s0-1)
        if ln<4: continue
        q=np.linspace(s0,s0+ln,8);P,N=ED.along(w['g'],q);a,b=ED.lr(w['id'],q);sd=r.choice([-1,1]);o=(a+b)/2+sd*min(float((a-b).mean())/4,1.9)+np.linspace(0,r.normal()*.35,8)
        for k in(-.78,.78): line('skid',(P+N*(o+k)[:,None])[::int(sd)],.22,0.,ln,.0075)
# ---- stall lines in the mapped parking lots, on both sides of every aisle
import ground as GR
E=GR.osm();lots=[];ais=[]
for x in E:
    t=x.get('tags',{})
    if x['type']!='way' or len(x.get('geometry',[]))<2: continue
    if t.get('highway')=='service' and t.get('service') not in('driveway','alley','drive-through'): (lots if t.get('service')=='parking_aisle' else ais).append(LineString(ll([(p['lat'],p['lon']) for p in x['geometry']])))
bl=unary_union([g.buffer(.4) for g in pickle.load(open('data/houses.pkl','rb'))['polys']]);tr=np.array(pickle.load(open('data/trunks.pkl','rb')));ns=0;pav=__import__('pave')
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
                    for e in((-1.3,1.3) if i==0 or not run[i-1][0] else (1.3,)): line('stall',np.array([u+f*e,v+f*e]),.10,rng.random(),2.,.012,inner,(rng.random(),)*1+(0,) if 0 else (0,.05));ns+=1
# ---- bays painted along the curbs (angled on Waldron Street and Oval Drive, ticks where you park in line), read off the 2023 photo
nb=0
for q in json.load(open('scripts/bays.json')):
    q=np.array(q)
    q=LineString(q).intersection(road.buffer(-.08)) if len(q)>1 else None;q=np.array(q.coords) if q is not None and q.geom_type=='LineString' and q.length>.35 else None
    if q is not None: line('stall',q,.10,rng.random(),2.,.012,inner,(0,.05));nb+=1
print('street parking lines',nb)
print('aisles',len(lots),'stall lines',ns,cnt);n=B.write(K,'decal',near=0.,far=170.,shadow=False);K.save(f'{OUT}/decals.kn5','decals');print('decals.kn5 %.1f MB'%(os.path.getsize(f'{OUT}/decals.kn5')/2**20),n,'triangles',len(K.nodes),'meshes')
