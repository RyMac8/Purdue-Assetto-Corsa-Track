"""Step 10: trees at the spots, heights and crown sizes found in the LiDAR scan -> trees.kn5"""
from common import *
import sys,pickle;sys.path.insert(0,'scripts')
from gl import Surf,impostor
from kn5write import KN5,Batch,dds
import trees_tex as TT,ground as GR
from scipy.ndimage import gaussian_filter as GF,maximum_filter,distance_transform_edt as EDT
from scipy.spatial import cKDTree
from shapely import contains_xy,prepare
from shapely.ops import unary_union
from shapely.geometry import Point,LineString,Polygon,box
OUT='build/west_lafayette';sh=pickle.load(open('data/shapes.pkl','rb'));road,area=sh['road'],sh['area'];S=Surf(np.load('data/surface.npy'));t=np.load('data/terrain.npz');c=np.load('data/canopy.npz');top,multi,n=c['top'].astype(float),c['multi'],c['n'];rng=np.random.default_rng(9)
HS=pickle.load(open('data/houses.pkl','rb'));bl=unary_union([p.buffer(.9) for p in HS['polys']]);prepare(bl)
from lanes import PAVED
import river as RV
porch=unary_union([f.buffer(.05) for f in HS['feet'].values()]);near_h=porch.buffer(2.4);close_h=porch.buffer(1.3);lots=unary_union([Polygon(p).buffer(1.) for p in PAVED]);wet=RV.water()[0][0].buffer(.5);clear_porch=box(-409.5,176,-399,197).union(box(396,-606,414.5,-583));[prepare(q) for q in(near_h,close_h,lots,wet)]
from scipy.ndimage import zoom
g=np.repeat(np.repeat(t['ground'],2,0),2,1);h=top-g;h=np.where(np.isfinite(h),h,-1.);gy,gx=np.mgrid[0:h.shape[0],0:h.shape[1]];ex,ny=X0+(gx+.5)*.5,Y0+(gy+.5)*.5
inb=contains_xy(bl,ex.ravel(),ny.ravel()).reshape(h.shape);dk=contains_xy(unary_union([LineString(c_).buffer(H+1.5) for _,d,c_,nl,tot,pr,ti,H in sh['brs']]),ex.ravel(),ny.ravel()).reshape(h.shape)
h[inb|dk|(h>42)]=-1;veg=GF((multi>0).astype(float),2.)/np.maximum(GF((n>0).astype(float),2.),.05)                        # leaves and branches split the laser pulse; wires and cars mostly don't
C=GF(maximum_filter(h,3),1.1);P=[]
for lo,hi,r in((15,45,9),(8,15,7),(3.6,8,5)):
    mx=maximum_filter(C,size=r);k=(C==mx)&(C>=lo)&(C<hi)&(veg>.16);y,x=np.where(k);P.append(np.column_stack([ex[y,x],ny[y,x],C[y,x]]))
P=np.vstack(P)
from campus_marks import TOWER,FOUNT,MACKEY,STAD                                          # the scan also saw the fountain's fins, the tower and the stadium stands: no trees there
_w=next(z for z in GR.osm() if z['type']=='way' and z['id']==STAD);no_=unary_union([Point(*FOUNT).buffer(13),Point(*TOWER).buffer(7),Point(*MACKEY[:2]).buffer(52),Polygon(ll([(q['lat'],q['lon']) for q in _w['geometry']])).buffer(3)]);P=P[~contains_xy(no_.union(box(-1997,380,-1924,436.5)),P[:,0],P[:,1])]          # and the steel towers of the substation on Stadium Avenue
P=P[contains_xy(area.buffer(26).union(area.buffer(130).intersection(box(380,Y0,X1,Y1))),P[:,0],P[:,1])];P=P[contains_xy(area,P[:,0],P[:,1])&~contains_xy(taken()[0].buffer(26),P[:,0],P[:,1])] if AREA else P;P=P[np.argsort(-P[:,2])];keep=[];kd=cKDTree(P[:,:2]);dead=np.zeros(len(P),bool)
for i in range(len(P)):
    if dead[i]: continue
    keep.append(i)
    for j in kd.query_ball_point(P[i,:2],1.6+.16*P[i,2]): dead[j]=True
