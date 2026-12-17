"""Racing line and AI files of the lap layout, made after the lap cut (13b_lapcut.py) so that they follow the final lap road.
Owner's request, 17 Dec 2026: exactly one closed racing line, drivable for real (on ROAD or KERB, about 1 m clear of the walls,
no cut through grass, medians or runoff, outside-apex-outside, speeds from a car-physics estimate), the same line for the
ideal line app, grid and pit boxes for at least 10 cars (13_layouts.py, pitlane.py), and AI that brakes for the tight corners.
Writes  lap/ai/fast_lane.ai, lap/data/ideal_line.ai (the same file), lap/ai/pit_lane.ai, lap/data/ai_hints.ini,
        data/racing_line.pkl (used by 05i_enclosed.py), data/ailine.json (numbers), data/ailine_map.png (top-down picture).
Usage: 13c_ailine.py [track folder]"""
from common import *
import sys,json,pickle,struct,math;sys.path.insert(0,'scripts')
import kn5,corners as CN,pitlane as PL
from shapely.geometry import LineString,Point,Polygon,MultiPolygon,box
from shapely.ops import unary_union
from shapely import prepare,contains_xy
from scipy.sparse import diags,eye,vstack,csr_matrix
from scipy.optimize import lsq_linear
from scipy.spatial import cKDTree
OUT=sys.argv[1] if len(sys.argv)>1 else 'build/final/west_lafayette';G=9.81
# ---- assumptions (logged in PROGRESS.md)
FACE=float(os.environ.get('FACE',1.0+1.0+.2))     # line to any wall, railing or building face: half a car (with mirrors), 1 m clear, 0.2 m for the car's corners in bends
WALL=.3+FACE         # line to the centre line of a lap barrier (half a block thick)
CURB=float(os.environ.get('CURB',1.25))           # line to the road edge: the wheels stay at least 0.45 m on the road or on the kerb
STEP=2.              # optimiser spacing, m; the files use 1.5 m
CAR=dict(lat0=1.45,aero=1.2e-4,brake0=1.40,power=200.,drag=8.0e-4,traction=.95,top=63.)   # a small single-seater like the Tatuus FA01 on slicks
# ---------------------------------------------------------------- the lap's own street
s,P,h,c,v=CN.lap();n=len(P)                                   # centre of the lap, 1 m apart, from the start line on
road=pickle.load(open('data/shapes.pkl','rb'))['road'];Z=json.load(open('data/lapcut.json'))
road=unary_union([road.intersection(LineString(np.vstack([P,P[:1]])).buffer(40))]+[Polygon(q) for q in Z['medians']+Z['state']]).buffer(.02).buffer(-.02);prepare(road)
WL=[LineString(l) for l in json.load(open('data/closures.json'))];walls=unary_union(WL);prepare(walls)
PIT=json.load(open('data/pitlane.json'));pocket=Polygon(PIT['pocket'])
F=np.column_stack([np.cos(h),np.sin(h)]);R=np.column_stack([F[:,1],-F[:,0]])
EDGE_=unary_union([road.boundary,walls]);prepare(EDGE_)
def ray(p,d,most=30.):
    """to the road edge or the first lap barrier: the corridor is the lap's own carriageway, never the other half of a shared street"""
    x=LineString([p,p+d*most]).intersection(EDGE_)
    if x.is_empty: return most
    return min(Point(p).distance(g) for g in getattr(x,'geoms',[x]))
TW=np.zeros(n,bool);_t=cKDTree(P)                          # where the lap uses both halves of one street, the other way on the other half
for j in range(n): TW[j]=any(min(abs(k-j),n-abs(k-j))>60 and F[k]@F[j]<-.7 for k in _t.query_ball_point(P[j],14.))
sh=np.zeros(n);moved=0                                      # on those streets the lap's centre runs down the street's middle, on the divider: start from the lap's own (right) half
for j in np.where(TW)[0]:
    if walls.distance(Point(P[j]))<1.5:
        for s_ in np.arange(1.5,4.01,.25):
            if walls.distance(Point(P[j]+R[j]*s_))>1.2: sh[j]=s_;moved+=1;break
