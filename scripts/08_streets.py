"""Step 8: curbs, sidewalks, lane lines, crosswalks, stop bars, retaining walls -> build/west_lafayette/streets.kn5"""
from common import *
import sys,pickle;sys.path.insert(0,'scripts')
from gl import heights,Surf
from kn5write import KN5,Batch,dds
from PIL import Image
from scipy.ndimage import gaussian_filter as GF
from shapely.geometry import LineString,Polygon,Point,MultiLineString,box
from shapely.ops import unary_union,linemerge
from shapely import prepare,contains_xy
from shapely.ops import substring
import edges as ED,pave as PV
from lanes import PAINT,LINES
OUT='build/west_lafayette';sh=pickle.load(open('data/shapes.pkl','rb'));road,area=sh['road'],sh['area'];base=heights(f'{OUT}/west_lafayette.kn5');S=Surf(base);np.save('data/surface.npy',base.astype('f4'))
rng=np.random.default_rng(5);K=KN5();B=Batch();E=__import__('ground').osm()
def tex(name,base,amp,n=256,alpha=None,spots=0):
    a=sum(GF(rng.normal(size=(n,n)),s,mode='wrap')*s*k for s,k in((.6,1),(2,.8),(12,1.)));a/=a.std();c=np.array(base)*(1+amp*a[...,None]);im=Image.fromarray(np.clip(c,0,255).astype('uint8'))
    if alpha:
        w=GF(rng.normal(size=(n,n)),1.1,mode='wrap');w/=w.std();q=GF(rng.normal(size=(n,n)),9,mode='wrap');q/=q.std();im.putalpha(Image.fromarray(np.where(w+.7*q>-alpha,255,0).astype('uint8')))
    K.texture(name,dds(im))
def joints(name,base,n=256):
    a=sum(GF(rng.normal(size=(n,n)),s,mode='wrap')*s for s in(.6,3,15));a/=a.std();c=np.array(base)*(1+.035*a[...,None]);c[:3]*=.72;c[-1:]*=.8;K.texture(name,dds(Image.fromarray(np.clip(c,0,255).astype('uint8'))))
tex('curb.dds',(163,160,151),.04);tex('curb_y.dds',(196,160,52),.07);joints('walk.dds',(166,162,150));tex('white.dds',(214,214,206),.04,alpha=1.35);tex('yellow.dds',(203,158,48),.05,alpha=1.35);tex('wall.dds',(150,146,136),.05)
mk=lambda n,t,**k:K.material(n,t,ksAmbient=.40,ksDiffuse=.40,**k)
CU,CY,WK,WL=mk('curb','curb.dds'),mk('curb_yellow','curb_y.dds'),mk('sidewalk','walk.dds'),mk('retaining','wall.dds')
PW,PY=mk('paint_white','white.dds',shader='ksPerPixelAT',at=1,ksAlphaRef=.5),mk('paint_yellow','yellow.dds',shader='ksPerPixelAT',at=1,ksAlphaRef=.5)
up=np.array([0,1.,0])
def along(l,s):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.array(l.coords),axis=0),axis=1))];n=max(1,int(np.ceil(d[-1]/s)));q=np.linspace(0,d[-1],n+1);c=np.array(l.coords);p=np.column_stack([np.interp(q,d,c[:,k]) for k in(0,1)])
    f=np.gradient(p,axis=0);f/=np.linalg.norm(f,axis=1)[:,None]+1e-9;return q,p,np.column_stack([-f[:,1],f[:,0]])
def strip(m,rows,u,vs,nrm=None,flat=False):
    """surface between several parallel 3D lines (left to right seen along the line)"""
    if flat:
        for r in range(len(rows)-1): strip(m,rows[r:r+2],u,vs[r:r+2],nrm)
        return
    k=len(rows);n=len(rows[0]);V=np.vstack(rows);T=[]
    for r in range(k-1):
        a=np.arange(n-1)+r*n;b=a+n;T+=[np.column_stack([a,b,b+1]),np.column_stack([a,b+1,a+1])]
    T=np.vstack(T);fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);N=np.zeros_like(V)
    for i in range(3): np.add.at(N,T[:,i],fn)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    if nrm is not None: N[:]=nrm
    B.add(m,V,N,np.vstack([np.column_stack([u,np.full(n,v)]) for v in vs]),T)
