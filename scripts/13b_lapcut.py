"""Lap-only street changes, made after the layouts (13_layouts.py) and before the CSP config (14_csp.py). Owner's request, 16 Dec 2026:
 - River Road: the grass medians between the two directions go (curb and grass); the divider barrier stays.
 - State Street by JL Records: no city curbs or sidewalks between the road and the lap walls, the road reaches the walls,
   and the racing kerb at the exit of the corner sits against the wall instead of out in the road.
Owner's request, 17 Dec 2026 (later): a longer exit kerb at turn 2 (Robinson onto Dehart): the kerb is laid again along the road
   edge to its new end (lap.kn5); the old one and the city curb along the new part move to freeroam.kn5. The grass between the
   kerb and the barrier there is paved.
Owner's request, 18 Dec 2026: the same at the exits of turns 3, 4 and 5 (Dehart onto the next streets and back): each exit kerb
   follows the road edge to just before the next side street, and the grass between it and the barrier is paved.
Owner's request, 17 Dec 2026 (later): the yellow city curb on the right at the exit of turn 8 (River Road onto State Street) is in
   the way: the curb and the grass behind it go, the road reaches the wall to the Speedway, and a red and white racing kerb lies
   where the curb was along the exit.
Owner's request, 17 Dec 2026 (later): a wider pit entry: the grass island at the entry (curb, grass, two trees) is paved; the trees
   move to freeroam.kn5 like the curbs.
Owner's request, 17 Dec 2026: no racing kerb on the outside of the exit of the left turn at the end of Vine Street (turn 6),
   and no grass there either: the road reaches the wall.
Both layouts share the track file. So this script makes the shared file the lap's version and puts the free-roam version back
into freeroam.kn5:
 - the ground inside these areas becomes ROAD with the road picture of its square (the medians come down to road level:
   a smooth fill between the road edges round them, the edges themselves do not move);
 - curbs, sidewalks and the old kerbs there move to freeroam.kn5 unchanged;
 - freeroam.kn5 also gets the old ground of these areas (grass, paving, the raised medians) 1.2 cm higher than the new road under it,
   so free roam looks and drives as before;
 - lap.kn5 gets the new kerb along the wall.
Usage: 13b_lapcut.py [--dry]   (--dry: work out the areas, draw data/lapcut.png, change nothing)"""
from common import *
import sys,struct,json,pickle,math
import corners as CN,kerbs as KB,pitlane as PL
from gl import Surf
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union,substring
from shapely import constrained_delaunay_triangles,prepare,contains_xy
D='build/final/west_lafayette';DRY='--dry' in sys.argv
STATE=(3520,3748)        # lap metres along State Street, from the corner by JL Records to the corner at the west end
KERB_AT=(338.,-603.5)    # a point on the racing kerb that moves back against the wall
ONESIDE=[(1781,1826,1,0.),(2764,2952,1,2.),(726,810,1,0.),(905,988,1,0.),(1113,1196,-1,0.),(1322,1404,1,0.)]  # lap metres, side (+1 right of travel) and start offset where the ground between road and wall becomes road:
                         # turn 6 exit; State Street eastbound from the turn 8 exit to the Speedway, the yellow curb and grass on the right (the lap's centreline
                         # runs on the divider there, so start 2 m to the right of it); turn 2 exit, the grass between the road and the barrier on Dehart;
                         # the exits of turns 3, 4 (a right turn: left side) and 5, the same (owner, 18 Dec)
LONGER=[((-32.,579.5),(-100.,578.9)),((-196.2,549.3),(-194.4,485.3)),((-210.1,360.1),(-274.1,362.5)),((-401.2,345.9),(-401.9,281.9))]   # (a point on a racing kerb, a point where it should end now): the kerb follows the road edge further:
                         # turn 2 exit, north side of Dehart, from the barrier at the corner to past where the racing line runs out to the edge (owner, 17 Dec);
                         # turns 3, 4 and 5, the outside of each exit, about 70 m past the corner, stopping before the next side street (owner, 18 Dec)
EDGEKERB=[(2770,2850,1)] # lap metres and side of a racing kerb on the old road edge, where the city curb was: turn 8 exit (owner, 17 Dec)
GONE_AT=[(-370.,-96.6),(120.2,-711.9)]  # a point on each racing kerb that leaves the lap (free roam keeps it): turn 6 exit, outside;
                         # the turn 13 kerb on the south edge of State Street, which sits in the eastbound half behind the divider and would
                         # stand on the new paving there