sh=np.maximum.reduce([np.roll(sh,k) for k in range(-8,9)]);sh=np.convolve(np.r_[sh[-10:],sh,sh[:10]],np.ones(21)/21,'valid')   # smooth, so the corridor never folds
A_=P+R*sh[:,None]
print('shared streets %d m; centre moved off the divider to its own half at %d m'%(TW.sum(),moved))
EL=np.array([ray(A_[i],-R[i]) for i in range(n)]);ER=np.array([ray(A_[i],R[i]) for i in range(n)])
def cap(w,k=12):
    """side street mouths and corner runoff: where the street suddenly widens, keep to its own curb line (rolling minimum + 1 m)"""
    W=np.r_[w[-k:],w,w[:k]];m=np.array([W[i:i+2*k+1].min() for i in range(len(w))]);return np.minimum(w,m+1.)
CL,CR=cap(EL),cap(ER)
for q in CN.corners(s,P,h,c,v):                              # inside of a corner: the corner wall closes any side street there, so keep the whole width
    r_=np.arange(q['start']-15,q['end']+15)%n
    if q['turn']<0: CR[r_]=ER[r_]
    else: CL[r_]=EL[r_]
quads=[Polygon([A_[i]-R[i]*CL[i],A_[j]-R[j]*CL[j],A_[j]+R[j]*CR[j],A_[i]+R[i]*CR[i]]) for i,j in zip(range(n),np.r_[1:n,0])]
corridor=unary_union([q.buffer(0) for q in quads]).buffer(.05).buffer(-.05)
class Top:
    """top drivable surface of the lap layout's physics meshes near the line: (height, surface) at points"""
    def __init__(q,files,area):
        T=[];K=[];bb=area.bounds
        for f in files:
            k=kn5.read(f)
            for nd in k['nodes']:
                if nd['cls']!=2 or not nd['name'][:1].isdigit(): continue
                V=np.frombuffer(k['raw'],'<f4',nd['nv']*11,nd['v']).reshape(-1,11)[:,:3];I=np.frombuffer(k['raw'],'<u2',nd['ni'],nd['i']).reshape(-1,3)
                e=np.column_stack([V[:,0],-V[:,2],V[:,1]]);tr=e[I];c_=tr[:,:,:2].mean(1);ok=(c_[:,0]>bb[0]-5)&(c_[:,0]<bb[2]+5)&(c_[:,1]>bb[1]-5)&(c_[:,1]<bb[3]+5)
                if ok.any(): T.append(tr[ok]);K+= [nd['name'].split('_')[0]]*int(ok.sum())
        q.T=np.vstack(T);q.K=np.array(K);keep=q.K!='1WALL';q.T,q.K=q.T[keep],q.K[keep]
        lo,hi=q.T[:,:,:2].min(1),q.T[:,:,:2].max(1);q.lo,q.hi=lo,hi;q.cell={}
        for t,(a,b) in enumerate(zip(np.floor(lo/4).astype(int),np.floor(hi/4).astype(int))):
            for gx in range(a[0],b[0]+1):
                for gy in range(a[1],b[1]+1): q.cell.setdefault((gx,gy),[]).append(t)
        q.cell={k_:np.array(v_) for k_,v_ in q.cell.items()}
    def at(q,p,href):
        """(height, surface) of the drivable surface at p nearest to the height href"""
        j=q.cell.get((int(math.floor(p[0]/4)),int(math.floor(p[1]/4))))
        if j is None: return np.nan,'none'
        a,b,c_=q.T[j,0],q.T[j,1],q.T[j,2];v0=c_[:,:2]-a[:,:2];v1=b[:,:2]-a[:,:2];v2=np.asarray(p)[None]-a[:,:2]
        d00=(v0*v0).sum(1);d01=(v0*v1).sum(1);d11=(v1*v1).sum(1);d20=(v2*v0).sum(1);d21=(v2*v1).sum(1);den=d00*d11-d01*d01
        with np.errstate(all='ignore'): u_=(d11*d20-d01*d21)/den;w_=(d00*d21-d01*d20)/den
        ok=(np.abs(den)>1e-12)&(u_>=-1e-6)&(w_>=-1e-6)&(u_+w_<=1+1e-6)
        if not ok.any(): return np.nan,'none'
        z=(a[:,2]+u_*(c_[:,2]-a[:,2])+w_*(b[:,2]-a[:,2]))[ok];k=np.argmin(np.abs(z-href));return float(z[k]),str(q.K[j[ok][k]])