g3=lambda p,h:np.column_stack([p[:,0],h,-p[:,1]])
W=[w for w in ways() if LineString(w['g']).intersects(area)];inner=area.buffer(-1.5)
from shapely.strtree import STRtree
def parts(g): return [q for q in getattr(g,'geoms',[g]) if not q.is_empty]
class Tree:
    def __init__(s,gs): s.g=gs;s.t=STRtree(gs)
def minus(l,tr):
    i=tr.t.query(l,predicate='intersects');return l.difference(unary_union([tr.g[j] for j in i])) if len(i) else l
# ---- curbs
svc=[LineString(ll([(p['lat'],p['lon']) for p in x['geometry']])).buffer(2.6 if x['tags'].get('service')=='driveway' else 3.3,cap_style='flat') for x in E if x.get('tags',{}).get('highway')=='service' and x['type']=='way' and x['id'] not in PLAZA]
xing=[LineString(ll([(p['lat'],p['lon']) for p in x['geometry']])).buffer(1.1) for x in E if x.get('tags',{}).get('footway')=='crossing' and x['type']=='way' and len(x['geometry'])>1]
brg=unary_union([LineString(c).buffer(H+.6) for _,d,c,nl,tot,pr,ti,H in sh['brs']]);gap=unary_union(svc+xing+[brg]);XB=Tree([g.buffer(1.6) for g in xing]);nodes={}
for w in W:
    for q in(w['nodes'][0],w['nodes'][-1]): nodes[q]=nodes.get(q,0)+1
cnt={}
for w in W:
    for i,q in enumerate(w['nodes']): cnt.setdefault(q,[w['g'][i],0]);cnt[q][1]+=1 if i in(0,len(w['nodes'])-1) else 2
junc=np.array([v[0] for v in cnt.values() if v[1]>2]);corner=unary_union([Point(*p).buffer(14) for p in junc])
from lanes import YCURB
for i_,a_,b_,z_ in YCURB:
    w_=next((w for w in W if w['id']==i_),None)
    if w_ is None: continue
    s_=np.arange(a_,b_+.1,2.);p_,n_=ED.along(w_['g'],s_);l_,r_=ED.lr(i_,s_);corner=corner.union(unary_union([LineString(p_+n_*o_[:,None]).buffer(1.1,cap_style='flat') for k_,o_ in(('l',l_),('r',r_)) if k_ in z_]))
# wide openings into lots and forecourts: paved well beyond the edge and no mapped sidewalk along it
fw=unary_union([LineString(ll([(p['lat'],p['lon']) for p in x['geometry']])).buffer(1.6) for x in E if x['type']=='way' and x.get('tags',{}).get('highway') in('footway','cycleway','path') and x.get('tags',{}).get('footway')!='crossing' and len(x['geometry'])>1]);prepare(fw);op=[]
for p in getattr(road,'geoms',[road]):
    for r in [p.exterior,*p.interiors]:
        u,a,n=along(LineString(r.coords),1.);o=-n if r.is_ccw else n;t=a+o*.5;o=np.where(contains_xy(road,t[:,0],t[:,1])[:,None],-o,o);q=lambda k:(a+o*k).T
        m=(PV.at(*q(1.2),.5)>.6)&(PV.at(*q(3.5),.5)>.6)&(PV.at(*q(6.5),.5)>.55)&~contains_xy(fw,*q(2.2))&~contains_xy(fw,*q(3.5))
        op+=[Point(*v).buffer(.75) for v in a[m]]