LIFT=.012                # how much higher the free-roam copy of the old ground lies than the new road under it
# ---------------------------------------------------------------- KN5 in and out, every byte kept
from kn5io import S_,load,save,mesh,matof,copy_mat
# ---------------------------------------------------------------- the areas
SH=pickle.load(open('data/shapes.pkl','rb'));road=SH['road'];prepare(road)
dv=LineString(json.load(open('data/divider.json')));WL=[LineString(l) for l in json.load(open('data/closures.json'))];walls=unary_union(WL)
isl=[Polygon(r) for g in getattr(road,'geoms',[road]) for r in g.interiors];pit_isl=[h for h in isl if h.area<400 and h.contains(Point(PL.at(*PL.ISLAND)))]
assert len(pit_isl)==1,'the grass island at the pit entry was not found';isl=[h for h in isl if h.area<400 and h.distance(dv)<.5]+pit_isl
print('pit entry island: %.0f m2'%pit_isl[0].area)
from scipy.spatial import cKDTree as _KD
TRK=np.array([(x,y) for x,y,_,_ in pickle.load(open('data/trunks.pkl','rb'))]);TTREE=_KD(TRK);GONE_T=[i for i,q in enumerate(TRK) if pit_isl[0].buffer(.3).contains(Point(q))]
print('trees on it (to free roam):',[tuple(np.round(TRK[i],1)) for i in GONE_T]);CROWN=6.;freetree=[]
ISL=unary_union(isl);print('River Road medians under the divider: %d, %.0f m2'%(len(isl),ISL.area))
s,P,hd,_,_=CN.lap();n=len(s);q=[]
for i in range(*STATE):
    p=P[i%n];f=np.array([math.cos(hd[i%n]),math.sin(hd[i%n])]);r=np.array([f[1],-f[0]]);e=[]
    for k in(1,-1):
        x=LineString([p,p+r*k*30]).intersection(walls)
        e.append(None if x.is_empty else min((np.array(c) for g in getattr(x,'geoms',[x]) for c in g.coords),key=lambda c:np.hypot(*(c-p))))
    q.append(e)
quads=[Polygon([a[0],b[0],b[1],a[1]]) for a,b in zip(q[:-1],q[1:]) if all(v is not None for v in a+b)]
for a_,b_,k,o_ in ONESIDE:                                                     # one side only: from the driving line out to the wall
    e=[]
    for i in range(a_,b_):
        f=np.array([math.cos(hd[i%n]),math.sin(hd[i%n])]);r=np.array([f[1],-f[0]]);p=P[i%n]+r*k*o_;x=LineString([p,p+r*k*30]).intersection(walls)
        e.append((p,None if x.is_empty else min((np.array(c) for g in getattr(x,'geoms',[x]) for c in g.coords),key=lambda c:np.hypot(*(c-p)))))
    quads+=[Polygon([a[0],b[0],b[1],a[1]]) for a,b in zip(e[:-1],e[1:]) if a[1] is not None and b[1] is not None]
COR=unary_union([g.buffer(0) for g in quads if g.is_valid or g.buffer(0).area>0]).buffer(.05).buffer(-.05)
STRIP=COR.difference(road);print('State Street between the lap walls: %.0f m2 of it off the road'%STRIP.area)
KLN=KB.lines(road)[0];LONG=[]                                                   # the kerbs that get longer: their line along the road edge, extended
for k0,k1 in LONGER:
    l0=min(KLN,key=lambda g:g.distance(Point(k0)));assert l0.distance(Point(k0))<2,'kerb to extend not found'
    rg=min([g.exterior for g in getattr(road,'geoms',[road])]+[r for g in getattr(road,'geoms',[road]) for r in g.interiors],key=lambda r:r.distance(Point(k0)))
    e0,e1=Point(l0.coords[0]),Point(l0.coords[-1]);s1=rg.project(Point(k1));st=max((e0,e1),key=lambda e:abs(rg.project(e)-s1))      # start: the end of the old kerb away from the new end
    s0=rg.project(st);a_,b_=sorted((s0,s1));seg=substring(rg,a_,b_)
    assert seg.length<3*abs(b_-a_)+1 and seg.length<l0.length+150,'kerb extension goes round the block'
    if s0>s1: seg=LineString(seg.coords[::-1])
    LONG.append((l0,seg));print('kerb at %s: %.0f m long, now %.0f m'%(k0,l0.length,seg.length))
