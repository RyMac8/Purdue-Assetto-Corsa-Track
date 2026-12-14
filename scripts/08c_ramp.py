"""Step 8c: the Wiggins ramp runs in a deep cut between two retaining walls. On top of them: coping, chain-link fence and (upper street side) a steel guardrail; at the foot a concrete barrier.
Taken from street photos (Mapillary, 2015-2021, looked at only). The fence and guardrail also stop a car from dropping 5-9 m: a replay showed that such a fall goes straight through the single-sheet ground. -> rails.kn5"""
from common import *
import sys,pickle;sys.path.insert(0,'scripts')
from kn5write import KN5,Batch,dds
from gl import Surf
import tex as TX,skin as SK
from PIL import Image,ImageDraw
from scipy.ndimage import median_filter,gaussian_filter1d as G1
from shapely.geometry import LineString
S=Surf(np.load('data/surface.npy'));K=KN5();B=Batch();BF=Batch();solid=[]
GUIDE={'n':[(-100,-118),(-60,-127),(-20,-139),(20,-153),(60,-170),(84,-181),(94,-187)],'s':[(-165,-113.5),(-100,-129),(-60,-139),(-20,-151),(20,-166),(60,-186),(88,-200)]}
def mat(n,im,a=.40,d=.38,**k): K.texture(n+'.dds',dds(im));return K.material(n,n+'.dds',ksAmbient=a,ksDiffuse=d,**k)
CO=mat('rampconc',SK.img(SK.neutral(SK.cc('Concrete030','Color',1024),1.,.09,.4)*np.array([204,197,180])));GS=mat('galvanised',TX.flat((158,162,164),.04),ksSpecular=.25,ksSpecularEXP=40.)
n=512;im=Image.new('RGBA',(n*2,n*2),(168,172,174,0));d=ImageDraw.Draw(im);c=n*2//8                     # 8 x 8 diamonds of 6 cm
for i in range(-8,17): d.line([(i*c,0),(i*c+2*n,2*n)],fill=(172,176,178,255),width=9);d.line([(i*c,0),(i*c-2*n,2*n)],fill=(150,154,157,255),width=9)
a=im.getchannel('A').resize((n,n),Image.LANCZOS);im=im.convert('RGB').resize((n,n),Image.LANCZOS);f=np.asarray(im).copy();f[:]=(164,168,170);im=Image.fromarray(f);im.putalpha(a);K.texture('chainlink.dds',dds(im));CL=K.material('chainlink','chainlink.dds',shader='ksPerPixelAlpha',blend=1,depth=1,ksAmbient=.42,ksDiffuse=.40)
def quad(m,V,uv,two=False):
    b=BF if m==CL else B;V=np.array(V,float);nn=np.cross(V[1]-V[0],V[2]-V[0]);nn/=np.linalg.norm(nn)+1e-9;b.add(m,V,np.tile(nn,(4,1)),uv,[[0,1,2],[0,2,3]])
    if two: b.add(m,V,np.tile(-nn,(4,1)),uv,[[0,2,1],[0,3,2]])
def strip(m,A,C,sv,h,two=False,tex=1.):
    """quads between two 3D lines; sv = metres along"""
    for i in range(len(A)-1): quad(m,[A[i],A[i+1],C[i+1],C[i]],np.array([[sv[i],h],[sv[i+1],h],[sv[i+1],0],[sv[i],0]])*tex,two)
def post(m,p,w,h0,h1):
    x,z=p;e=[(-w,-w),(w,-w),(w,w),(-w,w)]
    for (a,b),(c_,d_) in zip(e,e[1:]+e[:1]): quad(m,[[x+c_,h0,-(z+d_)],[x+a,h0,-(z+b)],[x+a,h1,-(z+b)],[x+c_,h1,-(z+d_)]],[[0,0],[.1,0],[.1,1],[0,1]],True)