T=P[keep];print('treetops found',len(P),'kept',len(T))
# trunks may not stand on pavement: slide them to the edge, or drop them
svc=unary_union([LineString(q).buffer(w/2+.3) for q,w in GR.shapes()['svc']+GR.shapes()['path']]);noway=unary_union([road.buffer(1.1),svc]);prepare(noway);ok=[];mv=0;pd=0
for i,(x,y,z) in enumerate(T):
    p=Point(x,y)
    if clear_porch.contains(p) or lots.contains(p) or wet.contains(p) or (z<8 and near_h.contains(p)): pd+=1;continue          # nothing growing through porches (Vine house above all), on the new lots or in the river
    if close_h.contains(p):                                                    # a tall tree stays, but its trunk stands clear of the house
        q=near_h.boundary.interpolate(near_h.boundary.project(p));x,y=q.x,q.y;p=q
        if bl.contains(p) or noway.contains(p): pd+=1;continue
    if noway.contains(p):
        q=noway.boundary.interpolate(noway.boundary.project(p));d=np.array([q.x-x,q.y-y]);l=np.linalg.norm(d)
        if l>.24*z+1.2: continue
        x,y=np.array([x,y])+d*(l+.25)/max(l,1e-6);mv+=1
        if noway.contains(Point(x,y)) or bl.contains(Point(x,y)): continue
    ok.append((x,y,z))
HEDGE=[(-1996.2+3.94*i,434.6,3.1) for i in range(19)]+[(x_,y_,h_) for x_,y_,h_ in((-1966.5,377,4.2),(-1963,376.5,4.),(-1955,377,4.2),(-1951.5,378,4.4),(-1948,379.2,4.6),(-1944.5,377.5,4.2),(-1941,379,4.6),(-1937,379.5,4.8),(-1932.5,378,4.4),(-1930,378.5,4.2),(-1926,377.5,4.6),(-1920.5,383,7.))]          # small evergreens round the substation, counted on the CC0 aerial photo of 2023, heights guessed
ok=[q for q in ok if not(X0<-2000 and -1970<q[0]<-1918 and 373<q[1]<386)]+(HEDGE if X0<-2000 else [])
ok=ok+[(-219.9,-639.7,4.6),(-223.5,-648.,4.3),(-227.,-656.2,4.7),(-230.6,-664.5,4.4),(-234.2,-672.7,4.6)]          # young trees in the new sidewalk on South Salisbury Street (seen in 2026, count and spacing about right)
T=np.array(ok);print('trees planted',len(T),'| moved to the curb',mv,'| left out at porches, lots and water',pd);d2=cKDTree(T[:,:2]).query(T[:,:2],k=4)[0][:,1:].mean(1)
R=np.clip(np.minimum(.21*T[:,2]+1.5,d2*.85+1.1),1.4,8.5)
# evergreens keep their needles: green pixels in the leaf-off aerial photo
m=merc(T[:,:2]);ci=((m[:,0]-GR.M['x0'])/GR.M['px']).astype(int);ri=((GR.M['y1']-m[:,1])/GR.M['px']).astype(int);W=3;px=np.stack([GR.ort[np.clip(ri+a,0,GR.ort.shape[0]-1),np.clip(ci+b,0,GR.ort.shape[1]-1)] for a in range(-W,W+1,2) for b in range(-W,W+1,2)]).astype(float).mean(0);gi=px[:,1]-(px[:,0]+px[:,2])/2;con=(gi>3.2)&(T[:,2]>5);con|=np.isin(np.round(T[:,0]*100+T[:,1]*1e5),[round(x_*100+y_*1e5) for x_,y_,_ in HEDGE]);print('evergreens',int(con.sum()),'of',len(T))
gT=RV.carve(t['ground'])[0]-Z0
def G_(x,y):
    g0=float(gT[int(np.clip(y-Y0,0,gT.shape[0]-1)),int(np.clip(x-X0,0,gT.shape[1]-1))]);return float(RV.beyond(np.array([[x,y]]),np.array([g0]))[0]) if x>X1 else g0
# ---- model trees, 1 m tall and 1 m crown radius, stretched to size
CEN=[]
def quad(c,u,v,n,cell):
    a,b=cell;x0,x1,y0,y1=a/4+.002,(a+1)/4-.002,b/2+.004,(b+1)/2-.004;V=np.array([c-u-v,c+u-v,c+u+v,c-u+v]);CEN.append(np.tile(c,(4,1)));return V,np.tile(n,(4,1)),np.array([[x0,y1],[x1,y1],[x1,y0],[x0,y0]]),np.array([[0,1,2],[0,2,3],[0,2,1],[0,3,2]])