CURBX=unary_union([s.difference(l.buffer(.5)).buffer(.3) for l,s in LONG]) if LONG else Point(0,0).buffer(0)   # the city curb along the new part
GZ=unary_union([ISL,COR]);prepare(GZ)                                       # ground that becomes road (road inside it stays as it is)
VZ=unary_union([ISL.buffer(.6),COR.difference(road.buffer(-.6))]);prepare(VZ)  # curbs and sidewalks that move to free roam
if DRY:
    from PIL import Image,ImageDraw
    for nm,(cx,cy,R) in dict(state_e=(320,-607,45),state_w=(190,-607,45),river=(96,-236,25),turn6=(-365,-94,28),t13kerb=(97,-697,30),t2=(-60,578,45),t8=(10,-655,55),t3=(-192,515,45),t4=(-240,364,45),t5=(-398,312,45),pitentry=(*PL.at(18,-4),30)).items():
        im=Image.new('RGB',(1000,1000),(70,140,70));d=ImageDraw.Draw(im);k=1000/(2*R);T=lambda c:[((x-cx+R)*k,(cy+R-y)*k) for x,y in c]
        for g in getattr(road,'geoms',[road]):
            d.polygon(T(g.exterior.coords),fill=(150,150,150))
            for h in g.interiors: d.polygon(T(h.coords),fill=(70,140,70))
        for z,col in((GZ.difference(road),(220,40,40)),(VZ,(255,230,0))):
            for g in getattr(z,'geoms',[z]): d.polygon(T(g.exterior.coords),outline=col,width=2)
        for g in getattr(walls,'geoms',[walls]): d.line(T(g.coords),fill=(0,0,220),width=2)
        im.save(f'data/lapcut_{nm}.png')
    raise SystemExit('dry run: data/lapcut_*.png')
# ---------------------------------------------------------------- cutting triangles
def bary(t,p):
    a,b,c=t;v0,v1,v2=b-a,c-a,p-a;d=v0[0]*v1[1]-v0[1]*v1[0];l1=(v2[...,0]*v1[1]-v2[...,1]*v1[0])/d;l2=(v0[0]*v2[...,1]-v0[1]*v2[...,0])/d;return np.stack([1-l1-l2,l1,l2],-1)
def pieces(A,poly):
    """triangle A (3x11 vertex rows) cut by poly: list of 3x11 triangles inside"""
    t=np.column_stack([A[:,0],-A[:,2]]);sg=np.sign((t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[1,1]-t[0,1])*(t[2,0]-t[0,0]));out=[]
    x=Polygon(t).intersection(poly)
    for g in getattr(x,'geoms',[x]):
        if g.geom_type!='Polygon' or g.area<1e-5: continue
        for tr in constrained_delaunay_triangles(g).geoms:
            c=np.array(tr.exterior.coords[:3]);w=bary(t,c);R=w@A;R[:,3:6]/=np.linalg.norm(R[:,3:6],axis=1)[:,None]+1e-12
            s2=np.sign((c[1,0]-c[0,0])*(c[2,1]-c[0,1])-(c[1,1]-c[0,1])*(c[2,0]-c[0,0]))
            out.append(R if s2==sg else R[::-1])
    return out
def split(d,zone,flat_only=True):
    """triangles of mesh d inside / outside zone: (kept index array, kept extra triangles, moved triangles as rows)"""
    V=d['V'];T=d['I'].reshape(-1,3);e=np.column_stack([V[:,0],-V[:,2]]);ee=e[T];cen=ee.mean(1)
    ar=.5*np.abs((ee[:,1,0]-ee[:,0,0])*(ee[:,2,1]-ee[:,0,1])-(ee[:,1,1]-ee[:,0,1])*(ee[:,2,0]-ee[:,0,0]))
    from shapely import intersects,within,polygons as _pg
    lo=zone.bounds;near=((ee[...,0]>=lo[0]-1).any(1)&(ee[...,0]<=lo[2]+1).any(1)&(ee[...,1]>=lo[1]-1).any(1)&(ee[...,1]<=lo[3]+1).any(1))
    keep=np.ones(len(T),bool);add=[];mov=[];idx=np.nonzero(near)[0]
    if not len(idx): return T,add,mov
    G=_pg(ee[idx]);inn=within(G,zone);hit=intersects(G,zone)
    for j,i in enumerate(idx):
        if not hit[j]: continue
        if inn[j] or ar[i]<1e-4:
            if ar[i]<1e-4 and not contains_xy(zone,*cen[i]): continue
            keep[i]=False;mov.append(V[T[i]]);continue
        A=V[T[i]];a_in=pieces(A,zone);a_out=pieces(A,Polygon(np.column_stack([A[:,0],-A[:,2]])).buffer(.01).difference(zone)) if a_in else []
        if not a_in: continue
        keep[i]=False;mov+=a_in;add+=a_out
    return T[keep],add,mov