P3=lambda p,h:np.column_stack([p[:,0],h,-p[:,1]]);tot={}
for side,g in GUIDE.items():
    g=LineString(g);s=np.arange(0,g.length,.5);p=np.array([g.interpolate(q).coords[0] for q in s]);t=np.gradient(G1(p,4,axis=0,mode='nearest'),axis=0);t/=np.linalg.norm(t,axis=1)[:,None];N=np.column_stack([-t[:,1],t[:,0]])*(1 if side=='n' else -1);u=np.arange(-5,6.01,.125)
    Z=np.stack([S(p+N*q) for q in u],1);dz=Z[:,4:]-Z[:,:-4];i=np.nanargmax(dz[:,8:-20],1)+8;r=np.arange(len(s));hi=Z[r,np.minimum(i+8,len(u)-1)];lo=Z[r,np.maximum(i-2,0)]
    top=np.array([next((u[j] for j in range(i[k],min(i[k]+12,len(u))) if Z[k,j]>hi[k]-.22),u[i[k]+6]) for k in r]);foot=np.array([next((u[j] for j in range(i[k]+4,max(i[k]-8,0),-1) if Z[k,j]<lo[k]+.25),u[i[k]]) for k in r])
    sm=lambda a,w=9,q=3.:G1(median_filter(a,w,mode='nearest'),q,mode='nearest');top,foot,hi,lo=sm(top),sm(foot),sm(hi,9,4.),sm(lo,9,4.);step=hi-lo;ok=step>.9;k0=int(np.argmax(ok));k1=len(ok)-int(np.argmax(ok[::-1]));e=slice(k0,k1);s,p,N,top,foot,hi,lo=s[e]-s[k0],p[e],N[e],top[e],foot[e],hi[e],lo[e];sg=1 if side=='n' else -1
    T=p+N*(top+.05)[:,None];F=p+N*foot[:,None];o=slice(None,None,sg)                                       # keeps every quad facing outwards on both sides
    I=T-N*.22;O=T+N*.22;h=hi+.22;A,C=P3(I,h),P3(O,h);strip(CO,A[o],C[o],s[o]*.4,.2);strip(CO,P3(I,lo*.0+hi-.9)[o],A[o],s[o]*.4,.5,True);strip(CO,P3(O,hi-.3)[o],C[o],s[o]*.4,.3,True)           # coping
    q0,q1,q2=F-N*.20,F-N*.14,F+N*.06;L0,L1,L2=P3(q0,lo-.35),P3(q0+N*.02,lo+.62),P3(q2,lo+.95);strip(CO,L0[o],L1[o],s[o]*.4,.4,True);strip(CO,L1[o],L2[o],s[o]*.4,.2,True);solid.append((L0,L1,s));solid.append((L1,L2,s))     # barrier foot
    H=1.75;strip(CL,P3(T,h)[o],P3(T,h+H)[o],s[o]/.5,H/.5,True)                                              # fence
    for j in range(0,len(s),6): post(GS,T[j],.03,h[j]-.1,h[j]+H+.05)
    for q in(H,): strip(GS,P3(T-N*.02,h+q-.03)[o],P3(T-N*.02,h+q+.03)[o],s[o],.1,True)
    for w in(-.1,.1): solid.append((P3(T+N*w,hi-.6),P3(T+N*w,hi+1.6),s))
    if side=='n':                                                                    # guardrail of the upper street: two W beams on steel posts
        m_=hi-lo>1.6;R_=T+N*.95;zr=S(R_);zr=np.where(np.isfinite(zr),zr,hi);zr=G1(zr,3,mode='nearest');v=np.flatnonzero(m_);v=slice(v[0],v[-1]+1)
        for b in(.42,.74):
            f0=R_+N*.06
            for (o0,h0),(o1,h1) in zip(((.02,-.155),(.08,-.09),(.02,0),(.08,.09)),((.08,-.09),(.02,0),(.08,.09),(.02,.155))): strip(GS,P3(R_+N*o0,zr+b+h0)[v],P3(R_+N*o1,zr+b+h1)[v],s[v],.1,True)
        for j in range(v.start,v.stop,4): post(GS,R_[j]-N[j]*.06,.05,zr[j]-.2,zr[j]+.86)
        for w in(-.12,.10): solid.append((P3(R_+N*w,zr-.1)[v],P3(R_+N*w,zr+1.1)[v],s[v]))
    tot[side]=(round(float(s[-1])),round(float(step.max()),1))