gap=unary_union([gap]+op);print('open edges into lots %.1f km'%(len(op)/1000))
import kerbs as KB
KL,KZ=KB.lines(road);print('lap kerbs: %d pieces, %.0f m of road edge'%(len(KL),sum(l.length for l in KL)))          # the city curb gives way to a racing kerb there
L=0;cutn=0
for p in getattr(road,'geoms',[road]):
    for r in [p.exterior,*p.interiors]:
        c=LineString(r.coords);hole=r is not p.exterior
        ccw=r.is_ccw;free=c.intersection(inner).difference(gap).difference(KZ)
        for m,reg in((CY,corner),(CU,None)):
            q=free.intersection(corner) if reg is not None else free.difference(corner);q=linemerge(q) if q.geom_type=='MultiLineString' else q
            for l in getattr(q,'geoms',[q]):
                if l.geom_type!='LineString' or l.length<.6: continue
                u,a,n=along(l,1.);o=n if not ccw else -n                                          # which side is off the road
                t=a+o*.12
                if contains_xy(road,*(t[len(t)//2]+o[len(t)//2]*.1)): o=-o
                z=S(a);zb=S(a+o*.4);ok=np.isfinite(z)&np.isfinite(zb);step=np.abs(zb-z)
                if not ok.all() or np.median(step)>.35: continue                                   # wall or bank here, no curb
                low=~np.any([np.isfinite(zi)&(z-zi>.45) for zi in(S(a-o*.6),S(a-o*1.))]+[np.isfinite(zi)&(np.abs(zi-z)>.30) for zi in(S(a+o*.12),S(a-o*.12),S(a+o*.3))],0);cutn+=int((~low).sum())             # where a retaining wall begins the edge climbs: the curb stops there
                for run in np.split(np.arange(len(a)),np.where(np.diff(low.astype(int))!=0)[0]+1):
                    if not low[run[0]] or len(run)<2: continue
                    a_,o_,z_,zb_,u_=a[run],o[run],z[run],zb[run],u[run]-u[run[0]]
                    h=np.maximum(z_+.125,np.minimum(zb_+.02,z_+.19));e0,e1=np.clip(u_/.6,0,1),np.clip((u_[-1]-u_)/.6,0,1);h=z_+.015+(h-z_-.015)*np.minimum(e0,e1)
                    rows=[g3(a_-o_*.02,z_-.02),g3(a_+o_*.03,h),g3(a_+o_*.19,h+.004),g3(a_+o_*.24,np.minimum(zb_,h)-.06)]
                    strip(m,rows if (np.cross(np.r_[a_[1]-a_[0],0],np.r_[o_[0],0])[2]<0) else rows[::-1],u[run]*.5,[0,.12,.28,.36],flat=True);L+=u_[-1]
                if (~low).any(): print('   curb stops at a wall near',a[~low].mean(0).round().tolist(),int((~low).sum()),'m')
print('curbs %.1f km'%(L/1000))
# ---- racing kerbs at the lap's corners (kerbs.py): seen and driven on, surface KERB
K.texture('kerb.dds',dds(KB.texture()));MK=mk('kerb','kerb.dds');nk=0;LK=0;TK=0
for l in KL:
    u,a,n=along(l,.5);o=np.where(contains_xy(road,*(a+n*.15).T)[:,None],-n,n);z=S(a);zb=S(a+o*.4);good=np.isfinite(z)&np.isfinite(zb)&(np.abs(zb-z)<.30)      # no kerb where a wall or bank meets the road
    for run in np.split(np.arange(len(a)),np.where(np.diff(good.astype(int))!=0)[0]+1):
        if not good[run[0]] or len(run)<6: continue
        rows=KB.profile(S,a[run],o[run],u[run])
        if rows is None: continue
        m=len(run);V=np.vstack([g3(p,h) for p,h in rows]);T=[]
        for r_ in range(len(rows)-1):
            i0=np.arange(m-1)+r_*m;i1=i0+m;T+=[np.column_stack([i0,i1,i1+1]),np.column_stack([i0,i1+1,i0+1])]
        T=np.vstack(T);fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);dn=fn[:,1]<0;T[dn]=T[dn][:,::-1];fn[dn]*=-1;N=np.zeros_like(V)
        for i in range(3): np.add.at(N,T[:,i],fn)
        N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;w=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.array([p for p,_ in rows]),axis=0),axis=2).mean(1))]
        UV=np.vstack([np.column_stack([(u[run]-u[run[0]])/2.,np.full(m,w[r_]/w[-1])]) for r_ in range(len(rows))])
        K.mesh(f'1KERB_{nk}',V,N,UV,T,MK,shadow=False);nk+=1;LK+=u[run[-1]]-u[run[0]];TK+=len(T)