def rebuild(d,T,add):
    V=d['V'];I_=T.ravel()
    if add: A=np.vstack(add).reshape(-1,11);I_=np.r_[I_,len(V)+np.arange(len(A))];V=np.vstack([V,A])
    u,inv=np.unique(I_,return_inverse=True);return V[u],inv.astype('<u2') if len(u)<65536 else None
def tris_to_mesh(R):
    """triangle rows (k,3,11) -> vertex rows and indices, equal vertices joined"""
    R=np.asarray(R,'<f4').reshape(-1,11);key=np.round(R[:,:3]*1000).astype(np.int64);_,u,inv=np.unique(key,axis=0,return_index=True,return_inverse=True)
    return R[u],inv.ravel().astype(np.int64)
def chunks(V,I_,cap=60000):
    """split a big triangle list into pieces with fewer than cap vertices"""
    T=I_.reshape(-1,3);out=[];i=0
    while i<len(T):
        j=i;seen={}
        while j<len(T) and len(seen)+3<=cap:
            for v in T[j]: seen.setdefault(int(v),len(seen))
            j+=1
        keys=np.array(list(seen));out.append((V[keys],np.vectorize(seen.get)(T[i:j]).ravel()));i=j
    return out
def normals(V,I_):
    T=I_.reshape(-1,3);p=V[:,:3].astype(float);fn=np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]);fn[fn[:,1]<0]*=-1;N=np.zeros_like(p)
    for k in range(3): np.add.at(N,T[:,k],fn)
    V[:,3:6]=N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
# ---------------------------------------------------------------- shared file
print('reading the track files');W=load(f'{D}/west_lafayette.kn5');L=load(f'{D}/lap.kn5');F=load(f'{D}/freeroam.kn5')
assert not any(d['name'].startswith('1ROAD_lapcut') for d in W['root']['kids']),'already cut: run 12_merge.py and 13_layouts.py first'
import collections
MI={m['name']:i for i,m in enumerate(W['mats'])};kids=[];newroad={};freeground=[];freevis=[];nmov=collections.Counter();oldkerb=None
for d in W['root']['kids']:
    nm=d['name'];mat=W['mats'][matof(d)]['name'] if d['cls']==2 else ''
    if d['cls']==2 and nm.startswith(('1GRASS','1PAVED')) and '_bank' not in nm:
        T,add,mov=split(d,GZ)
        if mov:
            cell=mat.split('ground_')[-1];assert mat.startswith('ground_') and f'road_{cell}' in MI,(nm,mat)
            V,I_=rebuild(d,T,add);assert I_ is not None,nm
            if len(I_): kids.append({**{k_:v_ for k_,v_ in d.items() if k_!='sph'},'V':V,'I':I_})
            R=np.array(mov,'<f4');newroad.setdefault(cell,[]).append(R);freeground.append((nm.split('_')[0],matof(d),R.copy()));nmov[nm.split('_')[0]]+=len(R);continue
    if d['cls']==2 and mat in('curb','curb_yellow','sidewalk'):
        T,add,mov=split(d,VZ if mat=='sidewalk' or CURBX.is_empty else unary_union([VZ,CURBX]))
        if mov:
            V,I_=rebuild(d,T,add);assert I_ is not None,nm
            if len(I_): kids.append({**{k_:v_ for k_,v_ in d.items() if k_!='sph'},'V':V,'I':I_})
            freevis.append((nm,matof(d),np.array(mov,'<f4'),0.));nmov[mat]+=len(mov);continue
    if d['cls']==2 and GONE_T and nm.startswith(('tree_','trunk_','treefar_','treeblock_','1WALL_solid')):     # the island's trees: every triangle nearer to them than to any other tree
        V=d['V'];T=d['I'].reshape(-1,3);dd_,kk=TTREE.query(np.column_stack([V[:,0],-V[:,2]])[T].mean(1));m=np.isin(kk,GONE_T)&(dd_<CROWN)
        if m.any():
            V2,I2=rebuild(d,T[~m],[]);assert I2 is not None,nm
            if len(I2): kids.append({**{k_:v_ for k_,v_ in d.items() if k_!='sph'},'V':V2,'I':I2})
            freetree.append((d,V[T[m]]));nmov['tree triangles']+=int(m.sum());continue
    if d['cls']==2 and nm.startswith('1KERB'):
        V=d['V'];c=np.column_stack([V[:,0],-V[:,2]]);share=contains_xy(ISL.buffer(1.5),c[:,0],c[:,1]).mean();jl=Point(KERB_AT).distance(LineString(c) if len(c)>1 else Point(c[0]))<1.5
        gone=any(Point(q).distance(LineString(c) if len(c)>1 else Point(c[0]))<1.5 for q in GONE_AT)
        if any(Point(q).distance(LineString(c) if len(c)>1 else Point(c[0]))<1.5 for q,_ in LONGER):          # laid again, longer, in lap.kn5; free roam keeps it as it was
            freevis.append((nm,matof(d),d['V'][d['I'].reshape(-1,3)],0.));nmov['kerbs made longer']+=1;continue
        if share>.5 or jl or gone:
            freevis.append((nm,matof(d),d['V'][d['I'].reshape(-1,3)],LIFT));nmov['kerb pieces']+=1;nmov['kerbs off the lap']+=gone
            if jl: oldkerb=c
            continue
    kids.append(d)