def cat(L):
    o=0;a=[[],[],[],[]]
    for V,N,U,F in L: a[0].append(V);a[1].append(N);a[2].append(U);a[3].append(F+o);o+=len(V)
    return [np.vstack(q) for q in a]
def tube(p0,p1,r0,r1,k=6):
    d=p1-p0;d/=np.linalg.norm(d);a=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [1.,0,0]);a/=np.linalg.norm(a);b=np.cross(d,a);th=np.linspace(0,2*np.pi,k+1);D=np.outer(np.cos(th),a)+np.outer(np.sin(th),b);V=np.vstack([p0+D*r0,p1+D*r1]);F=[]
    for i in range(k): F+=[[i,i+1,k+2+i],[i,k+2+i,k+1+i]]
    F=np.array(F);f=np.cross(V[F[0][1]]-V[F[0][0]],V[F[0][2]]-V[F[0][0]])
    if f@D[0]<0: F=F[:,::-1]
    return V,np.vstack([D,D]),np.column_stack([np.tile(np.linspace(0,1,k+1),2),np.r_[np.zeros(k+1),np.full(k+1,np.linalg.norm(p1-p0)*8)]]),F
def decid(seed,kind,low=.22,cards=38):
    """trunk with limbs (h units) and leaf cards spread over an egg-shaped crown"""
    r=np.random.default_rng(seed);W=[];L=[];cy=(1+low)/2;ry=(1-low)/2;asp=.34
    top_=np.array([r.normal()*.02,.62,r.normal()*.02]);k1=np.array([r.normal()*.006,.14,r.normal()*.006]);k2=np.array([top_[0]*.5,.34,top_[2]*.5]);W.append(tube(np.array([0,-.03,0.]),np.array([0,.012,0.]),.034,.0225,8));W.append(tube(np.array([0,.012,0.]),k1,.0225,.0175,7));W.append(tube(k1,k2,.0175,.0135,6));W.append(tube(k2,top_,.0135,.005,5))
    for i in range(7):
        a=i*2.4+r.uniform(0,.6);y=.22+.055*i;f=np.interp(y,[0,.14,.34,.62],[0,0,.5,1.]);b0=np.array([top_[0]*f,y,top_[2]*f]);ln=r.uniform(.13,.19)*(1-.04*i);b1=b0+[np.cos(a)*ln*.5,.06+.03*r.random(),np.sin(a)*ln*.5];a2=a+r.normal()*.35;b2=b1+[np.cos(a2)*ln*.62,.10+.05*r.random(),np.sin(a2)*ln*.62];W.append(tube(b0,b1,.0085,.0055,4));W.append(tube(b1,b2,.0055,.0016,3));a3=a+r.choice([-1,1])*.8;W.append(tube(b1,b1+[np.cos(a3)*ln*.5,.07,np.sin(a3)*ln*.5],.004,.0012,3))
    for i in range(cards):
        z=1-2*(i+.5)/cards;a=i*2.39996+r.uniform(-.25,.25);q=np.array([np.cos(a)*np.sqrt(1-z*z),z,np.sin(a)*np.sqrt(1-z*z)]);f=r.uniform(.52,.80);c=np.array([q[0]*f*asp,cy+q[1]*f*ry,q[2]*f*asp]);nrm=(q if i%5<2 else np.cross(q,[0,1,0])/(np.linalg.norm(np.cross(q,[0,1,0]))+1e-6)*(1 if i%2 else -1))+r.normal(size=3)*.38;nrm/=np.linalg.norm(nrm)   # over half the cards stand side-on, so the crown's outline shows leaves and not card edges
        u=np.cross(nrm,[0,1,0]);u=u/np.linalg.norm(u) if np.linalg.norm(u)>.1 else np.array([1.,0,0]);v=np.cross(u,nrm);v=v if v[1]>0 else -v;s=(.155 if cards<50 else .135)*r.uniform(.85,1.2);L.append(quad(c,u*s,v*s*1.0,(q*.6+[0,.8,0])/np.linalg.norm(q*.6+[0,.8,0]),(kind,0 if z+r.normal()*.28>-.12 else 1)))
    q=np.vstack(CEN[-cards:]);return cat(W),cat(L)+[q],asp
