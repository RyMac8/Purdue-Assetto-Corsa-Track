"""Step 4: terrain + roads + bridges + barriers -> KN5 and the Assetto Corsa track folder in build/."""
from common import *
import io,shutil,struct,sys
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely import contains_xy,prepare,distance,points
from scipy.spatial import Delaunay,cKDTree
from scipy.ndimage import gaussian_filter as GF,map_coordinates
from PIL import Image,ImageDraw
sys.path.insert(0,'scripts');from kn5write import KN5
import edges as ED,pave as PV,river as RV
NAME='west_lafayette';rng=np.random.default_rng(1)
t=np.load(os.environ.get('TERRAIN','data/terrain.npz'));ground,LEV=RV.carve(t['ground'])
WID=json.load(open('data/widths.json')) if os.path.exists('data/widths.json') else {}
def samp(g,p): p=np.asarray(p).reshape(-1,2);return map_coordinates(g,[p[:,1]-Y0-.5,p[:,0]-X0-.5],order=1,mode='nearest')
def default_w(w):
    g=w['tags'];h=g['highway'];one=g.get('oneway')=='yes';n=int(g.get('lanes','0').split(';')[0] or 0)
    if h=='service': return 7.
    if 'link' in h: return 5.5*max(n,1) if n<2 else 3.6*n+.6
    if n: return max(3.5*n+.6,5.5)
    return 7.5 if one else 8.5
area=Polygon(BND).buffer(70).intersection(box(X0+5,Y0+5,X1-5,Y1-5));bpoly=Polygon(BND)
W=[];deg={}
for w in ways():
    if not LineString(w['g']).intersects(area): continue
    k=WID.get(str(w['id']));w['w']=k['w'] if k else default_w(w);w['off']=k['off'] if k else 0.
    w['bridge']=w['tags'].get('bridge')=='yes';w['var']=ED.has(w['id']) and not w['bridge']
    L_=float(np.linalg.norm(np.diff(w['g'],axis=0),axis=1).sum());w['mid']=(lambda s,i=w['id']:sum(ED.lr(i,s))/2) if w['var'] else (lambda s,o=w['off']:np.full(np.shape(s),o)*1.);w['cum']=np.r_[0,np.cumsum(np.linalg.norm(np.diff(w['g'],axis=0),axis=1))]
    w['bridge']=w['tags'].get('bridge')=='yes';W.append(w)
    for i,n in enumerate(w['nodes']): deg.setdefault(n,[]).append((w,w['g'][i],i in(0,len(w['nodes'])-1)))
def nrm(g,i):
    f=g[min(i+1,len(g)-1)]-g[max(i-1,0)];f=f/(np.linalg.norm(f)+1e-9);return np.array([-f[1],f[0]])
shift={}
for n,l in deg.items():                              # one agreed shift per junction: satisfies every street meeting there
    if len(l)<2: continue
    A=[nrm(w['g'],w['nodes'].index(n)) for w,_,_ in l]+[np.array([.25,0]),np.array([0,.25])];B=[float(w['mid'](w['cum'][w['nodes'].index(n)])) for w,_,_ in l]+[0,0]
    shift[n]=np.linalg.lstsq(np.array(A),np.array(B),rcond=None)[0]
for w in W:
    l=LineString(w['g']);cum=np.r_[0,np.cumsum(np.linalg.norm(np.diff(w['g'],axis=0),axis=1))]
    d=np.unique(np.r_[cum,np.arange(0,l.length,6.)]);d=d[np.r_[True,np.diff(d)>.3]];p=np.array([l.interpolate(q).coords[0] for q in d]);o=np.array([nrm(p,i) for i in range(len(p))])*w['mid'](d)[:,None]
    for i,n in enumerate(w['nodes']):
        if n in shift: k=np.clip(1-np.abs(d-cum[i])/18,0,1)[:,None];k=k*k*(3-2*k);o=o*(1-k)+shift[n]*k
    w['c']=p+o
for n,l in deg.items(): deg[n]=[(w,p+shift.get(n,0),e) for w,p,e in l]
# ---- road outline
gw=[w for w in W if not w['bridge']];bw=[w for w in W if w['bridge']]
bn={n for w in bw for n in(w['nodes'][0],w['nodes'][-1])}
parts=[ED.poly(w) if w['var'] else LineString(w['c']).buffer(w['w']/2,cap_style='flat',join_style='round') for w in gw]
for n,l in deg.items():
    l2=[a for a in l if not a[0]['bridge']]
    if len(l2)>1 and n not in bn: parts.append(Point(l2[0][1]).buffer(min(a[0]['w'] for a in l2)/2-.15))
road=unary_union(parts).buffer(.8).buffer(-.8)
fil=[]
for n,l in deg.items():
    arms=sum(1 if e else 2 for w,p,e in l if not w['bridge'])
    if arms>2 and n not in bn and not all(w['tags'].get('oneway')=='yes' for w,p,e in l):
        c=Point(l[0][1]).buffer(16);q=road.intersection(c);fil.append(q.buffer(4.5).buffer(-4.5).intersection(Point(l[0][1]).buffer(13)))