# ---- any other high edge near a street (retaining walls, sunken yards): stone wall face, coping and a black railing on top, solid, so nobody drives off it
from scipy.ndimage import minimum_filter as MIN,maximum_filter as MAX,label as LAB
from shapely.geometry import box as BX,Polygon as PO,MultiLineString as ML
from shapely.ops import unary_union as UU,linemerge as LMG
from shapely import contains_xy,prepare
ST=mat('stonewall',SK.img(SK.neutral(SK.cc('Concrete030','Color',1024),1.,.12,.5)*np.array([212,203,186])));RK=mat('blackrail',TX.flat((26,27,29),.03),ksSpecular=.2,ksSpecularEXP=30.)
Z_=np.load('data/surface.npy');q_=(X1-X0)/(Z_.shape[1]-1);k_=int(round(1.6/q_));hi_,lo_=MAX(Z_,2*k_+1),MIN(Z_,2*k_+1);band=(hi_-lo_)>2.2;nr=pickle.load(open('data/shapes.pkl','rb'))['road'].buffer(15);prepare(nr);L_,n_=LAB(band,np.ones((3,3)));edge=0.;PL=[];OP_=json.load(open('data/open_edges.json')) if os.path.exists('data/open_edges.json') else [];OP_=UU([__import__('shapely').Point(*p).buffer(3.5) for p in OP_]) if OP_ else PO()
import scarp as WL
WZ_=WL.zone(2.6)
def edgewall(p,N,h,l,s,face=False):
    """stone face, coping and railing along p; N points to the high side, h and l are the two ground heights"""
    e=p-N*.25;f=p+N*.15
    for i_ in range(len(s)-1): quad(ST,[[e[i_,0],l[i_]-.6,-e[i_,1]],[e[i_+1,0],l[i_+1]-.6,-e[i_+1,1]],[e[i_+1,0],h[i_+1]+.32,-e[i_+1,1]],[e[i_,0],h[i_]+.32,-e[i_,1]]],np.array([[s[i_],h[i_]-l[i_]+.9],[s[i_+1],h[i_+1]-l[i_+1]+.9],[s[i_+1],0],[s[i_],0]])*.4,True)
    strip(ST,P3(f,h-.4),P3(f,h+.32),s,.3,True,.4);strip(CO,P3(e-N*.05,h+.32),P3(f+N*.05,h+.32),s,.2,True)
    for y0,y1 in((.62,.66),(.86,.90),(1.12,1.18)): strip(RK,P3(p,h+y0),P3(p,h+y1),s,.1,True)
    for j in range(0,len(s),3): post(RK,p[j],.03,h[j]+.3,h[j]+1.2)
    for w in(-.06,.06): solid.append((P3(p+N*w,h-.8),P3(p+N*w,h+1.3),s))
    if face: solid.append((P3(p-N*.26,l-.3),P3(p-N*.26,h+.3),s))
for c_,N_,s_ in WL.faces(.6):                                                       # measured walls: the whole length, down to where both streets meet
    h_,l_=S(c_+N_*.5),S(c_-N_*.5);k=np.isfinite(h_)&np.isfinite(l_)&(h_-l_>.3);k=np.flatnonzero(k)
    if len(k)<6: print('measured wall without a step in the ground',len(k));continue
    k=np.arange(k[0],k[-1]+1);h_,l_=G1(np.nan_to_num(h_[k],nan=float(np.nanmedian(h_))),2.5,mode='nearest'),G1(np.nan_to_num(l_[k],nan=float(np.nanmedian(l_))),2.5,mode='nearest');edgewall(c_[k],N_[k],h_,l_,s_[k],True);edge+=s_[k[-1]]-s_[k[0]];PL.append((round(float(c_[k].mean(0)[0])),round(float(c_[k].mean(0)[1])),round(float(s_[k[-1]]-s_[k[0]]))));print('measured wall %.0f m long, %.1f to %.1f m high'%(s_[k[-1]]-s_[k[0]],(h_-l_).min(),(h_-l_).max()))