def conif(seed):
    """spruce: 19 whorls of drooping branches, each card rolled a little so the tree is full from the side too, and a shell of upright sprays"""
    r=np.random.default_rng(seed);W=[tube(np.array([0,-.03,0.]),np.array([0,.95,0.]),.014,.002,5)];L=[];asp=.2
    for k in range(19):
        y=.06+.88*(k/18)**.94;R_=asp*(1.05-y)*1.10*(1+.07*r.normal());m=7 if k<7 else 6 if k<13 else 4
        for i in range(m):
            a=2*np.pi*i/m+k*1.31+r.normal()*.16;d=np.array([np.cos(a),-.50+.75*y+r.normal()*.08,np.sin(a)]);d/=np.linalg.norm(d);s=np.cross(d,[0,1,0]);s/=np.linalg.norm(s);nn=np.cross(s,d);nn=nn if nn[1]>0 else -nn;ro=r.choice([-1,1])*r.uniform(.35,1.05);s=s*np.cos(ro)+nn*np.sin(ro);c=np.array([0,y,0])+d*R_*.53
            L.append(quad(c,d*R_*.57,s*max(R_*.46,.020),np.array([d[0],.55,d[2]]),(3,0 if r.random()<.55 else 1)))
    for k in range(26):
        y=.10+.80*(k+.5)/26;R_=asp*(1.05-y)*.66;a=k*2.39996;d=np.array([np.cos(a),0,np.sin(a)]);s=np.cross(d,[0,1,0]);L.append(quad(np.array([0,y,0])+d*R_,np.array([d[0]*.035,-.055,d[2]*.035]),s*max(R_*.62,.02),np.array([d[0],.4,d[2]]),(3,k%2)))
    for q in(0,1): L.append(quad(np.array([0,.945,0]),np.array([0,.07,0]),np.array([.026,0,0]) if q else np.array([0,0,.026]),np.array([0,1.,0]),(3,0)))
    return cat(W),cat(L)+[None],asp