road=unary_union([road]+fil).buffer(0).intersection(area).simplify(.08)
road=unary_union([Polygon(p.exterior,[r for r in p.interiors if Polygon(r).area>6]) for p in getattr(road,'geoms',[road]) if p.area>20])
# ---- strips between carriageways, turn lanes and junction corners that are really pavement join the road, so no grass lies on it
gap=road.buffer(5.5).buffer(-5.5).difference(road.buffer(.05)).intersection(area);add_=[];kept=0
for p in getattr(gap,'geoms',[gap]):
    if p.geom_type!='Polygon' or p.area<.5: continue
    cells=[q for q in getattr(p,'geoms',[p])] if p.area<60 else [c for x in np.arange(np.floor(p.bounds[0]/6)*6,p.bounds[2],6) for y in np.arange(np.floor(p.bounds[1]/6)*6,p.bounds[3],6) for c in [p.intersection(box(x,y,x+6,y+6))] if c.area>.2]
    for c in cells:
        x0,y0,x1,y1=c.bounds;a,b=np.meshgrid(np.arange(x0+.2,x1,.4),np.arange(y0+.2,y1,.4));m=contains_xy(c,a.ravel(),b.ravel());v=PV.at(a.ravel()[m],b.ravel()[m]).mean() if m.any() else 1.
        if v>.55 or p.area<3: add_.append(c.buffer(.12))
        else: kept+=c.area
print('paved strips joined to the road: %.0f m2, real grass medians and corners left: %.0f m2'%(sum(a.area for a in add_),kept))
road=unary_union([road]+add_).buffer(.4).buffer(-.8).buffer(.4).simplify(.08);road=unary_union([Polygon(p.exterior,[r for r in p.interiors if Polygon(r).area>6]) for p in getattr(road,'geoms',[road]) if p.area>20])
from lanes import CIRCLES,ADD,ISLAND
disc=unary_union([Point(x,y).buffer(r,64) for x,y,r in CIRCLES]);road=unary_union([road]+[Polygon(p).buffer(.05) for p in ADD]+[Point(x,y).buffer(r+4,64) for x,y,r in CIRCLES]).buffer(.5).buffer(-.5).difference(disc).difference(unary_union([Polygon(p).buffer(-.3).buffer(.3) for p in ISLAND])).simplify(.06)
road=unary_union([p for p in getattr(road,'geoms',[road]) if p.area>20])
# ---- medians: small nicks in their edges (where two pieces of a street meet) are closed, so the curbs run even
nick=0.;ps=[]
for p in getattr(road,'geoms',[road]):
    rs=[]
    for r in p.interiors:
        h=Polygon(r);k=h.buffer(8.).buffer(-8.).union(h).intersection(Polygon(p.exterior).buffer(-.5)) if h.area<6000 else h
        k=k if k.geom_type=='Polygon' and k.area-h.area<25 else h;nick+=k.area-h.area;rs.append(k)
    ps.append(Polygon(p.exterior).difference(unary_union(rs)) if rs else p)
road=unary_union(ps);print('nicks closed in median edges: %.0f m2'%nick)
# ---- roads passing under a bridge: LiDAR can't see there, so carry the height straight through from either side
under=[]
for b in bw:
    dk=LineString(b['c']).buffer(b['w']/2+5,cap_style='flat')
    for w in gw:
        l=LineString(w['c'])
        if {w['nodes'][0],w['nodes'][-1]}&{b['nodes'][0],b['nodes'][-1]} or not l.crosses(LineString(b['c'])): continue
        under.append((w,dk))
corr=unary_union([LineString(w['c']).buffer(w['w']/2+1.5,cap_style='flat').intersection(dk.buffer(6)) for w,dk in under]) if under else Polygon()
print('roads under bridges:',sorted({w['name'] for w,_ in under}))
# ---- the corrected outline: corners and curbs followed on the 2023 aerial photo, the driver's own marks and parking lanes drawn by hand
if os.path.exists('scripts/outline.json'):
    q_=unary_union([Polygon(r[0],r[1:]).buffer(0) for r in json.load(open('scripts/outline.json'))]);print('street outline from outline.json: %.0f m2 instead of %.0f m2'%(q_.area,road.area));road=q_
import scarp as WL;road=road.difference(WL.strip());road=unary_union([p for p in getattr(road,'geoms',[road]) if p.area>20])                    # two streets at different heights stay apart, also where a paved sidewalk lies between them
import pickle as _pk;_pk.dump(road,open('data/road_precut.pkl','wb'))          # for 02b_pits: the street outline before banks are cut
if os.environ.get('PRECUT'): raise SystemExit('street outline only')
# ---- cut out banks: no real street here is steeper than 22%, so steeper ground inside the outline is a bank between roads
# a cell is bank when the ground is steep on both sides of it (slope) or drops to a neighbour (wall); flat road right beside a wall is kept
from scipy.ndimage import median_filter
T0=median_filter(np.nan_to_num(ground,nan=float(np.nanmin(ground))),3);st=np.zeros(T0.shape,bool)
for ax in(0,1):
    f_=np.abs(np.roll(T0,-1,ax)-T0);b_=np.abs(T0-np.roll(T0,1,ax));st|=(np.minimum(f_,b_)>.22)|(np.maximum(f_,b_)>.45)
import scarp as WL
gy,gx=np.mgrid[Y0+.5:Y1,X0+.5:X1];prepare(road);st&=contains_xy(road,gx.ravel(),gy.ravel()).reshape(gx.shape)&~contains_xy(corr,gx.ravel(),gy.ravel()).reshape(gx.shape)&~contains_xy(WL.zone(),gx.ravel(),gy.ravel()).reshape(gx.shape)          # beside a measured wall both streets keep their curbs
from scipy.ndimage import label
lb,nl_=label(st);sz=np.bincount(lb.ravel());cells=np.argwhere(st&(sz[lb]>=6))
if len(cells):
    bank=unary_union([box(X0+c-.1,Y0+r-.1,X0+c+1.1,Y0+r+1.1) for r,c in cells]).buffer(.15).simplify(.25);cutA=road.intersection(bank).area
    road=road.difference(bank).buffer(-.9).buffer(.9).simplify(.08);road=unary_union([p for p in getattr(road,'geoms',[road]) if p.area>60]);print('banks removed from road outline: %.0f m2'%cutA)