for i,sl in enumerate(__import__('scipy.ndimage',fromlist=['x']).find_objects(L_)):
    r0,c0=sl[0].start,sl[1].start;b_=L_[sl]==i+1;ext=max(b_.shape)*q_
    if ext<4: continue
    r_,c_=np.nonzero(b_);x_,y_=X0+(c_+c0)*q_,Y0+(r_+r0)*q_
    if -190<x_.mean()<120 and -215<y_.mean()<-95: continue                          # the Wiggins ramp has its own walls
    if not contains_xy(nr,x_,y_).any(): continue
    if OP_.is_empty or not OP_.intersects(BX(x_.min(),y_.min(),x_.max(),y_.max())): continue
    up_=b_&(Z_[sl]>(hi_[sl]+lo_[sl])/2);rr,cc=np.nonzero(up_)
    if not len(rr): continue
    U=UU([BX(X0+(c+c0-.5)*q_,Y0+(r+r0-.5)*q_,X0+(c+c0+.5)*q_,Y0+(r+r0+.5)*q_) for r,c in zip(rr,cc)]);lowc=UU([BX(X0+(c+c0-.5)*q_,Y0+(r+r0-.5)*q_,X0+(c+c0+.5)*q_,Y0+(r+r0+.5)*q_) for r,c in zip(*np.nonzero(b_&~up_))])
    ln=U.boundary.intersection(lowc.buffer(.01));ln=UU([g for g in getattr(ln,'geoms',[ln]) if g.geom_type=='LineString']).difference(WZ_);ln=LMG(ln) if ln.geom_type=='MultiLineString' else ln
    for g in getattr(ln,'geoms',[ln]):
        if g.geom_type!='LineString' or g.length<3.5 or not g.intersects(OP_): continue
        a_=[g.project(__import__('shapely').Point(*c)) for z in getattr(g.intersection(OP_),'geoms',[g.intersection(OP_)]) for c in z.coords];g=__import__('shapely.ops',fromlist=['x']).substring(g,max(0,min(a_)-2),min(g.length,max(a_)+2))
        PL.append((round(g.centroid.x),round(g.centroid.y),round(g.length)))
        s=np.arange(0,g.length+.01,.6);p=np.array([g.interpolate(q).coords[0] for q in s]);p=G1(p,3,axis=0,mode='nearest');t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;N=np.column_stack([-t[:,1],t[:,0]])
        if np.nanmean(S(p+N*1.2))<np.nanmean(S(p-N*1.2)): N=-N                        # N points to the high side
        h=np.nanmax([S(p+N*a) for a in(.6,1.,1.5)],0);l=np.nanmin([S(p-N*a) for a in(.8,1.3,1.8)],0);ok=np.isfinite(h)&np.isfinite(l)
        if ok.sum()<5: continue
        p,N,h,l,s,t=p[ok],N[ok],h[ok],l[ok],s[ok],t[ok];h=G1(h,2,mode='nearest');e=p-N*.25;f=p+N*.15;edge+=s[-1]-s[0]
        for i_ in range(len(s)-1): quad(ST,[[e[i_,0],l[i_]-.6,-e[i_,1]],[e[i_+1,0],l[i_+1]-.6,-e[i_+1,1]],[e[i_+1,0],h[i_+1]+.32,-e[i_+1,1]],[e[i_,0],h[i_]+.32,-e[i_,1]]],np.array([[s[i_],h[i_]-l[i_]+.9],[s[i_+1],h[i_+1]-l[i_+1]+.9],[s[i_+1],0],[s[i_],0]])*.4,True)
        strip(ST,P3(f,h-.4),P3(f,h+.32),s,.3,True,.4);strip(CO,P3(e-N*.05,h+.32),P3(f+N*.05,h+.32),s,.2,True)
        for y0,y1 in((.62,.66),(.86,.90),(1.12,1.18)): strip(RK,P3(p,h+y0),P3(p,h+y1),s,.1,True)
        for j in range(0,len(s),3): post(RK,p[j],.03,h[j]+.3,h[j]+1.2)
        for w in(-.06,.06): solid.append((P3(p+N*w,h-.8),P3(p+N*w,h+1.3),s))
