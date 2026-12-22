"""Racing wear, lap layout only (owner's request, 22 Dec 2026): light rubber on the racing line, skid marks in the braking zones, dust and crumbs off the line.
Everything goes into lap.kn5, which free roam never loads. It is only drawn: the mesh names do not start with a digit, so nothing here can be touched or driven on.
The pictures lie 1.2 to 1.6 cm over the road, each kind at its own height, under the lane paint, and do not write depth, so they cannot flicker against each other.
Runs after 13d_apex.py (or after the lap files are put back) and before the checks; run again it replaces its own work.   13e_laproad.py [track folder]"""
import sys,struct,json,pickle,importlib.util;sys.path.insert(0,'scripts')
import numpy as np
from common import *
import skin as SK
from kn5io import load,save,mesh
from kn5write import dds,PROPS,EXTRA
from PIL import Image
from scipy.ndimage import gaussian_filter1d as G1,minimum_filter1d as MN,gaussian_filter as GF
from shapely.geometry import LineString
from shapely.ops import unary_union
from shapely import contains_xy,prepare,distance,points
sp=importlib.util.spec_from_file_location('fit','scripts/14b_decalfit.py');FT=importlib.util.module_from_spec(sp);sp.loader.exec_module(FT);import kn5
D=sys.argv[1] if len(sys.argv)>1 else 'build/final/west_lafayette';LIFT=dict(dust=.0125,rubber=.0137,rubber2=.0149,skid=.0161);rng=np.random.default_rng(22)
# ---------------------------------------------------------------- the racing line: place, speed, brake
b=open(f'{D}/lap/ai/fast_lane.ai','rb').read();n=struct.unpack_from('<i',b,4)[0];p=np.frombuffer(b,np.dtype([('p','<f4',3),('l','<f4'),('i','<i4')]),n,16);Y=p['p'].astype(float);E=np.frombuffer(b,'<f4',18*n,16+20*n+4).reshape(-1,18)
Q=np.column_stack([Y[:,0],-Y[:,2]]);H=Y[:,1];F=np.roll(Q,-1,0)-np.roll(Q,1,0);F/=np.linalg.norm(F,axis=1)[:,None];N=np.column_stack([-F[:,1],F[:,0]]);d=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];LEN=d[-1]+np.hypot(*(Q[0]-Q[-1]));brake=G1((E[:,2]>.05).astype(float),2,mode='wrap')>.5
k=np.gradient(np.unwrap(np.arctan2(F[:,1],F[:,0])))/np.gradient(d);k=G1(k,3,mode='wrap')
G=FT.Ground([kn5.read(f'{D}/west_lafayette.kn5')]);print('surface read')
def at(i): return int(i)%n
def ground(P,h):
    """height of the drawn road under points, nearest to the line's own height (so the road under a bridge stays under it)"""
    q=np.column_stack([P[:,0],h,-P[:,1]]);g,_=G.gap(q);z=h-g;return np.where((np.abs(g)<.6),z,np.nan)
MESH=[]
def cyc(A,x): i=np.floor(x).astype(int);f=(x-i)[:,None] if A.ndim>1 else x-i;return A[i%n]*(1-f)+A[(i+1)%n]*f
def ribbon(m,i0,cnt,off,v,u0,tile,fine=.5,far=260.,keep=None):
    """strip along the line from point i0 on: off = (points, columns) metres to the left, v = picture row per column, tile = metres per picture (or None: once over the whole length)"""
    X=np.linspace(0,cnt-1,max(2,int(np.ceil((cnt-1)/fine))+1));j=np.minimum(X.astype(int),cnt-2);w_=(X-j)[:,None];OF=off[j]*(1-w_)+off[j+1]*w_;I=X;q_=cyc(Q,i0+X);nn=cyc(N,i0+X);s=np.r_[0,np.cumsum(np.hypot(*(q_[1:]-q_[:-1]).T))];C=off.shape[1];P=(q_[:,None]+nn[:,None]*OF[:,:,None]).reshape(-1,2)
    if keep is not None and not contains_xy(keep,*P.T).all(): return
    z=ground(P,np.repeat(cyc(H,i0+X),C));u=u0+(s/tile if tile else s/s[-1]);R=len(I)
    V=np.zeros((R*C,11),'<f4');V[:,0]=P[:,0];V[:,1]=np.nan_to_num(z)+LIFT[m];V[:,2]=-P[:,1];V[:,4]=1;V[:,6]=np.repeat(u,C);V[:,7]=np.tile(v,R);V[:,8]=1
    a=(np.arange(R-1)[:,None]*C+np.arange(C-1)).ravel();T=np.vstack([np.column_stack([a,a+1,a+C+1]),np.column_stack([a,a+C+1,a+C])]);good=np.isfinite(z)[T].all(1)&(np.ptp(np.nan_to_num(z)[T],axis=1)<.35);T=T[good]
    if not len(T): return
    f=np.cross(V[T[:,1],:3]-V[T[:,0],:3],V[T[:,2],:3]-V[T[:,0],:3]);T[f[:,1]<0]=T[f[:,1]<0][:,::-1];MESH.append((m,V,T,far))