# ---- the sunken lane off Wiggins Street: straight edges between its two retaining walls
import cut as CUT
CC=CUT.shape();road,lane_=CUT.outline(road,CC);print('sunken lane: %.0f m2 with straight edges'%lane_.area)
# ---- road heights: average only LiDAR points that lie on the road, so verges don't bleed in
gy,gx=np.mgrid[Y0+.5:Y1,X0+.5:X1];prepare(road);mask=contains_xy(road.buffer(-.3),gx.ravel(),gy.ravel()).reshape(gx.shape)
def rz(sg):
    S=GF(np.where(mask,t['gsum'],0),sg,truncate=3);C=GF(np.where(mask,t['gcnt'],0),sg,truncate=3);return S,C
S,C=rz(2.);S2,C2=rz(5.);R=np.where(C>.15,S/np.maximum(C,1e-9),np.where(C2>.03,S2/np.maximum(C2,1e-9),ground))
# average only points at a similar height, so two roads either side of a retaining wall don't blend into each other
from scipy.ndimage import median_filter,distance_transform_edt as EDT
cellmean=np.where(t['gcnt']>0,t['gsum']/np.maximum(t['gcnt'],1),0);cw=np.where(mask,np.minimum(t['gcnt'],6),0).astype(float);inroad=contains_xy(road,gx.ravel(),gy.ravel()).reshape(gx.shape)
def similar(A,ref,sel,sg,sz,wgt):
    r,c=np.where(sel);z0=ref[r,c];n=np.zeros(len(r));q=np.zeros(len(r));M=int(3*sg)
    for dy in range(-M,M+1):
        for dx in range(-M,M+1):
            g=np.exp(-(dx*dx+dy*dy)/(2*sg*sg))
            if g<.012: continue
            rr=np.clip(r+dy,0,A.shape[0]-1);cc=np.clip(c+dx,0,A.shape[1]-1);a=A[rr,cc];ww=g*wgt[rr,cc]*np.exp(-((a-z0)/sz)**2/2);q+=ww*a;n+=ww
    return np.where(n>.3,q/np.maximum(n,1e-9),z0)
def spread(R):
    '''carry road heights 4 m past the road edge, so edge points never pick up the ground beside it'''
    dd,ix=EDT(~inroad,return_indices=True);o=R.copy();m=(dd>0)&(dd<4.5);o[m]=R[ix[0][m],ix[1][m]]
    for sg in(1,-1):                                                              # beside a measured wall each side takes the height of its own street
        q=SIDE==sg
        if (q&inroad).any(): d2,i2=EDT(~(q&inroad),return_indices=True);m=q&(d2>0)&(d2<6.);o[m]=R[i2[0][m],i2[1][m]]
    return o
SIDE=np.zeros(R.shape,'i1')
for c_,N_,_s in WL.faces():
    d_,k_=cKDTree(c_).query(np.column_stack([gx.ravel(),gy.ravel()]),distance_upper_bound=5.);q_=np.flatnonzero(np.isfinite(d_));o_=((np.column_stack([gx.ravel()[q_],gy.ravel()[q_]])-c_[k_[q_]])*N_[k_[q_]]).sum(1);e_=np.sqrt(np.maximum(d_[q_]**2-o_**2,0))<.7;SIDE.ravel()[q_[e_]]=np.where(o_[e_]>=0,1,-1)
def own(p):
    '''points close to a wall read their height a little further into their own street, so the other level never mixes in'''
    p=np.array(p,float)
    for c_,N_,_s in WL.faces():
        d_,k_=cKDTree(c_).query(p,distance_upper_bound=4.);m_=np.flatnonzero(np.isfinite(d_));k_=k_[m_];o_=((p[m_]-c_[k_])*N_[k_]).sum(1);e_=np.sqrt(np.maximum(d_[m_]**2-o_**2,0))<.7;m_,k_,o_=m_[e_],k_[e_],o_[e_];p[m_]+=N_[k_]*(np.where(o_>=0,1.,-1.)*np.clip(1.6-np.abs(o_),0,None))[:,None]
    return p