print('lap kerbs %.0f m in %d pieces, %d triangles'%(LK,nk,TK))
KB.surface(f'{OUT}/data/surfaces.ini')
# ---- sidewalks and paths
L=0;solid=road.buffer(.28);bl=unary_union([Polygon(ll([(p['lat'],p['lon']) for p in x['geometry']])).buffer(.1) for x in E if 'building' in x.get('tags',{}) and x['type']=='way' and len(x['geometry'])>3])
from shapely.geometry import box as bx_
def tiles(g,c=60):
    x0,y0,x1,y1=g.bounds;prepare(g);o=[]
    for x in np.arange(x0,x1,c):
        for y in np.arange(y0,y1,c):
            q=g.intersection(bx_(x,y,x+c,y+c))
            if not q.is_empty: o+=parts(q)
    return [q for q in o if q.geom_type=='Polygon']
OBS=Tree(tiles(solid)+parts(brg)+parts(bl))
for x in E:
    t=x.get('tags',{})
    if x['type']!='way' or t.get('highway') not in('footway','cycleway','path') or t.get('footway') in('crossing','access_aisle') or t.get('bridge') or t.get('tunnel') or len(x['geometry'])<2: continue
    l=LineString(ll([(p['lat'],p['lon']) for p in x['geometry']])).intersection(inner)
    if l.is_empty: continue
    l=minus(l,OBS);w=1.35 if t['highway']=='cycleway' else .78
    for g in getattr(l,'geoms',[l]):
        if g.geom_type!='LineString' or g.length<1.5: continue
        u,a,n=along(g,1.);hs=np.stack([S(a+n*q) for q in(-w,-w/2,0,w/2,w)]);
        if not np.isfinite(hs).all(): continue
        h=GF(hs.max(0),2.5,mode='nearest');h=np.maximum(h,hs.max(0)-.03)+.025;h=np.where(h-hs.min(0)>.35,hs.mean(0)+.06,h);strip(WK,[g3(a+n*(w+.02),h-.10),g3(a+n*w,h),g3(a-n*w,h),g3(a-n*(w+.02),h-.10)],u/1.5*1.,[-.07,0.,1.,1.07]);L+=g.length
print('sidewalks and paths %.1f km'%(L/1000))
# ---- paint
wd={int(k):v for k,v in json.load(open('data/widths.json')).items()} if os.path.exists('data/widths.json') else {}
def width(w):
    v=wd.get(w['id']);v=v.get('w') if isinstance(v,dict) else v[0] if isinstance(v,(list,tuple)) else v
    return float(v) if v else {'primary':7.2,'secondary':7.2}.get(w['tags'].get('highway'),8.)
WB={w['id']:w for w in W}
def lr(w,p):
    '''left and right curb offsets of a street beside points p'''
    l=LineString(w['g']);s=np.array([l.project(Point(*q)) for q in np.atleast_2d(p)])
    if ED.has(w['id']) and w['id'] not in decks: return ED.lr(w['id'],s)
    v=wd.get(w['id'],{});o=v.get('off',0.) if isinstance(v,dict) else 0.;return np.full(len(s),o+width(w)/2),np.full(len(s),o-width(w)/2)