def rgba(c,a): im=SK.img(c).convert('RGBA');im.putalpha(Image.fromarray((np.clip(a,0,1)*255).astype('u1')));return im
# ---------------------------------------------------------------- pictures
def groove(seed,n_=2048,h=256,top=.30,env=False):
    """2.8 m across: two darker bands where the tyres run, a haze between them"""
    y=np.linspace(-1.4,1.4,h)[:,None];w=sum(np.exp(-((y-q)/.26)**2) for q in(-.76,.76))+.45*np.exp(-(y/.95)**4);st=GF(np.random.default_rng(seed).normal(size=(h,n_)).astype('f4'),(1.6,60),mode='wrap');st/=st.std();s2=SK.noise((h,n_),40.,seed+1);a=w*top*np.clip(.80+.22*st+.16*s2,0,1.5)*np.clip((1.4-np.abs(y))/.25,0,1)
    if env: x=np.linspace(0,1,n_)[None];a=a*np.clip(x/.22,0,1)**.8*np.clip((1-x)/.30,0,1)**.8
    return rgba(np.full((h,n_,3),25.)*np.array([1.,1.,1.02]),a)
def skid(seed,n_=1024,h=64):
    r=np.random.default_rng(seed);x=np.linspace(0,1,n_);e=np.clip(x/.35,0,1)**1.3*np.clip((1-x)/.05,0,1);y=np.linspace(-1,1,h)[:,None];w=np.clip((.86-np.abs(y))*6,0,1);t=.72+.28*(np.sin(y*14)>-.2);g=G1(r.normal(size=n_),14);g/=g.std();return rgba(np.full((h,n_,3),22.),(e*np.clip(.82+.22*g,.2,1.1))[None]*w*t*.50*(1+.22*SK.noise((h,n_),2.,seed)))
def dust(seed,n_=2048,h=512):
    """16 m x up to 3.6 m: pale dust gathering away from the line (picture bottom), dark rubber crumbs in it"""
    r=np.random.default_rng(seed);t=np.linspace(0,1,h)[:,None];g=SK.noise((h,n_),1.2,seed);m=SK.noise((h,n_),30.,seed+1);sk=GF(r.normal(size=(h,n_)).astype('f4'),(5,70),mode='wrap');sk/=sk.std();a=np.clip(t/.55,0,1)**1.4*np.clip(.20+.075*m+.075*sk+.05*g,0,.5)*np.clip((1-t)/.05,0,1);c=np.array([150,139,120],'f4')*(1+.08*g)[...,None]
    for _ in range(1500):
        x,y_=int(r.integers(4,n_-5)),int(h*(.18+.78*r.beta(2,1.6)));q=r.integers(1,4);w=int(r.integers(1,3));c[y_:y_+w,x:x+q+1]=30;a[y_:y_+w,x:x+q+1]=r.uniform(.5,.85)
    return rgba(c,a)
TEX={'lap_rubber.dds':dds(groove(1,top=.26)),'lap_rubber2.dds':dds(groove(5,top=.26,env=True)),'lap_skid.dds':dds(skid(3)),'lap_dust.dds':dds(dust(4))}
# ---------------------------------------------------------------- where things go
ones=np.ones(1);cols=np.linspace(-1.4,1.4,6)
PIECE=60;i=0
wander=np.zeros(n)
s_acc=0.
for i in range(0,n,PIECE):                                                                      # a light groove all the way round
    c=min(PIECE,n-i)+1;L_=np.repeat(cols[None],c,0);ribbon('rubber',i,c,L_,np.linspace(1,0,6),d[i]/16.,16.,.5,400.)
z=np.nonzero(brake&~np.roll(brake,1))[0];Z=[]
for a in z:
    e=a
    while brake[at(e)] and e-a<n: e+=1
    if e-a<8: continue
    f=e
    while (abs(k[at(f)])>.008 or f-e<12) and f-e<90: f+=1
    Z.append((int(a),int(e),int(f)))
