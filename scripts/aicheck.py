# Part of 05q_ai.py (run with exec there): the racing line as written in the file FL, checked against the physics meshes of the lap layout.
# Fails the build on: crossing itself, a turn over 120 deg between neighbouring points, radius under 10 m outside the known tight spots
# (turn 10 roundabout, turn 13), a car's side within 1 m of a wall, wheels off ROAD/KERB, steps outside 1-2 m, a bad join, going backwards,
# the opposite carriageway, the game's lookup grid placing a car on the wrong part of the lap, speeds the grip cannot hold.
import math,corners as CN
from scipy.spatial import cKDTree
from shapely import STRtree
from shapely.geometry import Polygon
BADS=os.environ.get('BADS');spots=[]
def spot(kind,i):
    spots.append(dict(kind=kind,i=int(i),x=float(P3[i,0]),y=float(-P3[i,2])))
fb=read(FL);P3=fb['a']['p'].astype(float);n_=len(P3);Q=np.column_stack([P3[:,0],-P3[:,2]]);E=fb['e']
step=np.roll(Q,-1,0)-Q;sl=np.hypot(*step.T);s3=np.linalg.norm(np.roll(P3,-1,0)-P3,axis=1)
print('-- the line as written: %s, %d points, %.0f m round (flat), %.0f m (with the hills)'%(FL.split('west_lafayette/')[-1],n_,sl.sum(),s3.sum()))
for i in np.where((sl<1.)|(sl>2.))[0]: spot('step',i)
ok(sl.min()>=1. and sl.max()<=2.,'points evenly spaced: steps %.2f to %.2f m (limit 1 to 2 m)'%(sl.min(),sl.max()))
ok(abs(sl[-1]-np.median(sl))<.5,'start and end joined: last point to first %.2f m, the usual step is %.2f m (limit: within 0.5 m of it)'%(sl[-1],np.median(sl)))
hd=np.arctan2(step[:,1],step[:,0]);dh=(np.roll(hd,-1)-hd+np.pi)%(2*np.pi)-np.pi;tdeg=np.degrees(np.abs(dh))
for i in np.where(tdeg>120)[0]: spot('turn over 120 deg',i)
ok(tdeg.max()<=120,'no turn over 120 deg between neighbouring points: largest %.1f deg (at the join %.1f deg)'%(tdeg.max(),tdeg[-1]))
tot=np.degrees(dh.sum());ok(abs(abs(tot)-360)<1,'turns %.1f deg in total (one loop = 360)'%tot)
ring=LineString(np.vstack([Q,Q[:1]]));simple=ring.is_simple
if not simple:
    from shapely.ops import unary_union as _uu
    segs=[LineString([Q[i],Q[(i+1)%n_]]) for i in range(n_)];tr_=STRtree(segs)
    for i,sg in enumerate(segs):
        for j in tr_.query(sg):
            if min(abs(i-j),n_-abs(i-j))>1 and sg.intersects(segs[j]): spot('crosses itself',i)
ok(simple,'the line does not cross itself')
# radius over a 4.5 m chord either side
k3=3;A,B,C=np.roll(Q,k3,0),Q,np.roll(Q,-k3,0);ab=np.hypot(*(B-A).T);bc=np.hypot(*(C-B).T);ca=np.hypot(*(A-C).T)
cr=(B-A)[:,0]*(C-A)[:,1]-(B-A)[:,1]*(C-A)[:,0];rad=ab*bc*ca/np.maximum(2*np.abs(cr),1e-9)
# where each point is along the lap: the lap's own centre line, 1 m apart
s_,Pc,h_,c_,v_=CN.lap();nc=len(Pc);Fc=np.column_stack([np.cos(h_),np.sin(h_)]);Rc=np.column_stack([Fc[:,1],-Fc[:,0]])
j=int(np.argmin(np.hypot(*(Pc-Q[0]).T)));J=[]
for p in Q:
    cc=np.arange(j-5,j+40)%nc;j=int(cc[np.argmin(np.hypot(*(Pc[cc]-p).T))]);J.append(j)