print('moved to free roam:',dict(nmov))
# medians down to road level: a smooth fill between the fixed road edges round each of them
for cell,Rs in newroad.items():
    R=np.vstack(Rs).reshape(-1,11);V,inv=tris_to_mesh(R);e=np.column_stack([V[:,0],-V[:,2]])
    on=contains_xy(ISL.buffer(.02),e[:,0],e[:,1]);edge=on&~contains_xy(ISL.buffer(-.02),e[:,0],e[:,1])
    from shapely import points as _pt,distance as _ds
    PT=_pt(e);rb=_ds(road.boundary,PT);cb=_ds(COR.boundary,PT);wd=_ds(walls,PT)
    strip=~on&contains_xy(COR.buffer(.02),e[:,0],e[:,1])&(rb>.02)&~((cb<.02)&(wd>.45))          # State Street: the strip follows the road edge out to the wall; only its ends and the road edge stay put
    free=np.nonzero((on&~edge)|strip)[0]
    if len(free):
        from scipy.sparse import coo_matrix,identity
        from scipy.sparse.linalg import spsolve
        T=inv.reshape(-1,3);a=np.r_[T[:,0],T[:,1],T[:,2],T[:,1],T[:,2],T[:,0]];b=np.r_[T[:,1],T[:,2],T[:,0],T[:,0],T[:,1],T[:,2]]
        A=coo_matrix((np.ones(len(a)),(a,b)),shape=(len(V),)*2).tocsr();A.data[:]=1;deg=np.asarray(A.sum(1)).ravel()
        fx=np.zeros(len(V),bool);fx[free]=True;Lp=(identity(len(V),format='csr').multiply(deg[:,None])-A).tocsr()
        y=V[:,1].astype(float);sol=spsolve(Lp[fx][:,fx].tocsc(),-(Lp[fx][:,~fx]@y[~fx]));uw=wd[free]<.3;sol[uw]=np.maximum(sol[uw],y[free][uw]-.2);sol=np.minimum(sol,y[free]);drop=y[free]-sol;V[free,1]=sol          # ground only ever comes down (so free roam's copy stays on top), under a wall block (base 0.3 m deep) 20 cm at most
        print(f'   square {cell}: {len(free)} points moved (medians and strips), down {np.median(drop)*100:.0f} cm typical, {drop.min()*100:.0f} to {drop.max()*100:.0f} cm')
    T3=inv.reshape(-1,3);pp=V[:,:3].astype(float)[T3];big=np.linalg.norm(np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]),axis=1)/2>1e-4;inv=T3[big].ravel()          # slivers left by the cutting go
    normals(V,inv)
    for k,(v,i_) in enumerate(chunks(V,inv)): kids.append(mesh(f'1ROAD_lapcut_{cell}_{k}',v,i_,MI[f'road_{cell}']))