print('braking zones',[(round(d[a]),round(d[at(e)]),round(d[at(f)])) for a,e,f in Z])
road=pickle.load(open('data/shapes.pkl','rb'))['road'].buffer(-.45);prepare(road)
for a,e,f in Z:                                                                                # braking, corner and the way out: a second, darker layer
    ribbon('rubber2',a-6,(f-a)+34,np.repeat(cols[None],(f-a)+34,0),np.linspace(1,0,6),0.,None,.5,400.)
    for _ in range(int(np.clip((e-a)/14,2,4))):                                                 # locked wheels, ending about where the car turns in
        ln=int(rng.uniform(6,min(26,e-a)));end=e-int(rng.uniform(0,max((e-a)*.55,3)));o=rng.normal()*.55;dr=rng.normal()*.35;both=rng.random()<.6;t=np.linspace(0,1,ln+1)[:,None]
        for w in((-.74,.74) if both else (rng.choice([-.74,.74]),)): ribbon('skid',end-ln,ln+1,(o+w+dr*t**2)+np.array([[-.115,.115]]),np.array([1.,0.]),0.,None,.34,220.,road)
    if rng.random()<.75:                                                                       # a slide out of the corner, towards the outside
        sg=-np.sign(k[at((e+f)//2)]) or 1.;ln=int(rng.uniform(9,18));st=f-int(rng.uniform(6,20));t=np.linspace(0,1,ln+1)[:,None]
        for w in(-.74,.74): ribbon('skid',st,ln+1,(sg*(.2+.7*t**1.5)+w)+np.array([[-.12,.12]]),np.array([1.,0.]),0.,None,.34,220.,road)
wl=[LineString(l) for l in json.load(open('data/closures.json'))]+[LineString(json.load(open('data/divider.json')))];W=unary_union(wl);prepare(W)
for sd in(1,-1):                                                                               # dust from 2.1 m beside the line out to the edge or the barrier
    R=np.arange(2.1,6.2,.25);ok=np.stack([contains_xy(road,*(Q+N*sd*r).T)&(distance(W,points(Q+N*sd*r))>.35) for r in R],1);out=np.where(ok.all(1),R[-1],R[np.argmin(ok,1)]-.25);out=np.where(ok[:,0],out,0);out=G1(MN(out,7,mode='wrap'),3,mode='wrap');good=out>2.9
    i=0
    while i<n:
        if not good[i]: i+=1;continue
        j=i
        while j<n and good[j] and j-i<PIECE: j+=1
        if j-i>5: o=np.linspace(0,1,5)[None]*(out[np.arange(i,j+1)%n][:,None]-2.05)+2.05;ribbon('dust',i,j-i+1 if j<n and good[j%n] else j-i,sd*o,np.linspace(.02,.98,5),d[i]/16.,16.,.5,240.)
        i=j
# ---------------------------------------------------------------- into lap.kn5
L=load(f'{D}/lap.kn5');mine=lambda q:q.startswith('dc_lap_');L['root']['kids']=[q for q in L['root']['kids'] if not q['name'].startswith('lapwear_')];L['tex']=[t for t in L['tex'] if not t[0].startswith(('lap_rubber','lap_skid','lap_dust'))];first=next((i for i,m in enumerate(L['mats']) if mine(m['name'])),len(L['mats']));assert all(mine(m['name']) for m in L['mats'][first:]);L['mats']=L['mats'][:first]
L['tex']+=[[a,t] for a,t in TEX.items()];MI={}
for m in('dust','rubber','rubber2','skid'):
    v={**dict(PROPS+EXTRA['ksPerPixelAlpha']),'ksAmbient':.385,'ksDiffuse':.355,'ksSpecular':.03 if m=='dust' else .07,'ksSpecularEXP':14.};MI[m]=len(L['mats']);L['mats'].append(dict(name='dc_lap_'+m,shader='ksPerPixelAlpha',bl=1,at=0,dp=1,props=[[a,struct.pack('<f',x)+bytes(36)] for a,x in v.items()],tex=[['txDiffuse',0,f'lap_{m}.dds']]))
tot={}
for order in('dust','rubber','rubber2','skid'):
    for q,(m,V,T,far) in enumerate(MESH):
        if m!=order: continue
        x=mesh(f'lapwear_{m}_{q}',V,T.ravel(),MI[m],shadow=0);x['tail']=struct.pack('<iiff',MI[m],0,0.,far);L['root']['kids'].append(x);tot[m]=tot.get(m,0)+len(T)
save(L,f'{D}/lap.kn5');print('lap wear triangles',tot,'meshes',len(MESH));FT.fit(f'{D}/lap.kn5',G)