ref=median_filter(ground,5);R=R.copy();R[inroad]=similar(cellmean,ref,inroad,2.,.45,cw);R=CUT.level(R,gx,gy,CC);R=spread(R)
T=GF(ground,.8)
if under:
    decks=unary_union([dk for _,dk in under]);new=np.zeros_like(R);wt=np.zeros_like(R)
    for w in {id(w):w for w,_ in under}.values():
        l=LineString(w['c']);hit=l.intersection(decks);ls=[g for g in getattr(hit,'geoms',[hit]) if g.length>0]
        a=min(l.project(Point(q)) for g in ls for q in(g.coords[0],g.coords[-1]));b=max(l.project(Point(q)) for g in ls for q in(g.coords[0],g.coords[-1]))
        a-=3;b+=3;c=decks.buffer(4).intersection(l.buffer(w['w']/2+3,cap_style='flat'));x0,y0,x1,y1=c.bounds
        iy,ix=np.where((gx>x0)&(gx<x1)&(gy>y0)&(gy<y1));p=np.column_stack([gx[iy,ix],gy[iy,ix]]);m=contains_xy(c,p[:,0],p[:,1]);iy,ix,p=iy[m],ix[m],p[m]
        pp=points(p);d=np.array([l.project(q) for q in pp]);near=np.array([l.interpolate(q).coords[0] for q in d])
        # neighbouring pieces of the same road are used when the bridge reaches past this piece's end
        def h(s0,sg):
            q=l.interpolate(np.clip(s0,0,l.length)).coords[0]
            if 0<=s0<=l.length: return samp(R,q)[0]
            g=np.array(l.coords);f=(g[0]-g[1]) if s0<0 else (g[-1]-g[-2]);f/=np.linalg.norm(f);return samp(R,np.array(q)+f*abs(s0-np.clip(s0,0,l.length)))[0]
        ha,hb=h(a,-1),h(b,1);f=np.clip((d-a)/(b-a),0,1);z=ha+(hb-ha)*f;ww=np.exp(-(np.hypot(*(p-near).T)/(w['w']/2))**2);new[iy,ix]+=z*ww;wt[iy,ix]+=ww;print('  under bridge: %s %d, %.1f m long, %.2f -> %.2f m'%(w['name'],w['id'],b-a,ha-Z0,hb-Z0))
    m=wt>0;R0=R.copy();R[m]=new[m]/wt[m];k=GF(m.astype(float),1.2);R=np.where(m,GF(R,1.)*(1-k)+R*k,R);T=np.where(m,R,T)
off_=np.abs(R-median_filter(ground,9))[inroad&~contains_xy(corr.buffer(8),gx.ravel(),gy.ravel()).reshape(gx.shape)];print('road height against the measured ground: 99.9%% within %.2f m, largest %.2f m'%(np.nanpercentile(off_,99.9),np.nanmax(off_)));assert np.nanmax(off_)<9,'road far from the ground'
# ---- calm only the spots too sharp for a low race car; everything else keeps its measured shape
R00=R.copy();KMAX=.016;one=inroad.astype(float)
for it in range(10):
    sh=np.zeros_like(R)
    for dy,dx,ds in((0,2,2.),(2,0,2.),(2,2,2.83),(2,-2,2.83)):
        a=np.roll(R,(dy,dx),(0,1));b=np.roll(R,(-dy,-dx),(0,1));okk=inroad&np.roll(inroad,(dy,dx),(0,1))&np.roll(inroad,(-dy,-dx),(0,1));sh=np.maximum(sh,np.where(okk&(np.abs(a-b)<1.6),np.abs(a+b-2*R)/ds**2,0))
    bad=sh>KMAX
    if not bad.any(): break
    f=np.clip(GF(bad.astype(float),2.5)*6,0,1)*inroad;sel=f>.02;S_=R.copy();S_[sel]=similar(R,R,sel,2.5,.8,one);R=spread(R*(1-f)+S_*f)
ch=np.abs(R-R00)[inroad];print('road calmed: %.1f%% of road area changed by over 1 cm, %.2f%% by over 5 cm, largest %.0f cm'%((ch>.01).mean()*100,(ch>.05).mean()*100,ch.max()*100))
# ---- points and triangulation
def dens(line,s):
    n=max(3,int(np.ceil(line.length/s)));return np.array([line.interpolate(i/n,normalized=True).coords[0] for i in range(n)])
polys=list(getattr(road,'geoms',[road]));edge=np.vstack([np.vstack([dens(r,1.) ]) for p in polys for r in [p.exterior,*p.interiors]])
edge=np.vstack([edge]+[np.array(r.coords)[:-1] for p in polys for r in [p.exterior,*p.interiors]]);edge=edge[np.unique(np.round(edge/.3),axis=0,return_index=True)[1]]
ekd=cKDTree(edge)
def grid(s,reg,clear):
    a=np.arange(X0,X1,s);b=np.arange(Y0,Y1,s*.866);p=np.array([(x+(j%2)*s/2,y) for j,y in enumerate(b) for x in a])+rng.uniform(-.05,.05,(len(a)*len(b),2))
    p=p[contains_xy(reg,p[:,0],p[:,1])];return p[ekd.query(p)[0]>clear]
ring=dens(area.exterior,6.)
vl=road.buffer(.6);verge=np.vstack([dens(r,1.6) for p in getattr(vl,'geoms',[vl]) for r in [p.exterior,*p.interiors]]);verge=verge[contains_xy(area.buffer(-.5),verge[:,0],verge[:,1])&(ekd.query(verge)[0]>.52)]
ze=samp(spread(R),own(verge));zt=samp(T,verge);flat=np.abs(zt-ze)<.45;verge,ze,zt=verge[flat],ze[flat],zt[flat];pv_=PV.at(verge[:,0],verge[:,1],.7);vz=np.where(pv_>.6,np.clip(zt,ze+.015,ze+.04),np.clip(zt,ze+.09,ze+.16));k_=cKDTree(edge)
wp,wz=CUT.walls(CC,lambda q:samp(R,q),lambda q,c:(k_.query(q)[0]>c)&~contains_xy(road,q[:,0],q[:,1]));
for c_,N_,_s in WL.faces():                                                        # upright step in the ground: two rows of points, 10 cm either side of the wall face
    from scipy.ndimage import gaussian_filter1d as _g1
    lv=lambda o:_g1(ground[np.clip((c_[:,1]+N_[:,1]*o-Y0).astype(int),0,ground.shape[0]-1),np.clip((c_[:,0]+N_[:,0]*o-X0).astype(int),0,ground.shape[1]-1)],2.5,mode='nearest')
    for o_ in(.1,-.1):
        q_=c_+N_*o_;m_=(k_.query(q_)[0]>.3)&~contains_xy(road,q_[:,0],q_[:,1]);wp=np.vstack([wp,q_[m_]]);wz=np.r_[wz,lv(.9 if o_>0 else -.9)[m_]]
        if (~m_).any(): print('wall points left out beside the road edge:',int((~m_).sum()),'of',len(m_))