tot['other high edges']=round(edge);print('high edges with a wall (east, north, m):',PL)
# ---- black iron fence between road and sidewalk on campus, beside the buildings where the street photos show it (Physics, Wang, Rawls, Krannert); open at every street, drive and path
import ground as GR
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union,linemerge
IR=mat('ironfence',TX.flat((26,27,29),.03),ksSpecular=.2,ksSpecularEXP=30.);sh_=pickle.load(open('data/shapes.pkl','rb'));W_={x['id']:x for x in GR.osm() if x['type']=='way'};near_=unary_union([Polygon(ll([(q['lat'],q['lon']) for q in W_[i]['geometry']])) for i in(74340895,301932787,117396593,117396623)]).buffer(34)
main=unary_union([LineString(w['g']) for w in ways() if w.get('name') in('Northwestern Avenue','Mitch Daniels Boulevard') and len(w['g'])>1]);oth=[LineString(w['g']).buffer(9) for w in ways() if w.get('name') not in('Northwestern Avenue','Mitch Daniels Boulevard') and len(w['g'])>1 and LineString(w['g']).distance(near_)<30]
gap=unary_union(oth+[LineString(q).buffer(w/2+1.6) for q,w in GR.shapes()['svc']+GR.shapes()['path'] if len(q)>1 and LineString(q).crosses(sh_['road'].boundary) and LineString(q).distance(near_)<30]);L_=sh_['road'].buffer(.75).boundary.intersection(near_).intersection(main.buffer(16)).difference(gap);L_=linemerge(L_) if L_.geom_type=='MultiLineString' else L_;fl=0.;MED=[]
for q in getattr(sh_['road'],'geoms',[sh_['road']]):                                # and down the middle of the planted medians
    for r in q.interiors:
        p_=Polygon(r)
        if not(p_.centroid.x<-430 and 50<p_.area<1000 and p_.length>35 and p_.area/p_.length<2.6 and p_.distance(main)<9): continue
        c_=np.array(p_.minimum_rotated_rectangle.exterior.coords);e_=c_[1]-c_[0] if np.linalg.norm(c_[1]-c_[0])>np.linalg.norm(c_[2]-c_[1]) else c_[2]-c_[1];ln=np.linalg.norm(e_);e_/=ln;n_=np.array([-e_[1],e_[0]]);o_=np.array(p_.centroid.coords[0]);mid=[]
        for s_ in np.arange(-ln/2-5,ln/2+5,2.):
            x_=p_.intersection(LineString([o_+e_*s_-n_*25,o_+e_*s_+n_*25]))
            if x_.geom_type=='LineString' and x_.length>1.3: mid.append(x_.centroid.coords[0])
        if len(mid)>6: MED.append(LineString(mid[1:-1]))
SIDE=[g for g in getattr(L_,'geoms',[L_]) if g.geom_type=='LineString' and g.length>=9 and g.centroid.x<=-430 and not any(Polygon(r).contains(g.centroid) for q in getattr(sh_['road'],'geoms',[sh_['road']]) for r in q.interiors if Polygon(r).area<1000)]
for g in SIDE+MED:
    s=np.arange(0,g.length,1.2);p=np.array([g.interpolate(q).coords[0] for q in s]);h=S(p)
    if not np.isfinite(h).all(): continue
    h=np.maximum.reduce([h,S(p+[.2,0]),S(p-[.2,0])]);t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];N=np.column_stack([-t[:,1],t[:,0]]);fl+=g.length
    for y0,y1 in((.22,.27),(.55,.59),(.88,.94)): strip(IR,P3(p,h+y0),P3(p,h+y1),s,.1,True)
    strip(IR,P3(p-N*.025,h+.94),P3(p+N*.025,h+.94),s,.1,True)
    for j in range(0,len(s),2): post(IR,p[j],.035,h[j]-.2,h[j]+1.02)
    for w in(-.06,.06): solid.append((P3(p+N*w,h-.2),P3(p+N*w,h+1.0),s))