W['root']['kids']=kids
# ---------------------------------------------------------------- free roam: the old ground, curbs, sidewalks and kerbs
nf=0
for kind,mi,R in freeground:
    R=R.copy();R[...,1]+=LIFT;V,inv=tris_to_mesh(R);m=copy_mat(W,F,mi,'fr_')
    for v,i_ in chunks(V,inv): F['root']['kids'].append(mesh(f'{kind}_frcut_{nf}',v,i_,m));nf+=1
for nm,mi,R,lift in freevis:
    R=np.array(R,'<f4').copy();R[...,1]+=lift;V,inv=tris_to_mesh(R) if lift==0 else (R.reshape(-1,11),np.arange(R.size//11));m=copy_mat(W,F,mi,'fr_')
    for v,i_ in chunks(V,inv): F['root']['kids'].append(mesh(('1KERB_frcut_' if nm.startswith('1KERB') else 'frcut_')+str(nf),v,i_,m,shadow=0 if nm.startswith('1KERB') else 1));nf+=1
for d,R in freetree:                                                       # the island's trees, as they were, with their own draw distances
    V,inv=tris_to_mesh(R);m=copy_mat(W,F,matof(d),'fr_')
    for v,i_ in chunks(V,inv):
        F['root']['kids'].append(dict(cls=2,name=('1WALL_frtree_' if d['name'].startswith('1') else 'frtree_')+str(nf),act=d['act'],flags=d['flags'],V=np.asarray(v,'<f4'),I=np.asarray(i_,'<u2'),tail=struct.pack('<i',m)+d['tail'][4:],rend=d['rend'],kids=[]));nf+=1
# ---------------------------------------------------------------- lap: the kerb by JL Records against the wall
def Sf(p):
    """height of the lap's road (old road and the new fill) under points p"""
    p=np.asarray(p,float).reshape(-1,2);out=np.full(len(p),np.nan);lo=p.min(0)-2;hi=p.max(0)+2
    for d in W['root']['kids']:
        if d['cls']!=2 or not d['name'].startswith(('1ROAD','1PAVED','1GRASS')): continue
        V=d['V'];e=np.column_stack([V[:,0],-V[:,2]]).astype(float);T=d['I'].reshape(-1,3);ee=e[T];m=((ee.max(1)>=lo)&(ee.min(1)<=hi)).all(1)
        if not m.any(): continue
        T=T[m];w=bary_all(e[T],p)
        for i,j in zip(*np.nonzero(((w>=-1e-6).all(2)))): out[i]=max(out[i],(w[i,j]*V[T[j],1]).sum()) if np.isfinite(out[i]) else (w[i,j]*V[T[j],1]).sum()
    return out
def bary_all(t,p):
    a,b,c=t[:,0],t[:,1],t[:,2];v0,v1=b-a,c-a;d=v0[:,0]*v1[:,1]-v0[:,1]*v1[:,0];d=np.where(np.abs(d)<1e-12,np.nan,d);v2=p[:,None,:]-a[None]
    l1=(v2[...,0]*v1[:,1]-v2[...,1]*v1[:,0])/d;l2=(v0[:,0]*v2[...,1]-v0[:,1]*v2[...,0])/d;return np.nan_to_num(np.stack([1-l1-l2,l1,l2],-1),nan=-1)
assert oldkerb is not None,'the kerb by JL Records was not found';wl=min(WL,key=lambda g:g.distance(Point(KERB_AT)))
a0,a1=sorted(wl.project(Point(*p)) for p in(oldkerb[0],oldkerb[-1]));w=substring(wl,a0,a1)
q=np.array([w.interpolate(x).coords[0] for x in np.arange(0,w.length,.5)]+[w.coords[-1]]);u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
t=np.gradient(q,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];nrm=np.column_stack([-t[:,1],t[:,0]])
from scipy.spatial import cKDTree
Pn=P[cKDTree(P).query(q)[1]];tow=nrm*np.sign(((Pn-q)*nrm).sum(1))[:,None]          # pointing from the wall towards the lap
a=q+tow*(.3+.55+.03);o=-tow                                               # kerb edge: its outer part ends 3 cm short of the wall face
def kerbmesh(a,o,u,name):
    """a racing kerb into lap.kn5: a = its edge points, o = outwards, u = metres along"""
    rows=KB.profile(Sf,a,o,u);assert rows is not None,'no ground under the new kerb '+name
    m_=len(a);V=np.vstack([np.column_stack([p[:,0],h,-p[:,1]]) for p,h in rows]);T=[]
    for r_ in range(len(rows)-1):
        i0=np.arange(m_-1)+r_*m_;i1=i0+m_;T+=[np.column_stack([i0,i1,i1+1]),np.column_stack([i0,i1+1,i0+1])]
    T=np.vstack(T);fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);dn=fn[:,1]<0;T[dn]=T[dn][:,::-1]
    wd=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.array([p for p,_ in rows]),axis=0),axis=2).mean(1))]
    KV=np.zeros((len(V),11),'<f4');KV[:,:3]=V;KV[:,6:8]=np.vstack([np.column_stack([u/2.,np.full(m_,wd[r_]/wd[-1])]) for r_ in range(len(rows))]);KV[:,8]=1
    normals(KV,T.ravel());km=copy_mat(W,L,MI['kerb'],'lk_');L['root']['kids'].append(mesh(name,KV,T.ravel(),km,shadow=0))