k_=cKDTree(wp).query(verge)[0]>.75;verge,ze,zt,vz=verge[k_],ze[k_],zt[k_],vz[k_];ekd=cKDTree(np.vstack([edge,verge,wp]));print('wall top points',len(wp))
inner=grid(1.9,road,1.02);outer=grid(4.,area.buffer(-2).difference(road.buffer(1.2)),1.6)
pts=np.vstack([edge,inner,outer,ring,wp,verge]);kind=np.r_[np.ones(len(edge)+len(inner)),np.zeros(len(outer)+len(ring)+len(wp)+len(verge))]
tri=Delaunay(pts).simplices;cen=pts[tri].mean(1)
isr=contains_xy(road,cen[:,0],cen[:,1]);keep=contains_xy(area,cen[:,0],cen[:,1]);z=np.where(kind>0,samp(R,own(pts)),samp(T,pts))-Z0;z[len(pts)-len(verge):]=vz-Z0;z[len(pts)-len(verge)-len(wp):len(pts)-len(verge)]=wz-Z0
def strip(L,w,s=2.):
    l=LineString(L);n=max(2,int(l.length/s));d=np.linspace(0,l.length,n+1);c=np.array([l.interpolate(q).coords[0] for q in d])
    f=np.gradient(c,axis=0);f/=np.linalg.norm(f,axis=1)[:,None];nl=np.column_stack([-f[:,1],f[:,0]]);return d,c,nl
# ---- bridge shapes
DS=GF(t['dsum'],2.);DC=GF(t['dcnt'],2.);rep=[];brs=[];deckpts=[];allb=unary_union([LineString(w['c']).buffer(w['w']/2) for w in bw]) if bw else Polygon()
for j,w in enumerate(bw):
    l=LineString(w['c']).intersection(area)
    if l.is_empty or l.geom_type!='LineString' or l.length<4: continue
    c0=np.array(l.coords);on=[False,False]
    for z_,(nd,e) in enumerate(((w['nodes'][0],c0[0].copy()),(w['nodes'][-1],c0[-1].copy()))):
        dirv=(c0[0]-c0[1]) if z_==0 else (c0[-1]-c0[-2]);dirv=dirv/np.linalg.norm(dirv);best=None
        for q,_,_ in deg.get(nd,[]):
            if q['bridge']: continue
            g=q['c'] if q['nodes'][0]==nd else q['c'][::-1] if q['nodes'][-1]==nd else None
            if g is None or np.hypot(*(g[0]-e))>3: continue
            v=LineString(g).interpolate(min(10,LineString(g).length)).coords[0]-g[0];cs=v@dirv/(np.linalg.norm(v)+1e-9)
            if best is None or cs>best[0]: best=(cs,g)
        if best and best[0]>.7:
            g=LineString(best[1]);ext=np.array([g.interpolate(q).coords[0] for q in(4,7,10) if q<=g.length])
            if len(ext): c0=np.vstack([ext[::-1],c0]) if z_==0 else np.vstack([c0,ext]);on[z_]=True
    d,c,nl=strip(c0,w['w']);tot=d[-1];h0,h1=samp(R,c0[0])[0],samp(R,c0[-1])[0]
    dc=samp(DC,c);dz=samp(DS,c)/np.maximum(dc,1e-9);ok=(dc>.1)&(d>6)&(d<tot-6)
    if not on[0] and ok.any(): h0=dz[ok][0]
    if not on[1] and ok.any(): h1=dz[ok][-1]
    prof=np.interp(d,np.r_[0,d[ok],tot],np.r_[h0,dz[ok],h1]);sm=GF(prof,1.5,mode='nearest');e_=np.clip(np.minimum(d,tot-d)/5,0,1);prof=sm*e_+prof*(1-e_)+.012*e_-Z0;H=w['w']/2
    # at each end the deck takes the road's own sideways slope, fading to level over 12 m
    tl=[(samp(R,c[q]+nl[q]*H*.9)[0]-samp(R,c[q]-nl[q]*H*.9)[0])/1.8 if on[k] else 0. for k,q in((0,0),(1,-1))]
    tilt=np.clip(tl[0],-.05*H,.05*H)*np.clip(1-d/12,0,1)+np.clip(tl[1],-.05*H,.05*H)*np.clip(1-(tot-d)/12,0,1);brs.append((j,w,d,c,nl,tot,prof,tilt,H,ok))