decks={b[0]:b for b in sh['brs']}
from scipy.ndimage import median_filter as MF_,gaussian_filter1d as GS_
_sm={}
def lrs(w,p):
    """the same, evened out along the street: painted lines run straight past small bumps in the curb"""
    if not ED.has(w['id']) or w['id'] in decks: return lr(w,p)
    l=LineString(w['g']);q=np.arange(0,l.length+1,1.)
    if w['id'] not in _sm: _sm[w['id']]=[GS_(MF_(v,31,mode='nearest'),11,mode='nearest') for v in ED.lr(w['id'],q)]
    s=np.array([l.project(Point(*v)) for v in np.atleast_2d(p)]);return tuple(np.interp(s,q,v) for v in _sm[w['id']])
def paint(m,l,wid,dash=None,off=0.,lift=.020,bid=None):
    u,a,n=along(l,.75 if dash is None else .5);a=a+n*(np.asarray(off(a))[:,None] if callable(off) else off)
    if bid in decks:
        _,d,c,nl,tot,pr,ti,H=decks[bid];dl=LineString(c);s=np.array([dl.project(Point(*q)) for q in a]);z=np.interp(s,d,pr)
    else: z=None
    segs=[(0,u[-1])] if dash is None else [(s,min(s+dash[0],u[-1])) for s in np.arange(dash[1]/2,u[-1]-1,sum(dash))]
    for s0,s1 in segs:
        q=np.r_[s0,u[(u>s0)&(u<s1)],s1];p=np.column_stack([np.interp(q,u,a[:,k]) for k in(0,1)]);nn=np.column_stack([np.interp(q,u,n[:,k]) for k in(0,1)]);A,C=p+nn*wid/2,p-nn*wid/2
        if z is not None: ha=hc=np.interp(q,u,z)+lift+.006
        else:
            mid=S(p);ha,hc=np.maximum(S(A),mid-.01)+lift,np.maximum(S(C),mid-.01)+lift
            if not(np.isfinite(ha).all() and np.isfinite(hc).all()): continue
        o=rng.uniform();strip(m,[g3(A,ha),g3(C,hc)],q/2.+o,[o+q*.191,o+wid/2.+q*.191],up)      # slides sideways through the 2 m picture, or the same worn spot comes back every 2 m
NOLINE={'Waldron Street','MacArthur Drive','Foundry Drive','John R. Wooden Drive','Oval Drive'}                                # no centre or lane line on the 2023 photo
tot=dict(centre=0,lane=0,edge=0,cross=0,stop=0)
for w in W:
    hw=w['tags'].get('highway','');l=LineString(w['g']);br=w['id'] in decks
    if hw in('service',) or w['id'] in PLAZA or w['id'] in PAINT: continue
    mid=lambda o:(lambda p:sum(lrs(w,p))/2+o)
    cutj=unary_union([Point(*p).buffer(9.5 if 'link' not in hw else 5) for p in junc if l.distance(Point(*p))<1]) if len(junc) else Polygon()
    ov=unary_union([LineString(q['g']).buffer(max(np.abs(ED.lr(q['id'],np.zeros(1))).max() if ED.has(q['id']) else 0,width(q)/2)+1.2,cap_style='flat') for q in W if q is not w and not set(q['nodes'])&{w['nodes'][0],w['nodes'][-1]} and set(q['nodes'])&set(w['nodes'])] or [Polygon()]);q=l.intersection(inner).difference(cutj).difference(ov)
    q=minus(q,XB)
    one=w['tags'].get('oneway')=='yes' or w['tags'].get('junction')=='roundabout';lanes=int(w['tags'].get('lanes','0').split(';')[0] or 0);wi=width(w)
    for g in getattr(q,'geoms',[q]):
        if g.geom_type!='LineString' or g.length<6: continue
        kw=dict(bid=w['id'] if br else None)
        if w['name'] in NOLINE: continue
        if not one and (hw in('primary','secondary','tertiary') or w['name'] in('Dehart Street',) or lanes>=2):
            if w['name']=='Robinson Street': paint(PY,g,.11,(3.,9.),mid(0),**kw)      # dashed, seen on Mapillary
            else:
                for o in(-.14,.14): paint(PY,g,.11,off=mid(o),**kw)
            tot['centre']+=g.length
            if lanes>=4: 
                for o in(-1,1): paint(PW,g,.11,(3.,9.),lambda p,o=o:(lambda a,b:(a+b)/2+o*(a-b)/4)(*lrs(w,p)),**kw)
                tot['lane']+=2*g.length
        elif one:
            n=lanes or (2 if wi>6.2 else 1)
            fr=lambda k,d=0.:(lambda p:(lambda a,b:b+(a-b)*k+d)(*(lr if k in(0,1) else lrs)(w,p)))
            if wi/n>4.3 and not br:                                       # parking beside the lanes: lanes follow the map line
                for i in range(1,n): paint(PW,g,.11,(3.,9.),(i-n/2)*3.5,**kw);tot['lane']+=g.length
            else:
                for i in range(1,n): paint(PW,g,.11,(3.,9.),fr(i/n),**kw);tot['lane']+=g.length
                if hw in('primary','secondary') and wi>6: paint(PY,g,.11,None,fr(1,-.45),**kw);paint(PW,g,.11,None,fr(0,.45),**kw);tot['edge']+=2*g.length