# every solid at car height next to the lap (barriers, bridge railings, buildings, posts), from the physics meshes as built
topc=Top([f'{OUT}/west_lafayette.kn5',f'{OUT}/lap.kn5'],LineString(np.vstack([P,P[:1]])).buffer(25))
from gl import Surf
YC=np.zeros(n);_h=float(Surf(np.load('data/surface.npy'))([P[0]])[0])
for i in range(n): z_,_=topc.at(P[i],_h);YC[i]=_h=z_ if np.isfinite(z_) else _h
_tc=cKDTree(P);SOL=[];_names={}
for f_ in(f'{OUT}/west_lafayette.kn5',f'{OUT}/buildings.kn5',f'{OUT}/lap.kn5'):
    k_=kn5.read(f_)
    for nd in k_['nodes']:
        if nd['cls']!=2 or not nd['name'][:1].isdigit() or nd['name'].split('_')[0] in('1ROAD','1KERB','1GRASS','1PAVED'): continue
        V_=np.frombuffer(k_['raw'],'<f4',nd['nv']*11,nd['v']).reshape(-1,11)[:,:3];I_=np.frombuffer(k_['raw'],'<u2',nd['ni'],nd['i']).reshape(-1,3)
        tri=np.column_stack([V_[:,0],-V_[:,2],V_[:,1]])[I_];dd_,jj=_tc.query(tri[:,:,:2].mean(1))
        ok_=(dd_<25)&(tri[:,:,2].max(1)>YC[jj]-.3)&(tri[:,:,2].min(1)<YC[jj]+1.6)
        for tr_ in tri[ok_]: SOL.append(LineString(tr_[[0,1,2,0],:2]))
        if ok_.any(): _names[nd['name'].rstrip('0123456789').split('_')[1] if '_' in nd['name'] else nd['name']]=_names.get(nd['name'].rstrip('0123456789').split('_')[1] if '_' in nd['name'] else nd['name'],0)+int(ok_.sum())
SOL=[s_ for s_ in SOL if s_.length>0];import shapely as _shp
solids=_shp.union_all(_shp.buffer(np.array(SOL,dtype=object),FACE,quad_segs=4));print('solids at car height beside the lap: %d faces %s, kept %.1f m from the line'%(len(SOL),dict(sorted(_names.items(),key=lambda kv:-kv[1])[:8]),FACE))
room=corridor.intersection(road).buffer(-CURB).difference(walls.buffer(WALL)).difference(solids).difference(pocket.buffer(.5))
prepare(room);print('room for the line: %.0f m2 in %d pieces'%(room.area,len(getattr(room,'geoms',[room]))))
pickle.dump(dict(room=room,solids=solids,A=A_,P=P),open('data/airoom.pkl','wb'))
if os.environ.get('DRY'):
    wd=[]
    for i in range(n):
        x=LineString([A_[i]-R[i]*25,A_[i]+R[i]*25]).intersection(room);wd.append(sum(g.length for g in getattr(x,'geoms',[x]) if g.geom_type=='LineString'))
    wd=np.array(wd);lo_=np.where(wd<.5)[0];print('room across the lap: median %.1f m, under 0.5 m at %d of %d m'%(np.median(wd),len(lo_),n))
    if len(lo_):
        for r_ in np.split(lo_,np.where(np.diff(lo_)>3)[0]+1): print('   pinch at lap m %d-%d near %s, least %.2f m'%(r_[0],r_[-1],np.round(P[r_[0]]).astype(int),wd[r_].min()))
    sys.exit()
# ---------------------------------------------------------------- minimum curvature line, no kinks
def even(Q,step):
    q=np.vstack([Q,Q[:1]]);d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];m=int(round(d[-1]/step));t=np.arange(m)*d[-1]/m;return np.column_stack([np.interp(t,d,q[:,0]),np.interp(t,d,q[:,1])])
def normals(Q): d=np.roll(Q,-1,0)-np.roll(Q,1,0);d/=np.linalg.norm(d,axis=1)[:,None];return d,np.column_stack([-d[:,1],d[:,0]])
def track(Q):
    """the centre-line point each line point belongs to, in order round the lap"""
    j=int(np.argmin(np.hypot(*(P-Q[0]).T)));out=[]
    for p in Q:
        c_=np.arange(j-5,j+40)%n;j=int(c_[np.argmin(np.hypot(*(P[c_]-p).T))]);out.append(j)
    return np.array(out)
_loc={}
def local(j):
    """the corridor of this part of the lap only (25 m either way), so a point never takes room on another pass of the lap"""
    k=j//5
    if k not in _loc: _loc[k]=unary_union([quads[q%n].buffer(0) for q in range(k*5-25,k*5+30)]).buffer(.2)
    return _loc[k]