# keep road and ground just below every deck, so nothing pokes up through it
for j,w,d,c,nl,tot,prof,tilt,H,ok in brs:
    l=LineString(c);i=np.where(contains_xy(l.buffer(H+4.5,cap_style='flat'),pts[:,0],pts[:,1]))[0];s=np.array([l.project(q) for q in points(pts[i])]);q=np.column_stack([np.interp(s,d,c[:,k]) for k in(0,1)]);n=np.column_stack([np.interp(s,d,nl[:,k]) for k in(0,1)])
    o=((pts[i]-q)*n).sum(1);hd=np.interp(s,d,prof)+np.interp(s,d,tilt)*np.clip(o/H,-1,1);e=np.clip(np.minimum(s,tot-s)/2.5,0,1);rd=kind[i]>0
    lim=hd-np.where(rd,.03,.10)*e;hit=(z[i]>lim)&(z[i]<hd+2)&(np.abs(o)<H+np.where(rd,2.1,4.5));z[i[hit]]=lim[hit]
V=np.column_stack([pts[:,0],z,-pts[:,1]])
def orient(tri,V):
    a,b,c=V[tri[:,0]],V[tri[:,1]],V[tri[:,2]];n=np.cross(b-a,c-a);f=n[:,1]<0;tri=tri.copy();tri[f]=tri[f][:,::-1];n[f]*=-1;return tri,n
tri,fn=orient(tri,V);N=np.zeros_like(V)
for i in range(3): np.add.at(N,tri[:,i],fn)
N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
# ---- textures
from kn5write import dds
import ground as GR
def noise(base,amp,n=512):
    a=np.zeros((n,n))
    for s,k in((0,1.),(1,.8),(6,.5),(30,.6)):
        q=rng.normal(size=(n,n));q=GF(q,s,mode='wrap') if s else q;a+=k*q/q.std()
    return Image.fromarray(np.clip(np.array(base)[None,None]+amp*a[...,None],0,255).astype('uint8'))
K=KN5();K.texture('asphalt.dds',dds(noise((92,92,94),9)));K.texture('concrete.dds',dds(noise((168,165,158),7)))
b=Image.new('RGB',(64,64),(235,235,235));ImageDraw.Draw(b).rectangle((0,0,31,63),fill=(200,30,35));K.texture('barrier.dds',dds(b))
mr=K.material('asphalt','asphalt.dds',ksAmbient=.42,ksDiffuse=.38,ksSpecular=.12);mc=K.material('concrete','concrete.dds',ksAmbient=.5,ksDiffuse=.4);mb=K.material('barrier','barrier.dds')
CH=200.;TX=1024
def add(sel,pre,mat,uvf):
    s=tri[sel];cc=np.floor((pts[s].mean(1)-[X0,Y0])/CH).astype(int);n=0
    for c in np.unique(cc,axis=0):
        q=s[(cc==c).all(1)];u,i=np.unique(q,return_inverse=True);i=i.reshape(-1,3);m,uv=(mat,uvf(pts[u])) if mat is not None else uvf(c,pts[u]);K.mesh(f'1{pre}_{c[0]}_{c[1]}',V[u],N[u],uv,i,m);n+=len(q)
    return n
K.texture('d_grass.dds',dds(GR.detail('grass')));K.texture('d_pave.dds',dds(GR.detail('pave')));K.texture('m_road.dds',dds(Image.new('RGB',(16,16),(0,255,0))))
K.texture('d_none.dds',dds(Image.new('RGB',(16,16),(0,0,0))))            # the shader adds the 3rd and 4th layers on top: black = nothing
ML=dict(shader='ksMultilayer',multR=.55,multG=.5,magicMult=2.4)
def terr(c,p):
    x,y=X0+c[0]*CH,Y0+c[1]*CH;n=f'ground_{c[0]}_{c[1]}.dds'
    if n not in K.have:
        im,g=GR.ground(x-4,y-4);K.texture(n,dds(im));q=np.zeros((TX,TX,3),'u1');q[...,0]=g*255;q[...,1]=255-q[...,0];K.texture('m_'+n,dds(Image.fromarray(q).resize((512,512),Image.BOX)))
    return K.material(n[:-4],[n,'m_'+n]+['d_grass.dds','d_pave.dds','d_none.dds','d_none.dds'],ksAmbient=.40,ksDiffuse=.40,**ML),np.column_stack([(p[:,0]-x+4)/GR.CH,1-(p[:,1]-y+4)/GR.CH])
def roadm(c,p):
    x,y=X0+c[0]*CH,Y0+c[1]*CH;n=f'road_{c[0]}_{c[1]}.dds'
    if n not in K.have: K.texture(n,dds(GR.roadpic(x-4,y-4,lambda a,b:contains_xy(road,a,b))))
    return K.material(n[:-4],[n,'m_road.dds']+['d_grass.dds','d_pave.dds','d_none.dds','d_none.dds'],ksAmbient=.40,ksDiffuse=.40,ksSpecular=.04,**ML),np.column_stack([(p[:,0]-x+4)/GR.CH,1-(p[:,1]-y+4)/GR.CH])
nr=add(isr&keep,'ROAD',None,roadm);steep=(fn[:,1]/(np.linalg.norm(fn,axis=1)+1e-12)<.62)&~isr&contains_xy(road.buffer(5),cen[:,0],cen[:,1]);pav=~isr&(PV.at(cen[:,0],cen[:,1],.6)>.5);ng=add(~isr&keep&~steep&~pav,'GRASS',None,terr);npv=add(pav&keep&~steep,'PAVED',None,terr);print('paved ground outside the streets: %.0f m2'%(np.linalg.norm(fn[pav&keep],axis=1).sum()/2))
w_=tri[steep&keep]
if len(w_):
    a=V[w_].reshape(-1,3);f_=fn[steep&keep];f_=f_/(np.linalg.norm(f_,axis=1)[:,None]+1e-12);h_=np.column_stack([f_[:,2],-f_[:,0]]);h_/=np.linalg.norm(h_,axis=1)[:,None]+1e-9;q_=np.repeat(h_,3,0);uv_=np.column_stack([(a[:,[0,2]]*q_).sum(1)*.3,-a[:,1]*.3])
    for i0 in range(0,len(a),30000): K.mesh(f'1GRASS_bank{i0}',a[i0:i0+30000],np.repeat(f_,3,0)[i0:i0+30000],uv_[i0:i0+30000],np.arange(len(a[i0:i0+30000])).reshape(-1,3),mc)