VAR=[decid(1,0),decid(2,1,.2),decid(3,2,.16),decid(4,0,.2,64),decid(5,1,.24,64),conif(6),conif(7)]
K=KN5();lv=TT.real_leaves();bk=dds(TT.real_bark());K.texture('leaves.dds',dds(lv));K.texture('bark.dds',bk);ML=K.material('leaves','leaves.dds',shader='ksTree',at=1,ksAmbient=.40,ksDiffuse=.22,ksAlphaRef=.45);MB=K.material('bark','bark.dds',ksAmbient=.36,ksDiffuse=.34)
# far-away versions: a picture of each model on two crossed cards
IM=Image=None
from PIL import Image
sheet=Image.new('RGBA',(2048,2048),(60,80,40,0));os.makedirs('build/tmp',exist_ok=True);dims=[]
for i,(w,l,asp) in enumerate(VAR):
    q=KN5();q.texture('leaves.dds',dds(lv));q.texture('bark.dds',bk);a=q.material('leaves','leaves.dds',shader='ksTree',at=1,ksAlphaRef=.45);b=q.material('bark','bark.dds');H_=10.
    q.mesh('w',w[0]*H_,w[1],w[2],w[3],b);q.mesh('l',l[0]*H_,l[1],l[2],l[3],a);q.save('build/tmp/t.kn5');W_=max(np.abs(l[0][:,0]).max(),np.abs(l[0][:,2]).max())*2.04*H_;yt=l[0][:,1].max()*H_*1.01;sheet.paste(impostor('build/tmp/t.kn5',W_,yt,512,1024),(i%4*512,i//4*1024));dims.append((W_/H_/2,yt/H_))
K.texture('far.dds',dds(sheet));MF=K.material('far_trees','far.dds',shader='ksTree',at=1,ksAmbient=.40,ksDiffuse=.22,ksAlphaRef=.4);sheet.save('data/far.png')
near,wood,far=Batch(100.),Batch(100.),Batch(100.);col=[]
import clearway as CW
hnear,hwood,hfar,hcol=Batch(1e6),Batch(1e6),Batch(1e6),[]                         # trees the lap's walls need out of the way, kept for free roam
for (x,y,z),rad,cn in zip(T,R,con):
    away=CW.held('trees',(x,y));bn,bw,bf,bc=(hnear,hwood,hfar,hcol) if away else (near,wood,far,col)
    i=int(rng.choice([5,6])) if cn else int(rng.choice([3,4,3,4,2])) if z>13 else int(rng.integers(0,3));w,l,asp=VAR[i];a=rng.uniform(0,2*np.pi);ca,sa=np.cos(a),np.sin(a);M=np.array([[ca,0,sa],[0,1,0],[-sa,0,ca]]);gy_=S([(x,y)])[0];gy_=gy_ if np.isfinite(gy_) else G_(x,y)
    if cn: rad=min(rad,.22*z+.6)
    sx=rad/asp/1.12;sc=np.array([sx,z/ (1.03),sx]);o=np.array([x,gy_,-y]);ws=np.array([z*.62+2.5]*3);ws[1]=sc[1]
    wv=(w[0]*ws)@M.T+o;bw.add(MB,wv,w[1]@M.T,w[2],w[3],at=o);LV=l[0]*sc if l[4] is None else l[4]*sc+(l[0]-l[4])*min(sx*1.12,sc[1]*.62);bn.add(ML,LV@M.T+o,l[1],l[2],l[3],at=o)
    hw,yt=dims[i][0]*sx,dims[i][1]*sc[1];u0,v0=(i%4)/4,(i//4)/2
    for q in(0,1):
        d=np.array([ca,0,sa]) if q==0 else np.array([-sa,0,ca]);V=np.array([o-d*hw,o+d*hw,o+d*hw+[0,yt,0],o-d*hw+[0,yt,0]]);bf.add(MF,V,np.tile([0,1.,0],(4,1)),[[u0+.002,v0+.498],[u0+.248,v0+.498],[u0+.248,v0+.002],[u0+.002,v0+.002]],[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],at=o)
    if z>4: bc.append((x,y,gy_,max(.12,.019*ws[0])))
# the far bank of the Wabash, which the laser scan doesn't reach: a belt of picture trees
R_=RV.water()[0][0];eg=R_.boundary;bank=Batch(200.);nb=0
for k in range(60000):
    if nb>=1500: break
    x,y=rng.uniform(380,RV.XE-20),rng.uniform(Y0+5,Y1-5);p=Point(x,y);d_=R_.distance(p)
    if not 2.5<d_<60 or rng.random()>np.exp(-d_/32) or area.buffer(30).contains(p) or (x<X1-3 and x<eg.interpolate(eg.project(p)).x): continue
    e=G_(x,y);z=rng.uniform(9,22);i=int(rng.integers(0,5));sx=rng.uniform(3.2,5.5)/VAR[i][2]/1.12;hw,yt=dims[i][0]*sx,dims[i][1]*z/1.03;u0,v0=(i%4)/4,(i//4)/2;a=rng.uniform(0,np.pi);nb+=1;o=np.array([x,e-.2,-y])
    for q in(0,np.pi/2):
        d=np.array([np.cos(a+q),0,np.sin(a+q)]);V=np.array([o-d*hw,o+d*hw,o+d*hw+[0,yt,0],o-d*hw+[0,yt,0]]);bank.add(MF,V,np.tile([0,1.,0],(4,1)),[[u0+.002,v0+.498],[u0+.248,v0+.498],[u0+.248,v0+.002],[u0+.002,v0+.002]],[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],at=o)
bank.write(K,'bank',shadow=False);print('trees on the far bank',nb)
LOD=170.;a=near.write(K,'tree',near=0.,far=LOD);b=wood.write(K,'trunk',near=0.,far=LOD);c_=far.write(K,'treefar',near=LOD,far=0.,shadow=False);K.save(f'{OUT}/trees.kn5','trees');print('trees.kn5',os.path.getsize(f'{OUT}/trees.kn5')>>20,'MB | triangles: near leaves',a,'trunks',b,'far',c_,'| meshes',len(K.nodes));pickle.dump(np.array(col),open('data/trunks.pkl','wb'))
CW.keep('trees',[(hnear,'tree',dict(near=0.,far=LOD)),(hwood,'trunk',dict(near=0.,far=LOD)),(hfar,'treefar',dict(near=LOD,far=0.,shadow=False))],{i:(m[0],m[1][0],dict(shader=m[2],at=m[4],**m[6])) for i,m in enumerate(K.mat)},hcol)