def bounds(Q,Nn):
    lo,hi=np.zeros(len(Q)),np.zeros(len(Q));bad=[];J=track(Q)
    for i,(p,nv) in enumerate(zip(Q,Nn)):
        x=LineString([p-nv*25,p+nv*25]).intersection(room);g=[q for q in getattr(x,'geoms',[x]) if q.geom_type=='LineString' and q.length>.05]
        g=[q for q in g if local(J[i]).intersects(q)]
        if not g: lo[i]=hi[i]=0;bad.append(i);continue
        q=min(g,key=lambda q:q.distance(Point(p)));t=[(np.array(c_)-p)@nv for c_ in q.coords];lo[i],hi[i]=min(t),max(t)
    return lo,hi,bad
def solve(Q,its=8):
    for it in range(its):
        Q=even(Q,STEP);d,Nn=normals(Q);m=len(Q);lo,hi,bad=bounds(Q,Nn)
        lim=6. if it<3 else 2.;lo,hi=np.maximum(lo,-lim),np.minimum(hi,lim);lo=np.minimum(lo,hi)
        def circ(k):
            r_=np.repeat(np.arange(m),len(k));c_=(r_+np.tile(np.arange(len(k)),m))%m;return csr_matrix((np.tile(k,m),(r_,c_)),shape=(m,m))
        D2=circ([1.,-2.,1.]);D3=circ([-1.,3.,-3.,1.])
        w3=2.5
        A=vstack([D2@diags(Nn[:,0]),D2@diags(Nn[:,1]),w3*D3@diags(Nn[:,0]),w3*D3@diags(Nn[:,1]),eye(m)*.002])
        b=np.r_[-(D2@Q[:,0]),-(D2@Q[:,1]),-w3*(D3@Q[:,0]),-w3*(D3@Q[:,1]),np.zeros(m)]
        from scipy.optimize import minimize
        A=csr_matrix(A);At=A.T.tocsr();fg=lambda x:(float(((A@x-b)**2).sum()),2*(At@(A@x-b)))
        x0=np.clip(np.zeros(m),lo,hi);x=minimize(fg,x0,jac=True,method='L-BFGS-B',bounds=list(zip(lo,hi)),options=dict(maxiter=6000,ftol=1e-14,gtol=1e-9)).x;Q=Q+Nn*x[:,None]
        print('   pass %d: %d points, moved up to %.2f m, no room at %d points'%(it+1,m,np.abs(x).max(),len(bad)))
    return Q
ref=np.column_stack([np.convolve(np.r_[P[-15:,k],P[:,k],P[:15,k]],np.ones(31)/31,'valid') for k in(0,1)])
Q=solve(ref)
# start the line at the start line, 1.5 m steps
Q=even(Q,1.5);i0=int(np.argmin(np.hypot(*(Q-P[0]).T)));Q=np.roll(Q,-i0,0)
d0=(Q[1]-Q[0])@F[0]
if d0<0: Q=Q[::-1]
m=len(Q);st=np.hypot(*(np.roll(Q,-1,0)-Q).T);ss=np.r_[0,np.cumsum(st)[:-1]];Lt=st.sum()
# ---------------------------------------------------------------- the real surfaces under it
top=Top([f'{OUT}/west_lafayette.kn5',f'{OUT}/lap.kn5'],LineString(np.vstack([Q,Q[:1]])).buffer(6))
d,Nn=normals(Q);Y=np.zeros(m);KIND=[];WH=[]
S=Surf(np.load('data/surface.npy'));href=float(S([Q[0]])[0])
for i in range(m):
    z,k=top.at(Q[i],href);Y[i]=z if np.isfinite(z) else href;href=Y[i];KIND.append(k)
    for o in(-.8,.8):
        for f_ in(-1.3,1.3):
            z2,k2=top.at(Q[i]+Nn[i]*o+d[i]*f_,Y[i]);WH.append((i,o,f_,k2,z2-Y[i] if np.isfinite(z2) else np.nan))