kerbmesh(a,o,u,'1KERB_lapwall_0')
for k_,(l0,seg) in enumerate(LONG):                                          # the longer kerbs, made the way 08_streets.py makes them
    m2=int(seg.length/.5);q=np.array([seg.interpolate(x).coords[0] for x in np.linspace(0,seg.length,m2+1)]);u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    tg=np.gradient(q,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None];nn=np.column_stack([-tg[:,1],tg[:,0]]);o=np.where(contains_xy(road,*(q+nn*.15).T)[:,None],-nn,nn)
    kerbmesh(q,o,u,f'1KERB_laplong_{k_}')
# ---------------------------------------------------------------- lap: racing kerbs on the old road edge where a city curb went
from scipy.ndimage import median_filter,uniform_filter1d
for kk,(a_,b_,sd) in enumerate(EDGEKERB):
    ed=[];wl_=[];base=[]
    for i in range(a_,b_+1):
        f=np.array([math.cos(hd[i%n]),math.sin(hd[i%n])]);r=np.array([f[1],-f[0]])*sd;p=P[i%n]+r*2.
        def first(g):
            x=LineString([p,p+r*30]).intersection(g)
            return min((np.hypot(*(np.array(c)-p)) for gg in getattr(x,'geoms',[x]) for c in gg.coords),default=np.nan) if not x.is_empty else np.nan
        ed.append(first(road.boundary));wl_.append(first(walls));base.append((p,r))
    ed=np.array(ed);wl_=np.array(wl_);assert np.isfinite(wl_).all(),'no wall beside the edge kerb'
    ed=uniform_filter1d(median_filter(np.where(np.isfinite(ed),ed,np.nanmedian(ed)),11,mode='nearest'),5,mode='nearest');ed=np.minimum(ed,wl_-.88)   # outer part 3 cm short of the wall face
    q=np.array([p+r*e for (p,r),e in zip(base,ed)]);ln=LineString(q);m2=int(ln.length/.5)
    q=np.array([ln.interpolate(x).coords[0] for x in np.linspace(0,ln.length,m2+1)]);u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    tg=np.gradient(q,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None];o=np.column_stack([tg[:,1],-tg[:,0]])*sd
    kerbmesh(q,o,u,f'1KERB_lapedge_{kk}');print('racing kerb on the old road edge: %.0f m, %.2f to %.2f m from the wall line'%(u[-1],(wl_-ed).min(),(wl_-ed).max()))
print('kerb against the wall by JL Records: %.0f m (span of the old one along the wall: %.0f m)'%(w.length,a1-a0))
print('writing');save(W,f'{D}/west_lafayette.kn5');save(L,f'{D}/lap.kn5');save(F,f'{D}/freeroam.kn5')
json.dump(dict(medians=[list(h.exterior.coords) for h in isl],state=[list(g.exterior.coords) for g in getattr(COR,'geoms',[COR])]),open('data/lapcut.json','w'))
print('done: shared file = lap version, freeroam.kn5 keeps the old medians, curbs, sidewalks and kerbs')