def flat(m,poly,c,f):
    """painted convex shape; poly = (right, forward) metres"""
    f=f/np.linalg.norm(f);r=np.array([f[1],-f[0]]);p=np.array([c+r*x+f*y for x,y in poly]);h=S(p)
    if not np.isfinite(h).all(): return
    h=np.maximum(h,S(p.mean(0)[None])[0]-.01)+.016;V=g3(p,h);T=[[0,i,i+1] for i in range(1,len(p)-1)]
    if np.cross(V[1]-V[0],V[2]-V[0])[1]<0: T=[t[::-1] for t in T]
    B.add(m,V,np.tile(up,(len(V),1)),np.array(poly)/2.,np.array(T))
def arrow(c,f,k):
    flat(PW,[(-.1,-1.45),(.1,-1.45),(.1,.55),(-.1,.55)],c,f)
    if 'S' in k: flat(PW,[(-.45,.5),(.45,.5),(0,1.45)],c,f)
    for q,g in(('L',-1),('R',1)):
        if q in k: flat(PW,[(g*-.1,.5),(g*.1,.3),(g*.62,.75),(g*.62,1.)],c,f);flat(PW,[(g*.6,.42),(g*.6,1.33),(g*1.35,.88)],c,f)
na=0
for i,P_ in PAINT.items():                                                # streets whose markings were read off the photo
    w=WB.get(i)
    if w is None: continue
    l=LineString(w['g'])
    for col,pts,dash in P_['lines']:
        ss,oo=np.array(pts).T;s0,s1=max(ss[0],0),min(ss[-1],l.length)
        q=substring(l,s0,s1).intersection(inner)
        for g in getattr(q,'geoms',[q]):
            if g.geom_type!='LineString' or g.length<2: continue
            f=lambda p,d=0.:np.interp([l.project(Point(*v)) for v in p],ss,oo)+d
            if col=='YY':
                for o in(-.14,.14): paint(PY,g,.11,dash,lambda p,o=o:f(p,o))
            else: paint(PY if col=='Y' else PW,g,.11,dash,f)
    def at(s,o): p,n=ED.along(w['g'],np.array([min(max(s,0),l.length)]));return p[0]+n[0]*o,np.array([n[0][1],-n[0][0]])
    for s,o,h,k in P_['arrows']:
        c,f=at(s,o)
        if inner.contains(Point(*c)): arrow(c,f*h,k);na+=1
    for s,a,b in P_['bars']: k=LineString([at(s,a)[0],at(s,b)[0]]).intersection(road);paint(PW,k,.5) if k.geom_type=='LineString' and k.length>1 else None
    xy=lambda s,o:(lambda p,n:p+n*np.asarray(o)[:,None])(*ED.along(w['g'],np.clip(np.asarray(s,float),0,l.length)))
    def yl(s,o,wd=.11,offs=(-.14,.14)):
        k=LineString(xy(s,o)).intersection(inner)
        for g in getattr(k,'geoms',[k]):
            if g.geom_type=='LineString' and g.length>.4: [paint(PY,g,wd,off=q) for q in offs]
    for A_,B_,(h0,h1),(r0,r1) in P_.get('med',[]):                             # painted median: outline, round ends, diagonal strokes every 6 m
        A_,B_=np.array(A_,float),np.array(B_,float);fa,fb=(lambda s,q=q:np.interp(s,q[:,0],q[:,1]) for q in(A_,B_))
        for q,fn in((A_,fa),(B_,fb)): s=np.linspace(q[0,0],q[-1,0],max(int(q[-1,0]-q[0,0]),2)+1);yl(s,fn(s))
        for e,s,d in((r0,A_[0,0],-1),(r1,A_[-1,0],1)):
            if e: a=np.linspace(0,np.pi,13);u,v=float(fa(s)),float(fb(s));yl(s+d*np.sin(a)*(u-v)/2,(u+v)/2+np.cos(a)*(u-v)/2)
        for s in np.arange(h0,h1+.1,6.):
            t=np.arange(0,4.5,.1);o=fa(s)-1.07*t;k=np.nonzero(o<=fb(s+t)+.1)[0]
            if len(k) and t[k[0]]>.6: yl([s,s+t[k[0]]],[float(fa(s))-.1,float(o[k[0]])],.26,(0.,))
    for s,a,b,h in P_.get('yields',[]):                                        # row of triangles where you give way
        for o in np.arange(min(a,b)+.3,max(a,b),.75):
            c,f=at(s,o)
            if road.contains(Point(*c)): flat(PW,[(-.2,.3),(.2,.3),(0,-.4)],c,f*h)