offroad=[w for w in WH if w[3] not in('1ROAD','1KERB')]
print('surface under the line:',dict(zip(*np.unique(KIND,return_counts=True))),'| wheels off ROAD/KERB: %d of %d'%(len(offroad),len(WH)))
# ---------------------------------------------------------------- speeds
Q3=np.column_stack([Q[:,0],Y,-Q[:,1]]);s3=np.roll(Q3,-1,0)-Q3;l3=np.linalg.norm(s3,axis=1);fw=s3/l3[:,None]
hd=np.unwrap(np.arctan2(Q[:,1]-np.roll(Q[:,1],1),Q[:,0]-np.roll(Q[:,0],1)));dh=np.diff(np.r_[hd,hd[0]+2*np.pi*round((hd[-1]-hd[0])/(2*np.pi))]);dh=(dh+np.pi)%(2*np.pi)-np.pi
sm=lambda q,k=4:np.convolve(np.r_[q[-k:],q,q[:k]],np.ones(2*k+1)/(2*k+1),'valid')
kap=sm(dh/l3,3)                                                              # 1/m, + = left turn
grade=sm(fw[:,1],4)
yl=np.array([S([p+nv*.8])[0] for p,nv in zip(Q,Nn)]);yr=np.array([S([p-nv*.8])[0] for p,nv in zip(Q,Nn)])
bank=np.clip(sm((yl-yr)/1.6,4),-.15,.15)                                     # road falls to the right (+) or left (-)
def alat(v_): return G*(CAR['lat0']+CAR['aero']*v_**2)
vmax=np.full(m,CAR['top'])
for _ in range(30):
    vm=np.minimum(np.sqrt(alat(vmax)/np.maximum(np.abs(kap),1e-5)),CAR['top']);
    if np.allclose(vm,vmax,atol=1e-3): break
    vmax=vm
V_=vmax.copy()
for _ in range(3):
    for i in range(2*m):                                                     # accelerating
        a_,b_=(i-1)%m,i%m;v0=V_[a_];lat=v0**2*abs(kap[a_]);fr=max(0.,1-(lat/alat(v0))**2)**.5
        acc=min(CAR['traction']*G*fr,CAR['power']/max(v0,3.))-CAR['drag']*v0**2-G*grade[a_];V_[b_]=min(V_[b_],math.sqrt(max(v0**2+2*acc*l3[a_],1.)))
    for i in range(2*m,0,-1):                                                # braking
        a_,b_=i%m,(i-1)%m;v1=V_[a_];lat=v1**2*abs(kap[b_]);fr=max(0.,1-(lat/alat(v1))**2)**.5
        dec=(CAR['brake0']+CAR['aero']*v1**2)*G*fr+CAR['drag']*v1**2+G*grade[b_];V_[b_]=min(V_[b_],math.sqrt(v1**2+2*dec*l3[b_]))
acc=(np.roll(V_,-1)**2-V_**2)/2/l3;gas=np.clip(np.where(acc>-.5,(acc+CAR['drag']*V_**2+G*grade)/np.maximum(CAR['power']/np.maximum(V_,3.),.1),0),0,1);gas[(acc>-.5)&(V_>=vmax-.3)]=np.maximum(gas[(acc>-.5)&(V_>=vmax-.3)],.3)
brk=np.clip(-acc/((CAR['brake0']+CAR['aero']*V_**2)*G),0,1)*(acc<-1.)
lap_time=float((l3/V_).sum())
# ---------------------------------------------------------------- numbers
WD=np.array([walls.distance(Point(p)) for p in Q])-.3                                     # to the face of the nearest wall
edge_d=np.array([road.boundary.distance(Point(p)) for p in Q])
tw=[];tree=cKDTree(Q)
for i,j in tree.query_pairs(8.):
    if min(abs(i-j),m-abs(i-j))>60: tw.append((float(np.hypot(*(Q[i]-Q[j]))),i,j))
kink=np.degrees(np.abs(np.diff(np.r_[dh,dh[0]])));dk=np.abs(np.diff(np.r_[kap,kap[0]]))/l3
CO=CN.corners(s,P,h,c,v);cor=[]
JQ=track(Q)
def near_i(p,j=None):
    if j is None: return int(np.argmin(np.hypot(*(Q-p).T)))
    return int(np.argmin(np.minimum(np.abs(JQ-j%n),n-np.abs(JQ-j%n))))           # the line point of this pass, not of the other one
for k_,q in enumerate(CO):
    out=[]
    for nm,sv in(('in',q['start']-15),('apex',q['apex']),('out',q['end']+15)):
        j=sv%n;o=(Q[near_i(P[j],j)]-P[j])@R[j]                                     # + = right of the centre
        x=(o+CL[j])/(CL[j]+CR[j]);out.append(round(float(x if q['turn']>0 else 1-x),2))     # 0 = on the inside edge, 1 = on the outside edge
    ia=near_i(P[q['apex']],q['apex']);win=np.arange(ia-40,ia+40)%m
    cor.append(dict(turn=k_+1,dir='left' if q['turn']>0 else 'right',deg=round(abs(q['turn'])),across=out,slowest_kmh=round(float(V_[win].min()*3.6))))