if len(w_):
    sh_=np.repeat(f_[:,1]<.5,3);b_=a[sh_]                                  # the car body only hits WALL surfaces, so the steep part gets an unseen copy of that kind
    for i0 in range(0,len(b_),30000): K.mesh(f'1WALL_bank{i0}',b_[i0:i0+30000],np.repeat(f_,3,0)[sh_][i0:i0+30000],np.zeros((len(b_[i0:i0+30000]),2)),np.arange(len(b_[i0:i0+30000])).reshape(-1,3),mc,False)
print('retaining wall faces',len(w_))
# ---- bridges
def ribbon(name,a,b,mat,vis=True,both=False,us=.25):
    """quad strip between two 3D polylines"""
    n=len(a);v=np.vstack([a,b]);q=np.array([[i,i+1,n+i+1,n+i] for i in range(n-1)]);tr=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]])
    if both: ribbon(name+'b',b,a,mat,vis,False,us)
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]*us;h=np.linalg.norm(a-b,axis=1).mean()*us
    uv=np.vstack([np.column_stack([L,np.zeros(n)]),np.column_stack([L,np.full(n,h)])]);f=np.cross(v[tr[0][1]]-v[tr[0][0]],v[tr[0][2]]-v[tr[0][0]]);f/=np.linalg.norm(f)+1e-9
    K.mesh(name,v,np.tile(f,(len(v),1)),uv,tr,mat,vis)