for col,pts,dash in LINES:                                                  # the same, given as points on the map
    from scipy.ndimage import gaussian_filter1d as G1_
    l=LineString(pts);q=np.array([l.interpolate(v).coords[0] for v in np.linspace(0,l.length,int(l.length)+1)]);l=LineString(np.column_stack([G1_(q[:,k],3,mode='nearest') for k in(0,1)])).intersection(inner)
    for g in getattr(l,'geoms',[l]):
        if g.geom_type!='LineString' or g.length<2: continue
        for o in((-.14,.14) if col=='YY' else (0.,)): paint(PY if col=='YY' else PW,g,.11,dash,lambda p,o=o:np.full(len(p),o))
print('turn arrows',na)
# crosswalks and stop bars
main=unary_union([LineString(w['g']).buffer(.1) for w in W])
for x in E:
    t=x.get('tags',{})
    if x['type']!='way' or t.get('footway')!='crossing' or t.get('crossing:markings') in('no',None) or len(x['geometry'])<2: continue
    l=LineString(ll([(p['lat'],p['lon']) for p in x['geometry']])).intersection(road.buffer(-.25)).intersection(inner)
    for g in getattr(l,'geoms',[l]):
        if g.geom_type!='LineString' or g.length<3 or g.intersects(brg): continue
        u,a,n=along(g,.5)
        if t['crossing:markings'] in('zebra','ladder'):
            for s in np.arange(.5,g.length-.3,1.1):
                p=np.array([g.interpolate(s).coords[0]]);i=min(int(s/.5),len(n)-1);paint(PW,LineString([p[0]-n[i]*1.35,p[0]+n[i]*1.35]),.55)
        else:
            for o in(-1.35,1.35): paint(PW,g,.28,off=o)
        tot['cross']+=1