res=dict(points=m,length=round(float(Lt),1),closed_gap=round(float(np.hypot(*(Q[0]-Q[-1]))),2),steps=[round(float(st.min()),3),round(float(st.max()),3)],
    crosses_itself=not LineString(np.vstack([Q,Q[:1]])).is_simple,wall_face_min=round(float(WD.min()),2),wall_face_p1=round(float(np.percentile(WD,1)),2),
    car_side_to_wall_min=round(float(WD.min()-1.0),2),road_edge_min=round(float(edge_d.min()),2),wheels_off=len(offroad),
    off_kinds=dict(zip(*[list(map(str,a)) if j==0 else list(map(int,a)) for j,a in enumerate(np.unique([w[3] for w in offroad],return_counts=True))])) if offroad else {},
    kink_deg_max=round(float(kink.max()),2),radius_min=round(float(1/np.abs(kap).max()),1),curv_change_max=round(float(dk.max()),5),
    other_pass_min=round(min(tw)[0],1) if tw else None,lap_time_s=round(lap_time,1),speed_kmh=[round(float(V_.min()*3.6)),round(float(V_.max()*3.6))],
    lat_g_max=round(float((V_**2*np.abs(kap)/G).max()),2),brake_g_max=round(float((-acc).max()/G),2),corners=cor,car=CAR,wall_margin=WALL,curb_margin=CURB)