tot['iron fence on campus']=round(fl);tot['of that on medians']=round(sum(g.length for g in MED))
# ---- three-rail fences on Stadium Avenue west, as on the 2021 street photos: white along the golf course, black along the fields
def railfence(m,p,solid_=True):
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];q=np.arange(0,s[-1],1.2);p=np.column_stack([np.interp(q,s,p[:,i]) for i in(0,1)]);h=S(p);ok=np.isfinite(h);p,h,s=p[ok],h[ok],q[ok]
    if len(p)<4: return 0
    t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];N=np.column_stack([-t[:,1],t[:,0]])
    for y in(.42,.78,1.14):
        for o in(-.02,.02): strip(m,P3(p+N*o,h+y-.07),P3(p+N*o,h+y+.07),s,.1,True)
        strip(m,P3(p-N*.02,h+y+.07),P3(p+N*.02,h+y+.07),s,.1,True)
    for j in range(0,len(s),2): post(m,p[j],.06,h[j]-.2,h[j]+1.3)
    for w in(-.06,.06): solid.append((P3(p+N*w,h-.2),P3(p+N*w,h+1.2),s))
    return s[-1]
if X0<-2000:
    WF=mat('whitefence',TX.flat((226,226,220),.03));r_=sh_['road'].buffer(1.);tot['white golf fence']=0
    for m_,pts in((WF,[(-2500,500),(-2484.5,470),(-2476,455),(-2471.5,446),(-2464.7,434.7),(-2460.7,427.2),(-2451.2,422.7),(-2417.4,420.6),(-2385.9,422.1),(-2357.4,423.2),(-2337.8,423.8),(-2312.3,426.5),(-2289.8,429),(-2263.5,434.1),(-2241.2,439.2)]),(WF,[(-2236.4,440.7),(-2224.7,443.7)]),
        (WF,[(-2210.9,447.2),(-2196.2,450.6)]),(WF,[(-2193.6,450.6),(-2174.8,453.2),(-2155,455.1)]),(IR,[(-2171.8,437.4),(-2155,437.1)]),(IR,[(-2171.8,434.8),(-2155,434.5)])):     # traced on the CC0 aerial photo of 2023
        g=LineString(pts).difference(r_)
        for q in getattr(g,'geoms',[g]):
            if q.length>3: tot['white golf fence']+=round(railfence(m_,np.array(q.coords)))
    FY=[(-1995.2,432.3),(-1925.3,432.3),(-1925.3,380.7),(-1995.2,380.7),(-1995.2,432.3)];tot['substation fence']=0          # chain-link fence, 2.4 m, corners from the 2018 scan and the CC0 aerial photo
    for a_,b_ in zip(FY[:-1],FY[1:]):
        l_=float(np.hypot(b_[0]-a_[0],b_[1]-a_[1]));s=np.linspace(0,l_,int(l_/1.5)+1);q=(s/l_)[:,None];p=np.array(a_)*(1-q)+np.array(b_)*q;h=S(p);ok=np.isfinite(h);s,p,h=s[ok],p[ok],G1(h[ok],1.5,mode='nearest');N=np.array([b_[1]-a_[1],a_[0]-b_[0]])/l_
        strip(CL,P3(p,h),P3(p,h+2.4),s/.5,2.4/.5,True);strip(GS,P3(p,h+2.36),P3(p,h+2.42),s,.1,True);tot['substation fence']+=round(l_)
        for j in range(0,len(s),2): post(GS,p[j],.035,h[j]-.2,h[j]+2.6)
        for w_ in(-.06,.06): solid.append((P3(p+N*w_,h-.5),P3(p+N*w_,h+2.4),s))
B.write(K,'rail',shadow=True);BF.write(K,'fence',shadow=False,transparent=True,far=260.);w=0
for a,b,s in solid:
    m=len(a);v=np.vstack([a,b]);q=np.array([[i,i+1,m+i+1,m+i] for i in range(m-1)]);tr=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]);tr=np.vstack([tr,tr[:,::-1]]);K.mesh(f'1WALL_rail{w}',v,np.tile([0,1.,0],(2*m,1)),np.zeros((2*m,2)),tr,CO,False);w+=1
K.save('build/west_lafayette/rails.kn5','rails');print('ramp walls (length m, tallest m):',tot,'solid strips',w)