g3=lambda p,h:np.column_stack([p[:,0],h,-p[:,1]])
for j,w,d,c,nl,tot,prof,tilt,H,ok in brs:
    lft=c+nl*H;rgt=c-nl*H;pl=prof+tilt;pr=prof-tilt
    rep.append((w['name'],round(tot),'deck pts' if ok.sum()>2 else 'interpolated','clear over ground %.1f m'%np.max(prof+Z0-samp(T,c))))
    ribbon(f'1ROAD_bridge{j}',g3(rgt,pr),g3(lft,pl),mr)
    ribbon(f'deckunder{j}',g3(lft,prof-.9),g3(rgt,prof-.9),mc);deckpts.append((c,prof,H))
    for s,e in(('l',lft),('r',rgt)):
        o=w['c'];mid=e[len(e)//2]+(e[len(e)//2]-c[len(c)//2])/H*.6
        if contains_xy(allb,*mid): continue                          # neighbour deck touches here, no parapet
        use=~(((d<14)|(d>tot-14))&contains_xy(road.buffer(-.5),e[:,0],e[:,1]))   # no guard wall where the approach road is wider than the deck
        i0=np.where(use)[0]
        if len(i0)>2: g=slice(i0[0],i0[-1]+1);t_,b2=g3(e,prof+.9)[g],g3(e,prof-.9)[g];ribbon(f'parapet{j}{s}',t_,b2,mc,True,True);ribbon(f'1WALL_par{j}{s}',*((b2,t_) if s=='l' else (t_,b2)),mc,False)   # unseen solid face looks at the road
# ---- barriers: invisible wall round the boundary, red/white blocks where roads are cut
rb=LineString([*BND,BND[0]]);d=np.arange(0,rb.length,3.);c=np.array([rb.interpolate(q).coords[0] for q in d]);c=np.vstack([c,c[:1]])
lo=samp(T,c)-Z0-3;hi=samp(T,c)-Z0+6
for q,pr,H in deckpts:
    dd,ii=cKDTree(q).query(c);m=dd<H+6;hi[m]=np.maximum(hi[m],pr[ii[m]]+6)
ccw=Polygon(c).exterior.is_ccw
for k in range(0,len(c)-1,60): t_,b2=g3(c[k:k+61],hi[k:k+61]),g3(c[k:k+61],lo[k:k+61]);ribbon(f'1WALL_edge{k//60}',*((t_,b2) if ccw else (b2,t_)),mb,False)
full=unary_union([road]+[LineString(w['c']).buffer(w['w']/2,cap_style='flat') for w in bw]);cut=rb.intersection(full.buffer(.8));warn=[];nb=0
for s in getattr(cut,'geoms',[cut]):
    if s.geom_type!='LineString' or s.length<1: continue
    if not any(LineString(w['c']).intersects(s.buffer(.3)) for w in W): warn.append((round(s.length,1),[round(q) for q in s.centroid.coords[0]]))
    dd,cc,nl=strip(np.array(s.coords),1,1.5);h=samp(R,cc)-Z0
    for q,pr,H in deckpts:
        a,i=cKDTree(q).query(cc);m=a<H+3;h[m]=pr[i[m]]
    for sg in(-.3,.3): ribbon(f'block{nb}{"ab"[sg>0]}',g3(cc+nl*sg,h+1.),g3(cc+nl*sg,h-.3),mb,True,True,.5)
    ribbon(f'block{nb}t',g3(cc-nl*.3,h+1.),g3(cc+nl*.3,h+1.),mb,True,True,.5);nb+=1
# ---- spawn and timing objects (boathouse end of Brown Street)
bl=LineString(ll([(40.422788,-86.898289),(40.422778,-86.89769),(40.422767,-86.897637),(40.422735,-86.897596),(40.42200,-86.89760),(40.42200,-86.89930)]))
def at(s,side=0.,up=.1):
    p=np.array(bl.interpolate(s).coords[0]);q=np.array(bl.interpolate(s+.5).coords[0])-p;q/=np.linalg.norm(q);p=p+np.array([-q[1],q[0]])*side;return (p[0],float(samp(R,p)[0]-Z0+up),-p[1]),(q[0],-q[1])
for i in range(4):
    for o in('AC_PIT_','AC_START_'): K.dummy(f'{o}{i}',*at(30-i*7))
K.dummy('AC_HOTLAP_START_0',*at(60))
for s,x in(('L',5.),('R',-5.)): K.dummy(f'AC_TIME_0_{s}',*at(190,x,.5))
# ---- write the track folder
o=os.environ.get('OUT','build')+f'/{NAME}';[os.makedirs(o+q,exist_ok=True) for q in('/data','/ui','/ai')];K.save(f'{o}/{NAME}.kn5',NAME)
sf=[('ROAD',1.,1,0),('PAVED',.97,1,0),('GRASS',.6,0,.3)]       # WALL is built into the game; naming it here makes it non-solid
open(o+'/data/surfaces.ini','w').write(''.join(f'[SURFACE_{i}]\nKEY={k}\nFRICTION={f}\nDAMPING={.1 if k=="GRASS" else 0}\nWAV={"grass.wav" if k=="GRASS" else ""}\nWAV_PITCH=0\nFF_EFFECT=NULL\nDIRT_ADDITIVE={dr}\nBLACK_FLAG_TIME=0\nIS_VALID_TRACK={v}\nSIN_HEIGHT=0\nSIN_LENGTH=0\nIS_PITLANE=0\nVIBRATION_GAIN=0\nVIBRATION_LENGTH=0\n\n' for i,(k,f,v,dr) in enumerate(sf)))
import kerbs;kerbs.surface(o+'/data/surfaces.ini')          # racing kerbs at the lap's corners (08_streets.py)
open(o+'/data/lighting.ini','w').write('[LIGHTING]\nSUN_PITCH_ANGLE=45\nSUN_HEADING_ANGLE=160\n')
sc=1.5;mg=20;bx=bpoly.bounds;ox=-(bx[0]-mg);oz=bx[3]+mg;w=int((bx[2]-bx[0]+2*mg)/sc);h=int((bx[3]-bx[1]+2*mg)/sc)
def rmap(col,bg,sz=None):
    im=Image.new('RGBA',(w*3,h*3),bg);dr=ImageDraw.Draw(im)
    for q in W:
        a=np.column_stack([(q['c'][:,0]+ox)/sc*3,(oz-q['c'][:,1])/sc*3]);i2=LineString(q['c']).intersection(bpoly)
        for s in getattr(i2,'geoms',[i2]):
            if s.geom_type=='LineString' and not s.is_empty: e=np.array(s.coords);dr.line([(x,y) for x,y in zip((e[:,0]+ox)/sc*3,(oz-e[:,1])/sc*3)],fill=col,width=15,joint='curve')
    im=im.resize((w,h),Image.LANCZOS)
    if sz: im.thumbnail(sz);c=Image.new('RGBA',sz,bg);c.paste(im,((sz[0]-im.size[0])//2,(sz[1]-im.size[1])//2));im=c
    return im
rmap((255,255,255,255),(0,0,0,0)).save(o+'/map.png');rmap((255,255,255,255),(0,0,0,0),(355,200)).save(o+'/ui/outline.png');rmap((255,214,10,255),(24,30,36,255),(355,200)).convert('RGB').save(o+'/ui/preview.png')
open(o+'/data/map.ini','w').write(f'[PARAMETERS]\nWIDTH={w}\nHEIGHT={h}\nMARGIN={mg}\nSCALE_FACTOR={sc}\nMAX_SIZE=1600\nX_OFFSET={ox:.2f}\nZ_OFFSET={oz:.2f}\nDRAWING_SIZE=10\n')
json.dump(dict(name='West Lafayette (Milestone 1)',description='Bare test build: terrain, roads and collision only. Roads (c) OpenStreetMap contributors, ODbL. LiDAR: USGS 3DEP. Aerial photo: Indiana GIO, CC0.',tags=['street','free roam','USA'],geotags=['40.4275','-86.9035'],country='USA',city='West Lafayette',length='5149',width='8',pitboxes='4',run='clockwise'),open(o+'/ui/ui_track.json','w'),indent=1)
json.dump(dict(pts=0),open('data/build.json','w'));np.savez_compressed('data/build.npz',V=V,tri=tri[keep],isr=isr[keep])
print('road tris',nr,'terrain tris',ng,'verts',len(V),'meshes',len(K.nodes),'road area m2',round(road.area));print('bridges',*rep,sep='\n  ');print('blocks',nb,'| boundary clips a road edge at',warn)
for f in(f'{o}/{NAME}.kn5',): print(f,os.path.getsize(f)//2**20,'MB')
import pickle;pickle.dump(dict(road=road,area=area,levels=LEV,brs=[(w['id'],d,c,nl,tot,prof,tilt,H) for j,w,d,c,nl,tot,prof,tilt,H,ok in brs]),open('data/shapes.pkl','wb'))