for x in E:
    if x['type']!='node' or x.get('tags',{}).get('highway') not in('stop','traffic_signals'): continue
    p=Point(*ll([(x['lat'],x['lon'])])[0])
    if not inner.contains(p): continue
    for w in W:
        l=LineString(w['g'])
        if l.distance(p)>.5 or 'bridge' in w['tags'] or PAINT.get(w['id'],{}).get('bars'): continue
        s=l.project(p);ds=[(abs(l.project(Point(*j))-s),l.project(Point(*j))-s) for j in junc if l.distance(Point(*j))<.5]
        if x['tags']['highway']=='traffic_signals' and (not ds or min(ds)[0]<4): continue
        sg=np.sign(min(ds)[1]) if ds else (1 if s>l.length/2 else -1);one=w['tags'].get('oneway')=='yes'
        if one and sg<0: continue
        a=np.array(l.interpolate(max(s-.5,0)).coords[0]);b=np.array(l.interpolate(min(s+.5,l.length)).coords[0]);f=(b-a)/np.linalg.norm(b-a)*sg;r=np.array([f[1],-f[0]]);c=np.array(p.coords[0]);lc,rc=(float(v[0]) for v in lr(w,c));rt,lf=(-rc,lc) if sg>0 else (lc,-rc);k=LineString([c-r*(lf-.35) if one else c+r*((rt-lf)/2+.2),c+r*(rt-.35)]).intersection(road)
        if k.geom_type=='LineString' and k.length>1.5: paint(PW,k,.5);tot['stop']+=1
        break
print({k:round(v) for k,v in tot.items()})
# ---- bridge columns: rows of square concrete posts beside the road below, as in the Mapillary photo of River Road
def boxm(m,c,f,hx,hy,y0,y1):
    f=np.array(f)/np.linalg.norm(f);r=np.array([-f[1],f[0]]);q=[np.array(c)+f*a*hx+r*b*hy for a,b in((1,1),(-1,1),(-1,-1),(1,-1))]
    for i in range(4):
        p,o=q[i],q[(i+1)%4];V=np.array([[p[0],y0,-p[1]],[o[0],y0,-o[1]],[o[0],y1,-o[1]],[p[0],y1,-p[1]]]);n=np.cross(V[1]-V[0],V[2]-V[0]);n/=np.linalg.norm(n);w=np.linalg.norm(p-o);T=[[0,1,2],[0,2,3]]
        mid=(V[0]+V[2])/2-[c[0],(y0+y1)/2,-c[1]]
        if n@mid<0: n=-n;T=[[0,2,1],[0,3,2]]
        B.add(m,V,np.tile(n,(4,1)),np.array([[0,y0],[w,y0],[w,y1],[0,y1]])*.3,T)
gr=[w for w in W if w['id'] not in decks and w['tags'].get('highway')!='service'];cols=0;solids=[]
for bid,d,c,nl,tot,pr,ti,H in sh['brs']:
    dl=LineString(c)
    for w in gr:
        l=LineString(w['g'])
        if not l.crosses(dl) or set(w['nodes'])&set(next(q for q in W if q['id']==bid)['nodes']): continue
        x=l.intersection(dl);x=parts(x)[0] if x.geom_type!='Point' else x;s0=dl.project(x);t=l.project(x);a=np.array(l.interpolate(max(t-1,0)).coords[0]);b=np.array(l.interpolate(min(t+1,l.length)).coords[0]);f=(b-a)/np.linalg.norm(b-a)
        for side in(-1,1):
            for q in(-H+.7,0,H-.7):
                for e in np.arange(0,3.2,.4):                       # step outwards until clear of the pavement
                    i=np.interp(s0+side*(width(w)/2+1.+e),d,np.arange(len(d)));p=np.array([np.interp(i,np.arange(len(d)),c[:,k]) for k in(0,1)])+np.array([np.interp(i,np.arange(len(d)),nl[:,k]) for k in(0,1)])*q
                    if not road.buffer(.75).contains(Point(*p)): break
                else: continue
                y=float(S(p)[0]);t_=float(np.interp(i,np.arange(len(d)),pr))-.9
                if np.isfinite(y) and t_-y>3.2 and all(np.hypot(*(p-z))>2.5 for z in solids): boxm(WL,p,f,.45,.45,y-.3,t_+.05);solids.append(p);cols+=1
print('bridge columns',cols);json.dump([list(map(float,p)) for p in solids],open('data/columns.json','w'))
n=B.write(K,'street');K.save(f'{OUT}/streets.kn5','streets');print('streets.kn5',os.path.getsize(f'{OUT}/streets.kn5')>>20,'MB',n,'triangles')