J=np.array(J);dj=(np.diff(np.r_[J,J[0]])+nc//2)%nc-nc//2
for i in np.where(dj<0)[0]: spot('goes backwards',i)
ok((dj>=0).all() and abs(dj.sum()-nc)<3,'always moving forward along the lap: %d of %d points step back, covers %d of %d m of the lap'%((dj<0).sum(),n_,dj.sum(),nc))
CO=CN.corners(s_,Pc,h_,c_,v_);tight=np.zeros(nc,bool)
for t_ in (10,13):
    q_=CO[t_-1];a_,b_=q_['start']-25,q_['end']+25;tight[np.arange(a_,b_)%nc]=True
rt=rad[~tight[J]];ok(rt.min()>=10,'radius at least 10 m outside turn 10 and turn 13: least %.1f m (aim 12 m: %d points under it)'%(rt.min(),(rt<12).sum()))
for i in np.where((rad<10)&~tight[J])[0]: spot('radius under 10 m',i)
print('     tightest radius in turn 10 and turn 13: %.1f m'%rad[tight[J]].min())
kap=np.gradient(np.unwrap(hd))/np.maximum(sl,1e-6);dk=np.abs(np.diff(np.r_[kap,kap[0]]))
ok(dk.max()<.02,'curvature changes smoothly: largest change %.4f 1/m per point (limit 0.02)'%dk.max())
# physics meshes of the lap layout
Tri=[];Kind=[];NodeName=[];bb=(Q.min(0)-30,Q.max(0)+30)
for fn in('west_lafayette.kn5','buildings.kn5','lap.kn5'):
    kk=kn5.read(f'{D}/{fn}')
    for nd in kk['nodes']:
        if nd['cls']!=2 or not nd['name'][:1].isdigit(): continue
        V_=np.frombuffer(kk['raw'],'<f4',nd['nv']*11,nd['v']).reshape(-1,11)[:,:3];I_=np.frombuffer(kk['raw'],'<u2',nd['ni'],nd['i']).reshape(-1,3)
        tri=np.column_stack([V_[:,0],-V_[:,2],V_[:,1]])[I_];cc_=tri[:,:,:2].mean(1);m_=((cc_>bb[0])&(cc_<bb[1])).all(1)
        if m_.any(): Tri.append(tri[m_]);Kind+=[nd['name'].split('_')[0]]*int(m_.sum());NodeName+=[nd['name']]*int(m_.sum())
Tri=np.vstack(Tri);Kind=np.array(Kind);DRIVE={'1ROAD','1KERB','1GRASS','1PAVED','1SAND','1GRAVEL','1DIRT'}
solid=~np.isin(Kind,list(DRIVE));print('     physics: %d triangles near the line, %d of them walls, buildings or other solids'%(len(Tri),solid.sum()))
ST=Tri[solid];SNm=np.array(NodeName)[solid];edges=[LineString(t_[[0,1,2,0],:2]) for t_ in ST];keep_=[i for i,e_ in enumerate(edges) if e_.length>0];edges=[edges[i] for i in keep_];EZ=np.array([(ST[i,:,2].min(),ST[i,:,2].max()) for i in keep_]);WT=STRtree(edges)
def near_solid_name(i):
    c0=Q[i];f0=fw[i];r0=rt_[i];bx=Polygon([c0+f0*half_l+r0*half_w,c0+f0*half_l-r0*half_w,c0-f0*half_l-r0*half_w,c0-f0*half_l+r0*half_w]);near_solid(bx,P3[i,1]);return near_solid.last
def near_solid(g,y,reach=6.):
    """distance from shape g to the nearest solid that reaches the car's height band at road height y (0.3 m below to 1.6 m above)"""
    k_=WT.query(g.buffer(reach));k_=k_[(EZ[k_,1]>y-.3)&(EZ[k_,0]<y+1.6)]
    if not len(k_): return reach
    dd_=[g.distance(edges[q]) for q in k_];q=int(np.argmin(dd_));near_solid.last=SNm[keep_[k_[q]]];return dd_[q]
half_w,half_l=1.0,2.3                                                                      # a car with mirrors: 2.0 m wide, 4.6 m long
fw=step/np.maximum(sl,1e-9)[:,None];rt_=np.column_stack([fw[:,1],-fw[:,0]]);cd=np.zeros(n_);pd_=np.zeros(n_)
for i in range(n_):
    c0=Q[i];f0=fw[i];r0=rt_[i];box_=Polygon([c0+f0*half_l+r0*half_w,c0+f0*half_l-r0*half_w,c0-f0*half_l-r0*half_w,c0-f0*half_l+r0*half_w])
    cd[i]=near_solid(box_,P3[i,1]);pd_[i]=near_solid(Point(c0),P3[i,1])
for i in np.argsort(cd)[:0]: pass
lowc=np.where(cd<1.)[0]
if len(lowc):
    runs=np.split(lowc,np.where(np.diff(lowc)>4)[0]+1)
    for r_ in runs:
        k=r_[np.argmin(cd[r_])];print('     car %.2f m from %s (line %.2f m from it) at %s, lap point %d'%(cd[k],near_solid_name(k),pd_[k],np.round(Q[k]).astype(int),k))
for i in np.where(cd<1.)[0]: spot('car within 1 m of a wall',i)
ok(cd.min()>=1.,"a car on the line (2.0 x 4.6 m) stays at least 1 m from every wall and solid: closest %.2f m (line to wall face %.2f m)"%(cd.min(),pd_.min()))
def through(i):
    g=LineString([Q[i],Q[(i+1)%n_]]);k_=WT.query(g,predicate='intersects');y=P3[i,1];return k_[(EZ[k_,1]>y-.3)&(EZ[k_,0]<y+1.6)]
crossw=[i for i in range(n_) if len(through(i))]
for i in crossw: print('     runs through',sorted(set(SNm[through(i)])),'at',np.round(Q[i],1))
for i in crossw: spot('runs into a wall',i)
ok(not crossw,'the line never runs through a wall: %d steps do'%len(crossw))
# surface under the line and under four wheels
cell={}
for t_,(a_,b_) in enumerate(zip(np.floor(Tri[:,:,:2].min(1)/4).astype(int),np.floor(Tri[:,:,:2].max(1)/4).astype(int))):
    if solid[t_]: continue
    for gx in range(a_[0],b_[0]+1):
        for gy in range(a_[1],b_[1]+1): cell.setdefault((gx,gy),[]).append(t_)
def surf(p,href):
    jj=np.array(cell.get((math.floor(p[0]/4),math.floor(p[1]/4)),[]),int)
    if not len(jj): return 'none'
    a_,b_,c_=Tri[jj,0],Tri[jj,1],Tri[jj,2];v0=c_[:,:2]-a_[:,:2];v1=b_[:,:2]-a_[:,:2];v2=np.asarray(p)[None]-a_[:,:2]
    d00=(v0*v0).sum(1);d01=(v0*v1).sum(1);d11=(v1*v1).sum(1);d20=(v2*v0).sum(1);d21=(v2*v1).sum(1);den=d00*d11-d01*d01
    with np.errstate(all='ignore'): u=(d11*d20-d01*d21)/den;w=(d00*d21-d01*d20)/den
    okk=np.isfinite(u)&(u>=-1e-6)&(w>=-1e-6)&(u+w<=1+1e-6)
    if not okk.any(): return 'none'
    z=a_[okk,2]+u[okk]*(c_[okk,2]-a_[okk,2])+w[okk]*(b_[okk,2]-a_[okk,2]);return Kind[jj[okk][np.argmin(np.abs(z-href))]]
offw=0
for i in range(n_):
    for o_,f_ in ((0,0),(-.8,1.3),(.8,1.3),(-.8,-1.3),(.8,-1.3)):
        if surf(Q[i]+rt_[i]*o_+fw[i]*f_,P3[i,1]) not in('1ROAD','1KERB'): offw+=1;spot('off ROAD/KERB',i);break
ok(offw==0,'the line and all four wheels on ROAD or KERB: %d points are not'%offw)
# two-way streets: the opposite carriageway
TW=np.zeros(nc,bool);tc=cKDTree(Pc)
for jj in range(nc): TW[jj]=any(min(abs(k-jj),nc-abs(k-jj))>60 and Fc[k]@Fc[jj]<-.7 for k in tc.query_ball_point(Pc[jj],14.))
def blocked(a,b,y):
    g=LineString([a,b]);k_=WT.query(g,predicate='intersects');return bool(((EZ[k_,1]>y-.3)&(EZ[k_,0]<y+1.6)).any())
st0=not blocked(Pc[J[0]],Q[0],P3[0,1]);ok(st0,'the line starts in the lap\'s own carriageway at the start line (no wall between it and the lap\'s centre)')
if not st0: spot('opposite carriageway',0)
# the two directions of a shared street: where no wall stands between them they must be well apart
opp=[(a,b) for a,b in cKDTree(Q).query_pairs(14.) if min(abs(a-b),n_-abs(a-b))>80 and fw[a]@fw[b]<-.7]
open_=[(a,b,float(np.hypot(*(Q[a]-Q[b])))) for a,b in opp if not blocked(Q[a],Q[b],max(P3[a,1],P3[b,1]))]
close_=[x for x in open_ if x[2]<4.]
for a,b,_ in close_: spot('opposite carriageway',a)
ok(not close_,'the two directions of a shared street: %d pairs of points face each other within 14 m, %d of them with no wall between; least gap with no wall %.1f m (limit 4 m); with the line never through a wall and always moving forward, it cannot reach the other carriageway'%(len(opp),len(open_),min([x[2] for x in open_],default=99)))
# the game's lookup grid: a car anywhere within 2.5 m of the line must be found on its own part of the lap
b=open(FL,'rb').read();o=16+20*fb['n']+4+72*fb['ne']+4;mx_=np.array(struct.unpack_from('<3f',b,o));mn_=np.array(struct.unpack_from('<3f',b,o+12));o+=24
nb_,cs_,nx_=struct.unpack_from('<ifi',b,o);o+=12;GR=[]
for _ in range(nx_):
    nz_=struct.unpack_from('<i',b,o)[0];o+=4;GR.append(np.frombuffer(b,'<i4',nz_*11,o).reshape(nz_,11)[:,1:]);o+=nz_*44
nrm=np.column_stack([-fw[:,1],fw[:,0]]);wl=0;wlp=set();tries=0;skipped=0
for i in range(n_):
    for o_ in np.linspace(-2.5,2.5,11):
        for al in (0,.5):
            p=Q[i]+nrm[i]*o_+fw[i]*al*sl[i]
            if o_ and (blocked(Q[i],p,P3[i,1]) or near_solid(Point(p),P3[i,1],reach=1.05)<1.0): skipped+=1;continue      # a car cannot be there: across a wall, or its centre within half a car of a solid
            tries+=1;ix=int((p[0]-mn_[0])//cs_);iz=int((-p[1]-mn_[2])//cs_)
            if not(0<=ix<nx_ and 0<=iz<len(GR[ix])): wl+=1;wlp.add(i);continue
            ids=GR[ix][iz];k_=ids[np.argmin(np.hypot(*(Q[ids]-p).T))]
            if min(abs(k_-i),n_-abs(k_-i))>15: wl+=1;wlp.add(i)
for i in sorted(wlp): spot('game lookup finds the wrong part of the lap',i)
ok(wl==0,"the game's lookup grid finds the right part of the lap for a car up to 2.5 m either side of the line: %d of %d tries wrong, at %d line points (%d positions left out: a car cannot be there)"%(wl,tries,len(wlp),skipped))
# speeds that match the line
v=E[:,0].astype(float);latg=v**2*np.abs(kap)/9.81;acc=(np.roll(v,-1)**2-v**2)/(2*np.maximum(sl,1e-6))/9.81
for i in np.where(latg>2.3)[0]: spot('too fast for the bend',i)
ok(latg.max()<=2.3 and acc.min()>=-2.6 and acc.max()<=1.3,'speeds match the line: cornering up to %.2f g (limit 2.3), braking up to %.2f g (limit 2.6), accelerating up to %.2f g (limit 1.3), %.0f to %.0f km/h'%(latg.max(),-acc.min(),acc.max(),v.min()*3.6,v.max()*3.6))
gb=E[:,1:3];ok(((gb>=0)&(gb<=1)).all() and not ((gb[:,0]>.05)&(gb[:,1]>.05)).any(),'throttle and brake between 0 and 1, never both')
if not LINE:
    pp=read(f'{L}/ai/pit_lane.ai')['a']['p'].astype(float);pq=np.column_stack([pp[:,0],-pp[:,2]]);tq=cKDTree(Q)
    for nm_,a_,b_ in (('leaves',0,1),('joins',-1,-2)):
        d_,k_=tq.query(pq[a_]);hp=pq[a_]-pq[b_] if a_==-1 else pq[b_]-pq[a_];ang=np.degrees(np.arccos(np.clip((hp/np.linalg.norm(hp))@fw[k_],-1,1)))
        ok(d_<.5 and ang<15,'pit lane %s the racing line cleanly: %.2f m off it, heading %.1f deg off (limits 0.5 m, 15 deg)'%(nm_,d_,ang))
if not LINE:                                                                # the pit lane as written: on the road, clear of every solid
    py=read(f'{L}/ai/pit_lane.ai')['a']['p'].astype(float);pq2=np.column_stack([py[:,0],-py[:,2]]);pf=np.gradient(pq2,axis=0);pf/=np.linalg.norm(pf,axis=1)[:,None];pr=np.column_stack([pf[:,1],-pf[:,0]])
    pc=[];poff=0;worst=None
    for i in range(len(pq2)):
        c0=pq2[i];bx=Polygon([c0+pf[i]*half_l+pr[i]*half_w,c0+pf[i]*half_l-pr[i]*half_w,c0-pf[i]*half_l-pr[i]*half_w,c0-pf[i]*half_l+pr[i]*half_w]);pc.append(near_solid(bx,py[i,1]))
        if pc[-1]==min(pc): worst=(i,near_solid.last if hasattr(near_solid,'last') else '',np.round(c0,1))
        for o_,f_ in ((0,0),(-.8,1.3),(.8,1.3),(-.8,-1.3),(.8,-1.3)):
            if surf(c0+pr[i]*o_+pf[i]*f_,py[i,1]) not in('1ROAD','1KERB'): poff+=1;print('     pit lane wheel on %s at %s'%(surf(c0+pr[i]*o_+pf[i]*f_,py[i,1]),np.round(c0+pr[i]*o_+pf[i]*f_,1)));break
    ok(min(pc)>=1.,'pit lane: a car on it stays at least 1 m from every wall and solid: closest %.2f m (%s at %s)'%(min(pc),worst[1],worst[2]))
    ok(poff==0,'pit lane: the line and all four wheels on ROAD or KERB: %d of %d points are not'%(poff,len(pq2)))
if BADS: json.dump(dict(file=FL,spots=spots,points=Q.tolist()),open(BADS,'w'))