print(json.dumps({k:v_ for k,v_ in res.items() if k!='corners'}));[print('  ',q) for q in cor]
json.dump(res,open('data/ailine.json','w'),indent=1)
# ---------------------------------------------------------------- files
def spline(Q3,Vv,gas_,brk_,kap_,sl,sr,with_grid=True):
    m_=len(Q3);s_=np.roll(Q3,-1,0)-Q3;l_=np.linalg.norm(s_,axis=1);f_=s_/l_[:,None];ln=np.r_[0,np.cumsum(l_)[:-1]]
    if not with_grid: l_[-1]=l_[-2];f_[-1]=f_[-2]
    a=np.zeros(m_,np.dtype([('p','<f4',3),('l','<f4'),('i','<i4')]));a['p'],a['l'],a['i']=Q3,ln,np.arange(m_)
    up=np.column_stack([-f_[:,0]*f_[:,1],1-f_[:,1]**2,-f_[:,2]*f_[:,1]]);up/=np.linalg.norm(up,axis=1)[:,None]
    e=np.column_stack([Vv,gas_,brk_,Vv**2*kap_/G,np.minimum(1/np.maximum(np.abs(kap_),1e-6),1e6),sl,sr,np.zeros(m_),np.where(kap_>0,-1.,1.),up,l_,f_,np.zeros(m_),f_[:,1]]).astype('<f4')
    assert e.shape[1]==18 and np.isfinite(e).all() and np.isfinite(Q3).all()
    b=struct.pack('<4i',7,m_,0,0)+a.tobytes()+struct.pack('<i',m_)+e.tobytes()
    if not with_grid: return b+struct.pack('<i',0)
    mx,mn=Q3.max(0)+350,Q3.min(0)-350;nx,nz=int((mx[0]-mn[0])/10),int((mx[2]-mn[2])/10)                # the ten nearest points for every 10 m square
    gx,gz=np.meshgrid(mn[0]+(np.arange(nx)+.5)*10,mn[2]+(np.arange(nz)+.5)*10,indexing='ij');cc=np.column_stack([gx.ravel(),gz.ravel()]);kt=cKDTree(Q3[:,[0,2]]);_,k=kt.query(cc,k=10)
    for c_i,near in enumerate(kt.query_ball_point(cc,11.)):         # the game picks the nearest of these ten: where two passes of the lap share a square, list points of each pass
        if len(near)<=10: continue
        near=np.sort(near);runs=np.split(near,np.where(np.diff(near)>3)[0]+1)
        if len(runs)>1 and runs[0][0]==0 and runs[-1][-1]==m_-1: runs=[np.r_[runs[-1],runs[0]]]+runs[1:-1]
        if len(runs)<2: continue
        dist=lambda r:np.hypot(*(Q3[r][:,[0,2]]-cc[c_i]).T);runs=sorted(runs,key=lambda r:dist(r).min())[:5];share=[10//len(runs)+(1 if q<10%len(runs) else 0) for q in range(len(runs))];pick=[]
        for r,sh in zip(runs,share):
            r=r[np.argsort(dist(r))][:max(sh,1)*3];r=np.sort(r);pick+=list(r[np.linspace(0,len(r)-1,sh).round().astype(int)])     # spread along the pass, across the square
        pick=np.array(pick);k[c_i]=pick[np.argsort(np.hypot(*(Q3[pick][:,[0,2]]-cc[c_i]).T))]
    k=k.reshape(nx,nz,10).astype('<i4');cell=np.empty((nx,nz,11),'<i4');cell[...,0]=10;cell[...,1:]=k
    return b+struct.pack('<i3f3fif',1,mx[0],0,mx[2],mn[0],0,mn[2],10,10.)+struct.pack('<i',nx)+b''.join(struct.pack('<i',nz)+cell[x].tobytes() for x in range(nx))
def side_room(Qx,Nx):
    """free width each side for the AI: to the nearest wall face or road edge, less 1.1 m (half a car and a little)"""
    lim=unary_union([road.boundary,walls.buffer(.3).boundary]);out=[]
    for sg in(1,-1):
        o=[]
        for p,nv in zip(Qx,Nx):
            x=LineString([p,p+nv*sg*25]).intersection(lim);o.append(max(.2,(min(Point(p).distance(g) for g in getattr(x,'geoms',[x])) if not x.is_empty else 25.)-1.1))
        out.append(np.array(o))
    return out
sl,sr=side_room(Q,Nn)
fl=spline(Q3,V_,gas,brk,kap,sl,sr)
for f_ in(f'{OUT}/lap/ai/fast_lane.ai',f'{OUT}/lap/data/ideal_line.ai'): os.makedirs(os.path.dirname(f_),exist_ok=True);open(f_,'wb').write(fl)
pickle.dump(dict(P=Q3,v=V_,s=ss),open('data/racing_line.pkl','wb'))
# pit lane
PP,i_in,i_out=PL.path(Q,ss,road);pd,pn=normals(PP);pd[0],pd[-1]=pd[1],pd[-2]
pY=np.array([top.at(p,Y[int(np.argmin(np.hypot(*(Q-p).T)))])[0] for p in PP]);pY=np.where(np.isfinite(pY),pY,np.array([S([p])[0] for p in PP]))
P3=np.column_stack([PP[:,0],pY,-PP[:,1]]);pl=np.r_[0,np.cumsum(np.hypot(*np.diff(PP,axis=0).T))]
tt=np.array([PL.tof(p) for p in PP]);inlane=(tt[:,0]>PL.ENTRY[0]-5)&(tt[:,0]<PL.EXIT[0]+10)&(tt[:,1]>-6.)
pv=np.minimum(PL.SPEED,np.sqrt(.8*G/np.maximum(np.abs(sm(np.gradient(np.unwrap(np.arctan2(*(np.gradient(PP,axis=0)[:,::-1].T))))/1.5,3)),1e-4)));a_in=int(np.argmax(inlane));a_out=len(PP)-int(np.argmax(inlane[::-1]));vr=V_[tree.query(PP)[1]]     # racing speed at the nearest point
for i in range(a_in-1,-1,-1): pv[i]=min(vr[i],math.sqrt(pv[i+1]**2+2*.8*G*(pl[i+1]-pl[i])))
for i in range(a_out,len(PP)): pv[i]=min(vr[i],math.sqrt(pv[i-1]**2+2*.5*G*(pl[i]-pl[i-1])))
ph=np.unwrap(np.arctan2(*(np.gradient(PP,axis=0)[:,::-1].T)));pk=sm(np.gradient(ph)/np.maximum(np.gradient(pl),1e-3),3)
pacc=np.gradient(pv**2/2)/np.maximum(np.gradient(pl),1e-3);psl,psr=side_room(PP,pn)
open(f'{OUT}/lap/ai/pit_lane.ai','wb').write(spline(P3,pv,np.clip(pacc/3,0,1),np.clip(-pacc/8,0,1),pk,psl,psr,with_grid=False))
pw=np.array([walls.distance(Point(p)) for p in PP])-.3;pon=[top.at(p,z)[1] for p,z in zip(PP,pY)]
print('   pit lane closest to a wall at',np.round(PP[int(np.argmin(pw))],1),'| not on road at',[tuple(np.round(PP[i],1)) for i,k in enumerate(pon) if k not in('1ROAD','1KERB')])
print('pit lane: %d points, %.0f m, leaves the racing line %.0f m before the start line, back on it %.0f m after | closest wall face %.2f m | surfaces %s | speed in the lane %.0f km/h'%(len(PP),pl[-1],Lt-ss[i_in],ss[i_out],pw.min(),dict(zip(*np.unique(pon,return_counts=True))),PL.SPEED*3.6))
res['pit']=dict(points=len(PP),length=round(float(pl[-1])),wall_face_min=round(float(pw.min()),2),surfaces=dict(zip(*[list(map(str,a)) if j==0 else list(map(int,a)) for j,a in enumerate(np.unique(pon,return_counts=True))])))
# ai_hints: slower into the tight corners with walls close by
H=[]
for q in cor:
    t=q['turn'];co=CO[t-1];ia=near_i(P[co['apex']],co['apex']);lo_=ia-int(70/1.5);hi_=ia+int(25/1.5);near=WD[np.arange(lo_,hi_)%m].min()
    if q['slowest_kmh']<75 and near<4.: H.append((ss[lo_%m]/Lt,ss[hi_%m]/Lt,.93 if q['slowest_kmh']<55 else .96,t,round(float(near),1)))
open(f'{OUT}/lap/data/ai_hints.ini','w').write(''.join(f'[HINT_{k}]\nSTART={a:.4f}\nEND={b:.4f}\nVALUE={w:.2f}\n\n' for k,(a,b,w,_,_) in enumerate(H)))
print('ai hints:',[(t,w,near) for _,_,w,t,near in H]);res['hints']=[dict(turn=t,value=w,wall_face_m=near) for _,_,w,t,near in H];json.dump(res,open('data/ailine.json','w'),indent=1)
# ---------------------------------------------------------------- picture
from PIL import Image,ImageDraw
x0,y0,x1,y1=LineString(np.vstack([Q,Q[:1]])).buffer(60).bounds;sc=2400/max(x1-x0,y1-y0);W_,H_=int((x1-x0)*sc),int((y1-y0)*sc);T_=lambda cs:[((x-x0)*sc,(y1-y_)*sc) for x,y_ in cs]
im=Image.new('RGB',(W_,H_),(52,92,52));dr=ImageDraw.Draw(im)
rr=road.intersection(box(x0,y0,x1,y1))
for g in getattr(rr,'geoms',[rr]):
    if g.geom_type!='Polygon': continue
    dr.polygon(T_(g.exterior.coords),fill=(128,128,128))
    for r_ in g.interiors: dr.polygon(T_(r_.coords),fill=(52,92,52))
for l in WL: dr.line(T_(l.coords),fill=(40,90,230),width=3)
col=lambda vv:(int(255*min(1,2-2*vv/CAR['top'])),int(255*min(1,2*vv/CAR['top'])),0)
for i in range(m): j=(i+1)%m;dr.line(T_([Q[i],Q[j]]),fill=(255,40,40) if brk[i]>.05 else col(V_[i]) if False else (255,230,40) if gas[i]<.5 else (40,230,40),width=5)
dr.line(T_(PP),fill=(0,230,255),width=3)
for k_,(pt,f_) in enumerate(PL.boxes(road)): a_=T_([pt])[0];dr.ellipse((a_[0]-4,a_[1]-4,a_[0]+4,a_[1]+4),fill=(255,0,255))
for q,co in zip(cor,CO): a_=T_([P[co['apex']]])[0];dr.text((a_[0]+8,a_[1]-8),'T%d %d km/h'%(q['turn'],q['slowest_kmh']),fill=(255,255,255))
a_=T_([Q[0]])[0];dr.rectangle((a_[0]-7,a_[1]-7,a_[0]+7,a_[1]+7),outline=(255,255,255),width=3);dr.text((a_[0]+10,a_[1]+4),'START',fill=(255,255,255))
dr.text((20,20),'Racing line: green = full throttle, yellow = part throttle / lift, red = braking.  Cyan = pit lane, magenta = pit boxes, blue = walls.  %.0f m, estimate %.1f s'%(Lt,lap_time),fill=(255,255,255))
im.save('data/ailine_map.png');print('picture: data/ailine_map.png')
import subprocess
print('== checking the files as written (05q_ai.py)');r_=subprocess.run([sys.executable,'-u','scripts/05q_ai.py',OUT])
if r_.returncode: print('LINE NOT GOOD: the build stops here');sys.exit(1)
