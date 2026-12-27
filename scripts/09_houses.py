"""Step 9: houses from OSM outlines; wall height, roof shape and pitch measured from LiDAR; roof colour from the aerial photo. -> houses.kn5"""
from common import *
import sys,pickle,zlib;sys.path.insert(0,'scripts')
from gl import Surf
from kn5write import KN5,Batch,dds
import tex as TX,ground as GR,real as RB
from shapely.geometry import LineString,Polygon,Point,box
from shapely.strtree import STRtree
from shapely.affinity import rotate
from shapely import contains_xy
OUT='build/west_lafayette';sh=pickle.load(open('data/shapes.pkl','rb'));road,area=sh['road'],sh['area'];S=Surf(np.load('data/surface.npy'));t=np.load('data/terrain.npz');G=t['ground']-Z0;c=np.load('data/canopy.npz');top=c['top']-Z0;multi=c['multi']
WALLS=json.load(open('scripts/housewalls.json'))                                  # wall colours looked up one by one on Mapillary street photos
TK=taken()[1] if AREA else set();K=KN5();B=Batch();E=GR.osm();HERO=json.load(open('scripts/heroes.json',encoding='utf8')) if os.path.exists('scripts/heroes.json') else {}
from stores import STORE
import campus as CP
from extra_buildings import EXTRA
from shapely.ops import unary_union
for k_,v_ in STORE.items(): HERO.setdefault(str(k_),{}).update(v_)
EXT=[];SGN=[]                                                                # extra solid posts (x,y,ground,radius); signs drawn so far
def gz(p):
    p=np.asarray(p,float).reshape(-1,2);z=S(p);i=np.clip((p[:,0]-X0).astype(int),0,G.shape[1]-1);j=np.clip((p[:,1]-Y0).astype(int),0,G.shape[0]-1);return np.where(np.isfinite(z),z,G[j,i])
# ---- materials
MT={}
def mat(n,im,a=.40,d=.40,**k): K.texture(n+'.dds',dds(im));MT[n]=K.material(n,n+'.dds',ksAmbient=a,ksDiffuse=d,**k)
SID=dict(white=(228,227,219),cream=(221,211,184),grey=(158,162,162),blue=(128,146,164),sage=(140,154,134),tan=(186,168,140),green=(96,120,102),yellow=(214,198,146),slate=(98,108,116),brown=(120,98,80),navy=(54,62,86),red=(146,52,42))
BRK=dict(red=(132,74,58),dark=(104,62,52),tan=(168,136,104),brown=(122,88,68))
ROOF=dict(charcoal=(66,65,66),grey=(98,97,95),light=(146,144,139),brown=(98,80,66),rust=(118,76,60),green=(80,90,78),white=(200,199,194))
for n,q in SID.items(): mat('sid_'+n,TX.siding(q))
for n,q in BRK.items(): mat('brk_'+n,TX.brick(q))
for n,q in ROOF.items(): mat('roof_'+n,TX.shingle(q) if n!='white' else TX.flat(q))
mat('roof_tile',TX.shingle((158,84,60)))
mat('panel',TX.flat((204,196,172),.02));mat('found',TX.flat((142,138,130)));mat('trim',TX.flat((230,229,223),.012));mat('trimdark',TX.flat((84,78,70),.02));mat('gravel',TX.flat((150,147,140),.09));mat('metalroof',TX.metal((158,162,160)));mat('atlas',TX.atlas(),.38,.36,ksSpecular=.25,ksSpecularEXP=60.);mat('wood',TX.flat((128,112,94),.07));mat('stone',TX.flat((190,182,164),.05))
for n,q in dict(white=(226,225,219),offwhite=(214,210,198),cream=(222,210,184),grey=(122,124,126),tan=(150,118,82),dark=(52,53,56),red=(168,34,32),blue=(44,84,140),purple=(92,48,128),orange=(188,84,34),yellow=(232,178,40),black=(30,30,32),taupe=(118,112,105),darkred=(84,34,32),mustard=(178,140,44),tan2=(196,176,138),lime=(202,194,174),lightgrey=(186,188,188),beige=(196,180,150)).items(): mat('st_'+n,TX.flat(q,.02))
for n,q in dict(tan=(176,160,134),grey=(140,139,135)).items(): mat('blk_'+n,TX.flat(q,.04))                  # split-faced block
mat('brk_light',TX.brick((176,172,164),(150,148,142)));mat('baydoor',TX.baydoor())
from PIL import Image,ImageDraw,ImageFont
SA=Image.new('RGB',(2048,2048),(128,128,128));SD=ImageDraw.Draw(SA);SP=[0,0,0]
def text_cell(txt,fg,bg,w,h,k=80):
    '''draw one sign w x h metres, return its place in the sign picture'''
    W_,H_=int(min(w*k,2040)),int(h*k*min(1,2040/(w*k)));
    if SP[0]+W_+4>2048: SP[0]=0;SP[1]+=SP[2]+4;SP[2]=0
    x,y=SP[0],SP[1];assert y+H_<2048,'sign picture full';SP[0]+=W_+4;SP[2]=max(SP[2],H_);SD.rectangle((x,y,x+W_,y+H_),fill=bg);L_=txt.split('|');z=int(H_/len(L_)*.72)
    while z>6 and max(SD.textlength(t,font=ImageFont.truetype('arialbd.ttf',z)) for t in L_)>W_*.93: z-=1
    f=ImageFont.truetype('arialbd.ttf',z)
    for i,t in enumerate(L_): SD.text((x+W_/2,y+H_*(i+.5)/len(L_)),t,font=f,fill=fg,anchor='mm')
    return x/2048,y/2048,(x+W_)/2048,(y+H_)/2048
def board(a,b,y0,y1,out,cell,m='signs'):
    '''upright picture between ground points a and b (left to right as seen from outside)'''
    u0,v0,u1,v1=cell;face(m,[[a[0],y0,-a[1]],[b[0],y0,-b[1]],[b[0],y1,-b[1]],[a[0],y1,-a[1]]],[out[0],0,-out[1]],[[u0,v1],[u1,v1],[u1,v0],[u0,v0]])
K.texture('signs.dds',b'');MT['signs']=K.material('signs','signs.dds',ksAmbient=.45,ksDiffuse=.42)
UVS={'sid':2.,'blk':2.,'brk':1.63,'roo':4.,'met':3.,'fou':2.,'tri':2.,'gra':6.,'ato':1,'woo':2.,'sto':3.,'pan':3.,'st_':3.7}
def face(m,P,out,uv=None,at=None):
    """flat polygon (3D corners in order) facing 'out'"""
    P=np.asarray(P,float);n=np.zeros(3)
    for i in range(len(P)): n+=np.cross(P[i],P[(i+1)%len(P)])
    if np.linalg.norm(n)<1e-6: return
    n/=np.linalg.norm(n)
    if n@np.asarray(out,float)<0: n=-n;P=P[::-1];uv=None if uv is None else np.asarray(uv)[::-1]
    if uv is None:
        s=UVS.get(m[:3],2.)
        if abs(n[1])>.97: uv=np.column_stack([P[:,0],P[:,2]])/s
        else:
            h=np.array([n[2],0,-n[0]]);h/=np.linalg.norm(h);v=np.cross(n,h);uv=np.column_stack([P@h,-(P@v) if v[1]>0 else P@v])/s
    B.add(MT[m],P,np.tile(n,(len(P),1)),uv,[[0,i,i+1] for i in range(1,len(P)-1)],at=at)
class Part:
    """one rectangular piece of a house in its own axes: u along, v across"""
    def __init__(s,o,ax,u0,u1,v0,v1): s.o,s.ax,s.ay,s.u0,s.u1,s.v0,s.v1=o,ax,np.array([-ax[1],ax[0]]),u0,u1,v0,v1
    def xy(s,u,v): return s.o+s.ax*u+s.ay*v
    def p(s,u,v,y): q=s.xy(u,v);return [q[0],y,-q[1]]
    def d(s,a,b,y=0.): q=s.ax*a+s.ay*b;return np.array([q[0],y,-q[1]])
def rects(poly,ax,o):
    """cut a right-angled outline into rectangles, biggest first"""
    ay=np.array([-ax[1],ax[0]]);C=np.array(poly.exterior.coords[:-1])-o;U,V=C@ax,C@ay
    def cl(a):
        r=[]
        for x in np.sort(a):
            if not r or x-r[-1][-1]>.55: r.append([x])
            else: r[-1].append(x)
        return np.array([np.mean(q) for q in r])
    us,vs=cl(U),cl(V)
    if len(us)<2 or len(vs)<2 or len(us)>26 or len(vs)>26: return []
    mu,mv=(us[1:]+us[:-1])/2,(vs[1:]+vs[:-1])/2;q=o+np.array([[a*ax+b*ay for a in mu] for b in mv]);M=contains_xy(poly,q[...,0].ravel(),q[...,1].ravel()).reshape(len(mv),len(mu));out=[]
    while M.any() and len(out)<9:
        best=None
        for j0 in range(len(mv)):
            run=np.ones(len(mu),bool)
            for j1 in range(j0,len(mv)):
                run&=M[j1]
                if not run.any(): break
                i=0
                while i<len(mu):
                    if run[i]:
                        k=i
                        while k+1<len(mu) and run[k+1]: k+=1
                        a=(us[k+1]-us[i])*(vs[j1+1]-vs[j0]);f=a*min(1,min(us[k+1]-us[i],vs[j1+1]-vs[j0])/3.)
                        if best is None or f>best[0]: best=(f,i,k,j0,j1)
                        i=k+1
                    else: i+=1
        _,i,k,j0,j1=best;M[j0:j1+1,i:k+1]=False
        if (us[k+1]-us[i])>1.1 and (vs[j1+1]-vs[j0])>1.1: out.append((us[i],us[k+1],vs[j0],vs[j1+1]))
    return out
def fit(P,y0):
    """choose flat / gable / hip and measure eave height and rise from the scan"""
    l,w=P.u1-P.u0,P.v1-P.v0;n=max(3,int(l/.5)),max(3,int(w/.5));u=np.linspace(P.u0+.4,P.u1-.4,n[0]) if l>1.4 else np.array([(P.u0+P.u1)/2]);v=np.linspace(P.v0+.4,P.v1-.4,n[1]) if w>1.4 else np.array([(P.v0+P.v1)/2]);uu,vv=[a.ravel() for a in np.meshgrid(u,v)]
    q=P.o+uu[:,None]*P.ax+vv[:,None]*P.ay;i=((q[:,0]-X0)/.5).astype(int);j=((q[:,1]-Y0)/.5).astype(int);ok=(i>=0)&(j>=0)&(i<top.shape[1])&(j<top.shape[0]);i,j,uu,vv=i[ok],j[ok],uu[ok],vv[ok];h=top[j,i]-y0;g=np.isfinite(h)&(h>1.9)&(h<45);k=g&(multi[j,i]==0)
    if k.sum()<8: k=g
    if k.sum()<8: return None
    h,uu,vv=h[k],uu[k]-(P.u0+P.u1)/2,vv[k]-(P.v0+P.v1)/2;R=[]
    A,Bv=l/2-np.abs(uu),w/2-np.abs(vv)
    for nm,f in(('flat',np.zeros(len(h))),('gu',Bv),('gv',A),('hip',np.minimum(A,Bv))):
        X=np.column_stack([np.ones(len(h)),f]) if nm!='flat' else np.ones((len(h),1));m=np.ones(len(h),bool)
        for _ in range(4):
            if m.sum()<6: break
            b=np.linalg.lstsq(X[m],h[m],rcond=None)[0];r=h-X@b;s=max(np.median(np.abs(r)),.08);m=(r<2.2*s)&(r>-3*s)
        b=np.r_[b,0.][:2];R.append((np.mean(np.minimum(np.abs(h-X@b[:X.shape[1]]),1.2))+(0. if nm=='flat' else .035)+(.03 if nm=='hip' else 0),nm,b[0],b[1]))
    R.sort();_,nm,e,s=R[0]
    if nm!='flat' and (s<.12 or s>1.6 or e<1.9): nm,e,s=('flat',float(np.median(h)),0.) if s<.12 else (nm,max(e,2.2),min(s,1.2))
    return nm,float(e),float(s)
W=[w for w in ways() if LineString(w['g']).intersects(area)];WL=[LineString(w['g']) for w in W];RT=STRtree(WL)
from shapely.affinity import translate
BL=[]
for x in E:
    t_=x.get('tags',{})
    if 'building' not in t_ or x['type']!='way' or len(x['geometry'])<4: continue
    g=Polygon(ll([(p['lat'],p['lon']) for p in x['geometry']])).buffer(0)
    if x['id'] in CP.DROP: continue
    if x['id'] in RB.GONE: print('torn down, left out',x['id']);continue
    if x['id'] in RB.SHAPE: g=Polygon(RB.SHAPE[x['id']]).buffer(0);print('new footprint',x['id'],round(g.area),'m2')
    if g.geom_type!='Polygon' or g.area<9 or not area.buffer(18).contains(g.centroid) or t_['building'] in('roof','construction'): continue
    if AREA and (x['id'] in TK or not area.contains(g.centroid)): continue                 # the first map has it already
    if g.intersection(road).area>.25*g.area: print('left out, mostly on the street:',x['id'],t_.get('name'),np.round(g.centroid.coords[0]),round(g.area));continue
    mv=0.                                                               # outlines that stick out into the measured street: slide the building back from the curb
    for _ in range(8):
        a=g.intersection(road)
        if a.area<.05: break
        q=max((Point(*c) for s_ in getattr(a,'geoms',[a]) if s_.geom_type=='Polygon' for c in s_.exterior.coords),key=road.boundary.distance);b=road.boundary.interpolate(road.boundary.project(q));v=np.array([b.x-q.x,b.y-q.y]);l=np.hypot(*v)
        if l<.02: g=g.difference(road.buffer(.35));g=max(getattr(g,'geoms',[g]),key=lambda q:q.area).simplify(.1);print('trimmed at the street',x['id'],round(a.area,1),'m2');break
        v*=(l+.6)/l;g=translate(g,*v);mv+=l+.6
    if mv: print('moved back from the street %.1f m'%mv,x['id'],np.round(g.centroid.coords[0]),'| still on it %.1f m2'%g.intersection(road).area)
    BL.append((x['id'],t_,g))
BT=STRtree([b[2] for b in BL]);stat=dict(n=0,flat=0,gable=0,hip=0,porch=0,noscan=0,win=0);col=[];err=[];info={}
def window(P,side,s,y,w,h,cell,out=.035):
    """picture panel on a wall; side 0..3 = +v,-v,+u,-u ; s = position along the wall"""
    a,b,c_,d=TX.cell(*cell);f=lambda q,yy:(P.p(q,P.v1+out,yy) if side==0 else P.p(q,P.v0-out,yy) if side==1 else P.p(P.u1+out,q,yy) if side==2 else P.p(P.u0-out,q,yy));o=[P.d(0,1),P.d(0,-1),P.d(1,0),P.d(-1,0)][side]
    L,R_=(s-w/2,s+w/2);Q=[f(L,y),f(R_,y),f(R_,y+h),f(L,y+h)];face('atlas',Q,o,[[a,d],[c_,d],[c_,b],[a,b]]);stat['win']+=1
def shutter(P,side,s,y,w,h,m):
    """a pair of flat shutters beside a window"""
    f=lambda q,yy,o:(P.p(q,P.v1+o,yy) if side==0 else P.p(q,P.v0-o,yy) if side==1 else P.p(P.u1+o,q,yy) if side==2 else P.p(P.u0-o,q,yy));n=[P.d(0,1),P.d(0,-1),P.d(1,0),P.d(-1,0)][side]
    for z in(s-w/2-.21,s+w/2+.21): face(m,[f(z-.17,y,.05),f(z+.17,y,.05),f(z+.17,y+h,.05),f(z-.17,y+h,.05)],n)
def build(id,t_,g):
    r=np.random.default_rng(zlib.crc32(str(id).encode()));r2=np.random.default_rng(zlib.crc32(('x%s'%id).encode()));shut=r2.choice(['st_black','st_black','sid_navy','sid_green','st_dark']) if r2.random()<.30 and str(id) not in HERO else None;pier=r2.random()<.34 and str(id) not in HERO;rail=r2.random()<.6 and str(id) not in HERO;H=HERO.get(str(id),{});g=g.simplify(.2);C=np.array(g.exterior.coords);e=np.diff(C,axis=0);L=np.linalg.norm(e,axis=1);an=np.arctan2(e[:,1],e[:,0])
    if id not in STORE and str(id) not in HERO and CP.mine(id,t_,g) and campusbuild(id,t_,g): return
    th=.25*np.angle((L**1.5*np.exp(4j*an)).sum());ax=np.array([np.cos(th),np.sin(th)]);o=np.array(g.centroid.coords[0]);R=rects(g,ax,o);cov=sum((a[1]-a[0])*(a[3]-a[2]) for a in R)/g.area
    zv=gz(C[:-1]);y0=float(np.percentile(zv,20));ylo=float(zv.min())-.4;kind=t_['building'];A=g.area
    if R:
        U=unary_union([Polygon([o+ax*u+np.array([-ax[1],ax[0]])*v for u,v in((a[0],a[2]),(a[1],a[2]),(a[1],a[3]),(a[0],a[3]))]) for a in R]);pr_=U.difference(g.buffer(.6)).area
        if pr_>max(1.5,.03*A) or (U.buffer(.1).intersects(road) and not g.buffer(.1).intersects(road)): stat['odd']=stat.get('odd',0)+1;stat['oddsmall']=stat.get('oddsmall',0)+(A<420);cov=0
        elif U.buffer(.1).intersects(road): cov=0
    else: cov=0
    if id in STORE and not H.get('pitched'): cov=0
    if cov<.80 or cov>1.25:                                             # odd shape: walls follow the outline, flat roof at the measured height
        q=C[:-1];mr=g.minimum_rotated_rectangle;c0=np.array(mr.exterior.coords);k=np.linalg.norm(np.diff(c0,axis=0),axis=1);a=(c0[1]-c0[0])/k[0];P=Part(o,a,*[f((c0-o)@a) for f in(np.min,np.max)],*[f((c0-o)@np.array([-a[1],a[0]])) for f in(np.min,np.max)]);F=('flat',H['height'],0.) if H.get('height') else fit(P,y0);R=None
    parts=[]
    if R:
        for a in R:
            P=Part(o,ax,*a)
            if P.v1-P.v0>P.u1-P.u0+.3: P=Part(o,P.ay,P.v0,P.v1,-P.u1,-P.u0)
            F=fit(P,y0);parts.append([P,F])
        ok=[p for p in parts if p[1]]
        if not ok: stat['noscan']+=1
        big=ok[0][1] if ok else ('gu',2.9 if A<45 else 3.4,.5)
        for p in parts:
            if not p[1]: p[1]=(big[0],min(big[1],3.2),big[2])
            if H.get('ridge'): P_=p[0];ns=abs(P_.ax[1])>abs(P_.ax[0]);p[1]=('gu' if ns==(H['ridge']=='ns') else 'gv',H['eave'],H['slope'])     # roof direction set by hand, heights read off the scan
    hmain=parts[0][1][1] if parts else (F[1] if F else 6.);tall=hmain>8.3;civic=A>420 or kind in('apartments','commercial','retail','industrial','school','church','hotel','dormitory','university','fire_station','parking') ;small=A<52 and hmain<4.2
    # colours
    cx=np.array(o);im=[]
    n=max(6,int(np.sqrt(A)));b=g.bounds;xx,yy=np.meshgrid(np.linspace(b[0],b[2],n),np.linspace(b[1],b[3],n));s=contains_xy(g.buffer(-.8) if A>30 else g,xx.ravel(),yy.ravel());q=np.column_stack([xx.ravel(),yy.ravel()])[s]
    if len(q):
        m=merc(q);v=GR.ort[np.clip(((GR.M['y1']-m[:,1])/GR.M['px']).astype(int),0,GR.ort.shape[0]-1),np.clip(((m[:,0]-GR.M['x0'])/GR.M['px']).astype(int),0,GR.ort.shape[1]-1)].astype(float);rgb=np.percentile(v,60,axis=0)
    else: rgb=np.array([98,97,95.])
    wm=lambda q:np.array([q.mean()*.9,(q[0]-q[2])*2.2]);rf=min(ROOF,key=lambda k:np.linalg.norm(wm(np.array(ROOF[k],float))-wm(rgb)+[0,12]));rf='roof_'+rf
    if civic: wl='brk_'+r.choice(['red','dark','tan','brown'],p=[.2,.28,.18,.34])
    elif r.random()<.2 and not small: wl='brk_'+r.choice(['red','dark','brown'])
    else: wl='sid_'+r.choice([k for k in SID if k!='navy'],p=[.50,.08,.11,.03,.03,.11,.01,.02,.05,.03,.03])                 # the mix seen on 158 houses in street photos
    wl=H.get('wall',WALLS.get(str(id),wl));rf=H.get('roof',rf);low=H.get('low');trim=int(r.choice([0,0,0,1,2,3])) if not civic else int(r.choice([0,2,3]));trim=H.get('trim',trim);oth=[BL[j] for j in BT.query(g.buffer(1.3)) if BL[j][0]!=id];free=lambda p:not(g.buffer(-.02).contains(Point(*p)) or any(z[2].contains(Point(*p)) for z in oth))
    info[id]=dict(h=round(hmain,1),roof=parts[0][1][0] if parts else 'flat',wall=wl,top=rf,area=round(A))
    def wall(a,b_,out,h0,h1,m):
        if low and h1>low['h']+.3: face(low['wall'],[[a[0],h0,-a[1]],[b_[0],h0,-b_[1]],[b_[0],y0+low['h'],-b_[1]],[a[0],y0+low['h'],-a[1]]],out);h0=y0+low['h']
        face(m,[[a[0],h0,-a[1]],[b_[0],h0,-b_[1]],[b_[0],h1,-b_[1]],[a[0],h1,-a[1]]],out)
    if not parts:
        if id not in STORE and kind in('apartments','hotel','residential','dormitory') and F and F[1]>8 and A>250: STORE[id]=dict(glass=0,tower=dict(mat=wl if wl[:3]=='brk' else 'brk_red',bh=.6,base='wall',band=wl if wl[:3]=='brk' else 'brk_red',cornice='st_beige',cyc=[('win',wl if wl[:3]=='brk' else 'brk_red',3.4,1.5,(0,int(r.integers(0,4)))),('win',wl if wl[:3]=='brk' else 'brk_red',3.4,1.5,(0,1)),('balc',wl if wl[:3]=='brk' else 'brk_red',3.6)]))
        h=y0+max(F[1] if F else 6.,2.6);q=C[:-1] if g.exterior.is_ccw else C[:-1][::-1];T=h+.5
        for i in range(len(q)):
            a,b_=q[i],q[(i+1)%len(q)];d=b_-a;l=np.linalg.norm(d)
            if l<.3: continue
            out=np.array([d[1],0,d[0]])/l;wall(a,b_,out,ylo,T,wl);fl=max(1,round((h-y0)/3.3));nb=int((l-1)/3.1);P=Part(a,d/l,0,l,0,0.)
            if A<60 or (id in STORE and (h-y0<9 or STORE[id].get('tower'))): nb=0
            for f in range(1 if id in STORE and STORE[id].get('glass') else 0,H.get('storeys',fl)):
                for k in range(nb): s=l/2+(k-(nb-1)/2)*3.1;window(P,1,s,y0+f*(h-y0)/H.get('storeys',fl)+.95,1.5,1.55,(3,1))
        from shapely.ops import triangulate
        tr=[z for z in triangulate(g) if g.contains(z.representative_point())]
        for z in tr: z=np.array(z.exterior.coords[:3]);face('gravel' if rf!='roof_white' else rf,[[a[0],h+.12,-a[1]] for a in z],[0,1,0],at=np.array([o[0],h,-o[1]]))
        stat['flat']+=1;stat['n']+=1;FT[id]=g;col.append((np.array(g.exterior.coords),ylo,y0+3.5))
        if civic or id in STORE: shopfront(id,g,y0,h,T,H,t_)
        return
    # nearest street decides the front
    j=RT.nearest(Point(*o));rp=np.array(WL[j].interpolate(WL[j].project(Point(*o))).coords[0]);dist=np.linalg.norm(rp-o);front=None
    if dist<60:
        bst=-9
        for pi,(P,F) in enumerate(parts):
            for side in range(4):
                nrm=[P.ay,-P.ay,P.ax,-P.ax][side];l=(P.u1-P.u0) if side<2 else (P.v1-P.v0);mu,mv=(P.u0+P.u1)/2,(P.v0+P.v1)/2;m=[P.xy(mu,P.v1),P.xy(mu,P.v0),P.xy(P.u1,mv),P.xy(P.u0,mv)][side]
                if l<3.2 or not free(m+nrm*.5): continue
                w_=(rp-m);sc=nrm@w_/np.linalg.norm(w_)*10-np.linalg.norm(w_)*.35+min(l,9)*.2-pi*.6
                if sc>bst: bst=sc;front=(pi,side)
    for pi,(P,(rk,e,s)) in enumerate(parts):
        l,w=P.u1-P.u0,P.v1-P.v0;ye=y0+e;hw,hl=w/2,l/2;mu,mv=(P.u0+P.u1)/2,(P.v0+P.v1)/2;ov=.42 if not small else .25
        if civic and rk!='flat': ov=.5
        stat['flat' if rk=='flat' else 'hip' if rk=='hip' else 'gable']+=pi==0;th_=.16;sof='trim' if trim<2 else 'trimdark'
        rise=s*hw if rk in('gu','hip') else s*hl if rk=='gv' else 0.;rm='metalroof' if H.get('roof')=='metalroof' else rf
        T=ye+(.45 if rk=='flat' and civic else .12 if rk=='flat' else 0)
        for side in range(4):
            a,b_=[(P.xy(P.u0,P.v1),P.xy(P.u1,P.v1)),(P.xy(P.u0,P.v0),P.xy(P.u1,P.v0)),(P.xy(P.u1,P.v0),P.xy(P.u1,P.v1)),(P.xy(P.u0,P.v0),P.xy(P.u0,P.v1))][side];out=[P.d(0,1),P.d(0,-1),P.d(1,0),P.d(-1,0)][side];wall(a,b_,out,ylo,T,wl)
            n2=np.array([out[0],-out[2]]);zf=max(float(gz([a])[0]),float(gz([b_])[0]),y0)+.28;f=lambda q,y:[q[0]+n2[0]*.04,y,-(q[1]+n2[1]*.04)]
            if not civic or not low: face('found',[f(a,ylo),f(b_,ylo),f(b_,zf),f(a,zf)],out)
        if rk=='flat':
            face('gravel' if rf not in('roof_white',) else rf,[P.p(P.u0,P.v0,ye+.02),P.p(P.u1,P.v0,ye+.02),P.p(P.u1,P.v1,ye+.02),P.p(P.u0,P.v1,ye+.02)],[0,1,0])
            for side in range(4):                                                     # cap along the top edge
                a,b_=[((P.u0,P.v1),(P.u1,P.v1)),((P.u0,P.v0),(P.u1,P.v0)),((P.u1,P.v0),(P.u1,P.v1)),((P.u0,P.v0),(P.u0,P.v1))][side];n_=[(0,1),(0,-1),(1,0),(-1,0)][side];q=lambda z,k,y:P.p(z[0]+n_[0]*k,z[1]+n_[1]*k,y)
                face(sof,[q(a,.07,T-.22),q(b_,.07,T-.22),q(b_,.07,T+.05),q(a,.07,T+.05)],P.d(*n_));face(sof,[q(a,.07,T+.05),q(b_,.07,T+.05),q(b_,-.25,T+.05),q(a,-.25,T+.05)],[0,1,0]);face(wl,[q(a,-.25,ye),q(b_,-.25,ye),q(b_,-.25,T+.05),q(a,-.25,T+.05)],-P.d(*n_))
        else:
            Q=P if rk!='gv' else Part(P.o,P.ay,P.v0,P.v1,-P.u1,-P.u0);ql,qw=(Q.u1-Q.u0)/2,(Q.v1-Q.v0)/2;cu,cv=(Q.u0+Q.u1)/2,(Q.v0+Q.v1)/2;yr=ye+s*qw;yo=ye-s*ov;ro=.3
            if rk=='hip':
                k=max(ql-qw,0.);E4=[(cu-ql-ov,cv-qw-ov),(cu+ql+ov,cv-qw-ov),(cu+ql+ov,cv+qw+ov),(cu-ql-ov,cv+qw+ov)];a0,a1=(cu-k,cv),(cu+k,cv);p=lambda z,y:Q.p(z[0],z[1],y+th_)
                face(rm,[p(E4[0],yo),p(E4[1],yo),p(a1,yr)]+([p(a0,yr)] if k>.05 else []),[0,1,0]);face(rm,[p(E4[2],yo),p(E4[3],yo),p(a0,yr)]+([p(a1,yr)] if k>.05 else []),[0,1,0]);face(rm,[p(E4[1],yo),p(E4[2],yo),p(a1,yr)],[0,1,0]);face(rm,[p(E4[3],yo),p(E4[0],yo),p(a0,yr)],[0,1,0])
                for i in range(4): a,b_=E4[i],E4[(i+1)%4];o_=[(0,-1),(1,0),(0,1),(-1,0)][i];face(sof,[Q.p(*a,yo-.02),Q.p(*b_,yo-.02),Q.p(*b_,yo+th_),Q.p(*a,yo+th_)],Q.d(*o_))
                face(sof,[Q.p(*z,yo-.02) for z in E4],[0,-1,0])
            else:
                for sg in(-1,1):
                    a=[Q.p(Q.u0-ro,cv,yr+th_),Q.p(Q.u1+ro,cv,yr+th_),Q.p(Q.u1+ro,cv+sg*(qw+ov),yo+th_),Q.p(Q.u0-ro,cv+sg*(qw+ov),yo+th_)];face(rm,a,[0,1,0]);d=[[z[0],z[1]-th_-.02,z[2]] for z in a];face(sof,d,[0,-1,0]);face(sof,[d[3],d[2],a[2],a[3]],Q.d(0,sg))
                    for i,j_,o_ in((0,3,-1),(1,2,1)): face(sof,[d[i],d[j_],a[j_],a[i]],Q.d(o_,0))
                for u,o_ in((Q.u0,-1),(Q.u1,1)): face(wl if not H.get('gable') else H['gable'],[Q.p(u,Q.v0,ye),Q.p(u,Q.v1,ye),Q.p(u,cv,yr)],Q.d(o_,0))
                if s*qw>1.9 and not small:
                    for u,sd in((Q.u1,2),(Q.u0,3)):
                        if free(Q.xy(u+(.5 if sd==2 else -.5),cv)): window(Q,sd,cv,ye+.45,.85,min(1.15,s*qw-1.),(1,trim))
        # windows, doors
        sty=3.25 if civic else 2.75;fl=max(1,int(round((e-.1)/sty)));fh=(e-.15)/fl;base=.35 if not civic else .1
        for side in range(4):
            L_=l if side<2 else w;c_=mu if side<2 else mv;nrm=[P.ay,-P.ay,P.ax,-P.ax][side];at=lambda q:[P.xy(q,P.v1),P.xy(q,P.v0),P.xy(P.u1,q),P.xy(P.u0,q)][side];isf=front==(pi,side);sp=3.0 if civic else 2.7;nb=int((L_-.9)/sp)
            if L_<1.9: continue
            nb=max(nb,1);sp=min(L_/nb,3.6 if not civic else 3.3);door=None
            if small:
                if isf and L_>2.6: window(P,side,c_,y0+.02,min(L_-.7,2.6 if A<32 else 4.9),2.15,(3,2))
                continue
            if H.get('nowin') and side in H['nowin']: continue
            if isf: door=nb//2 if nb!=2 else int(r.integers(0,2))
            for f in range(fl):
                for k in range(nb):
                    q=c_+(k-(nb-1)/2)*sp;p_=at(q)+nrm*.45;yb=y0+f*fh
                    if not free(p_): continue
                    gh=float(gz([p_])[0])
                    if f==0 and k==door: window(P,side,q,max(y0,gh)+base-.05,1.05 if not civic else 1.9,2.15,(2,int(r.integers(0,4))) if not civic else (3,0),.045);continue
                    if yb+.8<gh+.2: continue
                    if civic:
                        if f==0 and isf and kind in('commercial','retail','yes') and dist<26 and e<16: window(P,side,q,y0+.15,sp*.86,2.55,(3,0))
                        else: window(P,side,q,yb+.9,1.55,min(1.6,fh-1.2),(3,1) if trim==0 else (3,3))
                    elif r.random()<(.94 if isf else .72):
                        window(P,side,q,yb+base+.62,.95,min(1.4,fh-1.05),(int(trim==1),trim))
                        if shut and isf and sp>1.75 and wl in('sid_white','sid_cream','sid_tan','sid_yellow','brk_red','brk_dark','brk_brown'): shutter(P,side,q,yb+base+.62,.95,min(1.4,fh-1.05),shut);stat['shutters']=stat.get('shutters',0)+1
            # porch
            if isf and not civic and L_>4.5 and r.random()<H.get('porch',.62) and e<7.5:
                pd=2.1;pw=min(L_*float(r.choice([.55,.8,1.])),9.);q0=c_ if nb!=2 else c_;foot=Polygon([at(q0-pw/2)+nrm*.1,at(q0+pw/2)+nrm*.1,at(q0+pw/2)+nrm*pd,at(q0-pw/2)+nrm*pd])
                if not foot.buffer(.6).intersects(road) and not any(z[2].intersects(foot) for z in oth) and foot.intersection(g).area<.3:
                    yf=y0+base-.06;hp=min(2.45,e-.35);pt=lambda q,k,y:[(at(q)+nrm*k)[0],y,-(at(q)+nrm*k)[1]];out=np.array([nrm[0],0,-nrm[1]]);sd=at(q0+1)-at(q0);sd=np.array([sd[0],0,-sd[1]]);a,b_=q0-pw/2,q0+pw/2;yl=min(float(gz([at(a)+nrm*pd])[0]),float(gz([at(b_)+nrm*pd])[0]))-.2
                    face('wood',[pt(a,0,yf),pt(b_,0,yf),pt(b_,pd,yf),pt(a,pd,yf)],[0,1,0]);face('found',[pt(a,pd,yl),pt(b_,pd,yl),pt(b_,pd,yf),pt(a,pd,yf)],out)
                    for z,sg in((a,-1),(b_,1)): face('found',[pt(z,0,yl),pt(z,pd,yl),pt(z,pd,yf),pt(z,0,yf)],sd*sg)
                    yt=yf+hp;x0_,x1_=a-.25,b_+.25;face(rm,[pt(x0_,0,yt+.75),pt(x1_,0,yt+.75),pt(x1_,pd+.3,yt+.14),pt(x0_,pd+.3,yt+.14)],[0,1,0]);face(sof,[pt(x0_,0,yt),pt(x1_,0,yt),pt(x1_,pd+.3,yt),pt(x0_,pd+.3,yt)],[0,-1,0]);face(sof,[pt(x0_,pd+.3,yt),pt(x1_,pd+.3,yt),pt(x1_,pd+.3,yt+.14),pt(x0_,pd+.3,yt+.14)],out)
                    for z,sg in((x0_,-1),(x1_,1)): face(wl,[pt(z,0,yt),pt(z,pd+.3,yt),pt(z,pd+.3,yt+.14),pt(z,0,yt+.75)],sd*sg)
                    np_=max(2,int(pw/2.6)+1)
                    for i in range(np_):
                        z=a+.12+(pw-.24)*i/(np_-1);hw_=.09
                        if pier and hp>1.9:                                                        # square brick pier under the post
                            bw=.21;z=min(max(z,a+bw),b_-bw);zc=pd-.13-bw/2;bm=wl if wl.startswith('brk') else ('brk_red','brk_dark','brk_brown')[int(id)%3];h1=yf+.95
                            for Q4,o_ in(([pt(z-bw,zc+bw,yl),pt(z+bw,zc+bw,yl),pt(z+bw,zc+bw,h1),pt(z-bw,zc+bw,h1)],out),([pt(z-bw,zc-bw,yf),pt(z+bw,zc-bw,yf),pt(z+bw,zc-bw,h1),pt(z-bw,zc-bw,h1)],-out),([pt(z-bw,zc-bw,yl),pt(z-bw,zc+bw,yl),pt(z-bw,zc+bw,h1),pt(z-bw,zc-bw,h1)],-sd),([pt(z+bw,zc-bw,yl),pt(z+bw,zc+bw,yl),pt(z+bw,zc+bw,h1),pt(z+bw,zc-bw,h1)],sd)): face(bm,Q4,o_)
                            face('st_lime',[pt(z-bw-.03,zc-bw-.03,h1),pt(z+bw+.03,zc-bw-.03,h1),pt(z+bw+.03,zc+bw+.03,h1),pt(z-bw-.03,zc+bw+.03,h1)],[0,1,0])
                        if rail and i<np_-1 and yf-yl>.2:                                                  # white railing between the posts, open at the steps
                            z1,z2=z+hw_,a+.12+(pw-.24)*(i+1)/(np_-1)-hw_;kr=pd-.13
                            for s0,s1 in((z1,min(z2,q0-.75)),(max(z1,q0+.75),z2)):
                                if s1-s0<.35: continue
                                for h0_,h1_ in((.10,.17),(.80,.87)):
                                    for k_,o_ in((kr+.03,out),(kr-.03,-out)): face(sof,[pt(s0,k_,yf+h0_),pt(s1,k_,yf+h0_),pt(s1,k_,yf+h1_),pt(s0,k_,yf+h1_)],o_)
                                face(sof,[pt(s0,kr-.04,yf+.87),pt(s1,kr-.04,yf+.87),pt(s1,kr+.04,yf+.87),pt(s0,kr+.04,yf+.87)],[0,1,0])
                                for s_ in np.arange(s0+.07,s1-.02,.15):
                                    for o_ in(out,-out): face(sof,[pt(s_-.02,kr,yf+.17),pt(s_+.02,kr,yf+.17),pt(s_+.02,kr,yf+.80),pt(s_-.02,kr,yf+.80)],o_)
                            stat['rails']=stat.get('rails',0)+1
                        u1,u2,k1,k2=z-hw_,z+hw_,pd-.22,pd-.22+2*hw_
                        for Q4,o_ in(([pt(u1,k2,yf),pt(u2,k2,yf),pt(u2,k2,yt),pt(u1,k2,yt)],out),([pt(u1,k1,yf),pt(u2,k1,yf),pt(u2,k1,yt),pt(u1,k1,yt)],-out),([pt(u1,k1,yf),pt(u1,k2,yf),pt(u1,k2,yt),pt(u1,k1,yt)],-sd),([pt(u2,k1,yf),pt(u2,k2,yf),pt(u2,k2,yt),pt(u2,k1,yt)],sd)): face(sof,Q4,o_)
                    if yf-yl>.35:
                        for i in range(3): y_=yf-(i+1)*(yf-yl-.15)/3.5;k=pd+.3*(i+1);face('found',[pt(q0-.7,k-.3,y_),pt(q0+.7,k-.3,y_),pt(q0+.7,k,y_),pt(q0-.7,k,y_)],[0,1,0]);face('found',[pt(q0-.7,k,yl),pt(q0+.7,k,yl),pt(q0+.7,k,y_),pt(q0-.7,k,y_)],out)
                    stat['porch']+=1;FT.setdefault(id,foot);FT[id]=FT[id].union(foot);col.append((np.array(foot.buffer(-.02).exterior.coords),yl,yf+2.6))
        if pi==0 and rk!='flat' and not civic and not small and r.random()<.42:                 # chimney
            u=P.u0+l*float(r.uniform(.2,.8));v=mv+float(r.choice([-1,1]))*hw*.25;yt=ye+rise+.9
            for (a,b_,o_) in(((-.35,-.35),(.35,-.35),(0,-1)),((.35,-.35),(.35,.35),(1,0)),((.35,.35),(-.35,.35),(0,1)),((-.35,.35),(-.35,-.35),(-1,0))): face('brk_dark',[P.p(u+a[0],v+a[1],ye),P.p(u+b_[0],v+b_[1],ye),P.p(u+b_[0],v+b_[1],yt),P.p(u+a[0],v+a[1],yt)],P.d(*o_))
            face('found',[P.p(u-.35,v-.35,yt),P.p(u+.35,v-.35,yt),P.p(u+.35,v+.35,yt),P.p(u-.35,v+.35,yt)],[0,1,0])
    stat['n']+=1;U=unary_union([Polygon([p.xy(p.u0,p.v0),p.xy(p.u1,p.v0),p.xy(p.u1,p.v1),p.xy(p.u0,p.v1)]).buffer(.03,join_style='mitre') for p,_ in parts]);FT[id]=FT[id].union(U) if id in FT else U
    for p in getattr(U,'geoms',[U]): col.append((np.array(p.exterior.coords),ylo,y0+3.5))
FT={}
def edges(g):
    '''outline sides, counter-clockwise: start, end, length, outward direction'''
    C=np.array(g.exterior.coords);C=C if g.exterior.is_ccw else C[::-1]
    for a,b in zip(C[:-1],C[1:]):
        d=b-a;l=np.linalg.norm(d)
        if l>.3: yield a,b,l,np.array([d[1],-d[0]])/l
from fronts import Fronts
K.texture('letters.dds',b'');MT['letters']=K.material('letters','letters.dds',shader='ksPerPixelAT',at=1,ksAlphaRef=.5,ksAmbient=.45,ksDiffuse=.42);FR=Fronts(face,gz,TX)
SEEN={};STC=dict(st_tan2=(196,176,138),st_lime=(202,194,174),st_lightgrey=(186,188,188),st_white=(226,225,219),st_cream=(222,210,184),st_grey=(122,124,126),st_tan=(150,118,82),st_dark=(52,53,56),st_red=(168,34,32),st_blue=(44,84,140),st_purple=(92,48,128),st_orange=(188,84,34),st_yellow=(232,178,40),st_black=(30,30,32),st_darkred=(84,34,32),sid_green=(60,100,70))
def shopfront(id,g,y0,h,T,H,t_):
    '''glass front, coloured band and name signs on the side that faces the street'''
    sp=STORE.get(id)
    if sp is None: return
    c=np.array(g.centroid.coords[0])
    if sp.get('tower'):
        rt=np.random.default_rng(id%99991);nf=0;big=max(edges(g),key=lambda e:e[2]);tw=dict(sp['tower']);sg=tw.pop('sign',None)
        for e in edges(g):
            if e[2]>1.2: FR.tower(e[0],e[1],e[3],T,dict(tw,sign=sg if sg and e[2]>.55*big[2] else None),rt)
        return
    for dr,mods in sp.get('fronts',[]):
        dr=np.array(dr)/np.linalg.norm(dr);e=max(edges(g),key=lambda e:(e[3]@dr)*1000+min(e[2],25)*.1)
        if e[3]@dr>.93: FR.front(e[0],e[1],e[3],T,mods)
        else: print('front not placed',id,dr)
    if sp.get('fronts'): return
    if sp.get('fascia'):
        m,k=sp['fascia']
        for a,b,l,n in edges(g): a_,b_=a+n*.08,b+n*.08;face(m,[[a_[0],T-k,-a_[1]],[b_[0],T-k,-b_[1]],[b_[0],T+.05,-b_[1]],[a_[0],T+.05,-a_[1]]],[n[0],0,-n[1]]);face(m,[[a_[0],T-k,-a_[1]],[b_[0],T-k,-b_[1]],[b[0],T-k,-b[1]],[a[0],T-k,-a[1]]],[0,-1,0])
    if sp.get('glass') and sp.get('storeys'):                              # dark glass shops all round the ground floor
        for a,b,l,n in edges(g):
            u=(b-a)/l;nb=int(l/4.)
            for k in range(nb): q=a+u*(l*(k+.5)/nb)+n*.07;board(q-u*1.75,q+u*1.75,y0+.25,y0+3.9,n,TX.cell(3,0),'atlas')
        return
    fv=sp.get('face')
    if fv is None: j=RT.nearest(Point(*c));fv=np.array(WL[j].interpolate(WL[j].project(Point(*c))).coords[0])-c
    fv=np.array(fv,float)/np.linalg.norm(fv);fr=[e for e in edges(g) if e[3]@fv>.8 and e[2]>2.2]
    if not fr: fr=[max(edges(g),key=lambda e:e[3]@fv*10+min(e[2],12)*.2)]
    tot=sum(e[2] for e in fr);names=list(sp.get('names',[]));per=tot/max(len(names),1);done=0.;ni=0
    if names or sp.get('glass',1):                                          # every other shop: the same kit with bays worked out from the length, the sign and the colours in stores.py
        rr=np.random.default_rng(id%9973);bm='blk_tan' if rr.random()<.5 else 'brk_red';wm=sp.get('wall') or t_.get('_wall') or 'brk_red';lum=lambda c:sum(int(c[i:i+2],16) for i in(1,3,5))/765
        for a,b,l,n in fr:
            nb=max(1,int(round(l/7.5)));mods=[]
            for k in range(nb):
                s_=done+l*(k+.5)/nb;own=int(np.clip(s_//per,0,len(names)-1)) if names else None;c0=per*(own+.5) if names else 0;has=names and abs(s_-c0)<=l/nb/2+1e-6 and own not in SEEN.get(id,set());m=dict(w=l/nb,mat=wm,win=[(.5,.8,'door' if has or nb==1 else 'shop')] if sp.get('glass',1) else [],gh=min(2.8,max(2.2,(T-y0)*.66)),cornice='trim' if not wm.startswith('st_') else 'st_tan');ro=T-(y0+m['gh'])
                if wm.startswith(('st_','sid')): m['base']=(bm,.6)
                if has:
                    SEEN.setdefault(id,set()).add(own);txt,fg,bg=names[own];hs=float(np.clip(min(.85,l/nb*.9/max(len(txt),1)/.62),.3,.85));dark=lum(bg)<.55
                    if ro<.55: m['h']=T-y0+.9
                    if wm.startswith(('st_w','st_o','st_c')) and dark: m['sign']=(txt,bg,hs,'round')
                    else: m['sign']=(txt,fg,hs,'round',dict(panel=min(STC,key=lambda q:sum((a_-b_)**2 for a_,b_ in zip(STC[q],[int(bg[i:i+2],16) for i in(1,3,5)])))))
                    if rr.random()<.5 and ro>1.1 and m['win']: m['awn']='st_black'
                mods.append(m)
            if l>2.2: FR.front(a,b,n,T,mods)
            done+=l
        return
    for a,b,l,n in fr:
        u=(b-a)/l;nb=max(1,int(l/3.2))
        if sp.get('glass',1):
            for k in range(nb): q=a+u*(l*(k+.5)/nb)+n*.07;w=min(l/nb*.88,3.);board(q-u*w/2,q+u*w/2,max(y0,float(gz([q+n*.5])[0]))+.12,y0+2.75,n,TX.cell(3,0),'atlas')
        if sp.get('strip'):                                                # stucco fronts of changing height, brick piers, dark awnings, stone base
            seg=max(1,int(round(l/9.)))
            for k in range(seg):
                p,q=a+u*(l*k/seg),a+u*(l*(k+1)/seg);up=T+(.9 if k%2==0 else .25);m='st_cream' if k%2==0 else 'st_offwhite';f=lambda z,o,y:[(z+n*o)[0],y,-(z+n*o)[1]];N3=[n[0],0,-n[1]]
                face(m,[f(p,.1,y0+3.35),f(q,.1,y0+3.35),f(q,.1,up),f(p,.1,up)],N3);face(m,[f(p,-.3,T),f(q,-.3,T),f(q,-.3,up),f(p,-.3,up)],[-n[0],0,n[1]]);face('trim',[f(p,-.3,up),f(q,-.3,up),f(q,.16,up),f(p,.16,up)],[0,1,0])
                for z,o in((p,-1),(q,1)): face(m,[f(z,-.3,T),f(z,.1,T),f(z,.1,up),f(z,-.3,up)],[u[0]*o,0,-u[1]*o])
                face('st_black',[f(p+u*.5,.1,y0+3.35),f(q-u*.5,.1,y0+3.35),f(q-u*.5,1.1,y0+2.8),f(p+u*.5,1.1,y0+2.8)],[0,1,0]);face('st_black',[f(p+u*.5,.1,y0+3.33),f(q-u*.5,.1,y0+3.33),f(q-u*.5,1.1,y0+2.78),f(p+u*.5,1.1,y0+2.78)],[0,-1,0])
                r=[p-u*.3,p+u*.3];face('brk_red',[f(r[0],.32,y0-.3),f(r[1],.32,y0-.3),f(r[1],.32,T),f(r[0],.32,T)],N3);face('trim',[f(r[0],.0,T),f(r[1],.0,T),f(r[1],.38,T),f(r[0],.38,T)],[0,1,0])
                for z,o in((r[0],-1),(r[1],1)): face('brk_red',[f(z,0,y0-.3),f(z,.32,y0-.3),f(z,.32,T),f(z,0,T)],[u[0]*o,0,-u[1]*o])
        while ni<len(names) and done+l>per*(ni+.5)-1e-6 and l>3:
            txt,fg,bg=names[ni];s_=np.clip(per*(ni+.5)-done,0,l);hs=min(.95,max(.5,(h-y0)*.17));sg_=l/max(1,int(round(l/9.))) if sp.get('strip') else 0;w=min(len(txt)*hs*.62+.5,l*.92,per*.9,sg_-1. if sg_ else 99);s_=(min(int(s_/sg_),int(round(l/sg_))-1)+.5)*sg_ if sg_ else np.clip(s_,w/2,max(w/2,l-w/2));q=a+u*s_+n*.17;yb=min(T-hs-.12,y0+3.5) if sp.get('strip') else T-hs-.15;board(q-u*w/2,q+u*w/2,yb,yb+hs,n,text_cell(txt,fg,bg,w,hs));ni+=1
        done+=l
def photo_(g):
    n=max(6,int(np.sqrt(g.area)*1.4));b=g.bounds;xx,yy=np.meshgrid(np.linspace(b[0],b[2],n),np.linspace(b[1],b[3],n));s=contains_xy(g.buffer(-.8),xx.ravel(),yy.ravel());q=np.column_stack([xx.ravel(),yy.ravel()])[s]
    if len(q)<5: return np.zeros((1,3))
    m=merc(q);return GR.ort[np.clip(((GR.M['y1']-m[:,1])/GR.M['px']).astype(int),0,GR.ort.shape[0]-1),np.clip(((m[:,0]-GR.M['x0'])/GR.M['px']).astype(int),0,GR.ort.shape[1]-1)]
CPLOG=[]
def campusbuild(id,t_,g):
    """a Purdue building: blocks of measured height, facade by campus.look, clay tile where the photo shows it (see campus.py)"""
    g=Polygon(g.exterior).simplify(.3);C=np.array(g.exterior.coords);zv=gz(C[:-1]);y0=float(np.percentile(zv,20));ylo=float(zv.min())-.4;M=CP.masses(g,top,y0,id)
    if M is None or id in CP.SKIP: return False
    tl=[CP.red(photo_(m[0])) for m in M];rm=[CP.rim(m[0]) for m in M];tile=max(rm[0],tl[0]-.1)>.27 or (len(tl)>1 and np.average(tl,weights=[m[0].area for m in M])>.42);lk=CP.look(id,t_,g,tile);name=lk.pop('name',None);rf_=lk.pop('roof','');rt=np.random.default_rng(id%99991);tall=[m[0] for m in M[1:]]
    for i,(p,h,eave) in enumerate(M):
        ti=(tl[i]>.38 or rm[i]>.27) and not lk.get('garage') and p.area>60;ti=True if rf_=='tile' and p.area>60 else False if rf_ is None else ti;pr=bool(rf_) and rf_!='tile' and p.area>40;ti=ti and not pr;e=(h-2.1 if tl[i]<=.38 else eave if eave is not None else h-1.2) if ti else max(min(eave if eave is not None else h-2.4,h-1.4),h*.55) if pr else h
        if ti and i==0 and len(M)==1: e=min(e,h)
        e=float(np.clip(e,2.8,60));T=y0+e+(.4 if not(ti or pr) else 0.);o=np.array(p.centroid.coords[0]);at=np.array([o[0],y0+e,-o[1]])
        for a,b_,l,n in edges(p):
            if l<.6: continue
            mid=Point(*((a+b_)/2+n*1.));hid=any(q is not p and q.contains(mid) and M[j+1][1]>=h-.5 for j,q in enumerate(tall))
            q=C[:-1]
            if hid or l<1.3: face(lk.get('mat','brk_red'),[[a[0],ylo,-a[1]],[b_[0],ylo,-b_[1]],[b_[0],T+.4,-b_[1]],[a[0],T+.4,-a[1]]],[n[0],0,-n[1]]);continue
            tw=dict(lk);tw.setdefault('fl',max(1,int(round((T-y0-tw.get('bh',1.5))/(3.2 if pr else 4.1)))))
            if i>0 and g.buffer(-1.2).contains(mid): tw.update(bh=max(M[0][1],1.)+.2,base='wall',bmat=lk.get('mat'));tw['fl']=max(1,int(round((T-y0-tw['bh'])/4.1)))
            if T-y0-tw.get('bh',1.5)<2.2: tw.update(bh=.5,base='wall',fl=1)
            FR.tower(a,b_,n,T,tw,rt)
            if lk.get('awnings') and l>7:                                                              # sloping metal awnings over the windows
                u_=(b_-a)/l;m_=max(1,int(l/6.7))
                for k_ in range(m_): FR.awning(lk['awnings'],a,u_,n,l*(k_+.06)/m_,l*(k_+.94)/m_,T-.9,.1,depth=1.4,drop=1.3)
        if pr: CP.hiproof(face,p,T+.45,'roof_'+rf_,slope=.8 if rf_=='charcoal' else .5,cap=6.5,flat='roof_grey')
        if pr and rf_=='charcoal' and p.area>90:
            uc=TX.cell(0,0)
            def gw(a,u,n,w,y0_,y1_): FR.pane(a,u,n,0,w,y0_,y1_,.03,uc)
            CP.gables(face,p,T+.45,.8,lk.get('mat','brk_red'),'roof_'+rf_,lk.get('cornice','st_lime'),at,window=gw)
        if ti: CP.hiproof(face,p,T+.45,'roof_tile',cap=7. if tl[i]>.38 else 4.3)
        elif not pr:
            from shapely.ops import triangulate
            q_=p.buffer(-3.5)
            for _ in range(min(7,int(p.area/420)) if q_.area>30 else 0):                                 # fans and air handlers on flat roofs
                u_=np.array([rt.uniform(q_.bounds[0],q_.bounds[2]),rt.uniform(q_.bounds[1],q_.bounds[3])])
                if not q_.contains(Point(*u_)) or any(w_.buffer(1.5).contains(Point(*u_)) for w_ in tall if w_ is not p): continue
                w1,w2,hh=rt.uniform(1.,2.6),rt.uniform(.8,1.6),rt.uniform(.9,2.1);e0=max(edges(p),key=lambda e:e[2]);ux=(e0[1]-e0[0])/e0[2];uy=e0[3];zb=T-.35;Q_=[u_+ux*a*w1+uy*b*w2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];mm='st_lightgrey' if rt.random()<.6 else 'st_grey';face(mm,[[v[0],zb+hh,-v[1]] for v in Q_],[0,1,0],at=at)
                for k_ in range(4): v,w_=Q_[k_],Q_[(k_+1)%4];nn=(v+w_)/2-u_;nn/=np.linalg.norm(nn);face(mm,[[v[0],zb,-v[1]],[w_[0],zb,-w_[1]],[w_[0],zb+hh,-w_[1]],[v[0],zb+hh,-v[1]]],[nn[0],0,-nn[1]],at=at)
            for z in triangulate(p):
                if p.contains(z.representative_point()): z=np.array(z.exterior.coords[:3]);face('gravel' if i==0 else 'roof_white',[[a[0],T-.35,-a[1]] for a in z],[0,1,0],at=at)
    FT[id]=g;col.append((C,ylo,y0+3.5));stat['n']+=1;stat['campus']=stat.get('campus',0)+1;info[id]=dict(h=round(max(m[1] for m in M),1),roof='tile' if tile else 'flat',wall=lk['mat'],top='',area=round(g.area));CPLOG.append((id,t_.get('name','')[:34],len(M),[round(m[1],1) for m in M],'tile %.2f rim %.2f'%(tl[0],rm[0]),lk['mat']))
    if name: namesign(g,name)
    return True
def namesign(g,name):
    """the low brick sign with a black plate that stands in front of campus buildings (position is a guess)"""
    best=None
    for a,b_,l,n in edges(g):
        if l<9: continue
        for k in(.5,.3,.7):
            p=a+(b_-a)*k+n*5.5;d=WL[RT.nearest(Point(*p))].distance(Point(*p));f=Point(*p).buffer(2.)
            if d>70 or f.intersects(road.buffer(1.5)) or any(z[2].intersects(f) for z in (BL[j] for j in BT.query(f))): continue
            s=d-l*.1
            if best is None or s<best[0]: best=(s,p,n,b_-a)
    if not best: return
    _,p,n,u=best;u=u/np.linalg.norm(u);w=float(np.clip(len(name)*.125+.5,1.8,3.6))/2;y=float(gz([p])[0]);a,b_=p-u*w,p+u*w
    for nn,A_,B_ in((n,a,b_),(-n,b_,a)): FR.box('brk_red',A_,B_,nn,0,.22,y-.2,y+.45);FR.box('st_black',A_,B_,nn,0,.16,y+.45,y+1.25)
    FR.sign(a,u,n,w,y+.85,.17,[name,'#f3efe2',.30,'round'])
    q=[a+n*.2,b_+n*.2,b_-n*.2,a-n*.2];col.append((np.array([*q,q[0]]),y-.2,y+1.3))
for id,t_,g in BL:
    q_=RB.mark(B,col,EXT) if RB.has(id) else None
    try: build(id,t_,g)
    except Exception as x: err.append((id,type(x).__name__,str(x)[:80]))
    if q_: print('own model',id,'old pieces left out:',RB.cut(id,g,q_,B,col,EXT))
import campus_marks as CMK
_p=GR.photo(-1400,660,2048,260.)[0];K.texture('stadium.dds',dds(Image.fromarray(np.clip(_p,0,255).astype('u1'))));MT['stadium']=K.material('stadium','stadium.dds',ksAmbient=.42,ksDiffuse=.40)
q_=RB.mark(B,col,EXT);print('landmarks',CMK.marks(face,FR,gz,col,E,top,photo_));X0<-2000 and print('water tower',CMK.west(face,FR,gz,col,top));print('campus buildings',len(CPLOG));pickle.dump(CPLOG,open('data/campus_log.pkl','wb'));RB.IDS and print('landmark pieces on own models left out:',RB.cut_area(B,q_,{i:g for i,_,g in BL}))
# ---- key buildings: the parts that make them recognisable
def slab(m,x0,x1,n0,n1,y0,y1,skip=''):
    for q,o,c in (([(x0,n1),(x1,n1)],(0,1),'n'),([(x0,n0),(x1,n0)],(0,-1),'s'),([(x1,n0),(x1,n1)],(1,0),'e'),([(x0,n0),(x0,n1)],(-1,0),'w')):
        if c not in skip: face(m,[[q[0][0],y0,-q[0][1]],[q[1][0],y0,-q[1][1]],[q[1][0],y1,-q[1][1]],[q[0][0],y1,-q[0][1]]],[o[0],0,-o[1]])
    if 't' not in skip: face(m,[[x0,y1,-n0],[x1,y1,-n0],[x1,y1,-n1],[x0,y1,-n1]],[0,1,0])
def pic(cell,x0,x1,n,y0,y1,s):
    """wall picture facing north (s=1) or south (s=-1)"""
    a,b,c_,d=TX.cell(*cell);q=[(x0,y0,a,d),(x1,y0,c_,d),(x1,y1,c_,b),(x0,y1,a,b)];face('atlas',[[x,y,-n] for x,y,_,_ in q],[0,0,-s],[[u,v] for *_,u,v in q])
def gablet(x0,x1,n0,n1,ye,rise,wall_,roof_,s,ov=.35):
    """small roof with its ridge running north-south; s = which end shows"""
    c=(x0+x1)/2;n=n1 if s>0 else n0;face(wall_,[[x0,ye,-n],[x1,ye,-n],[c,ye+rise,-n]],[0,0,-s]);k=rise/((x1-x0)/2);a,b=n0-(ov if s<0 else 0),n1+(ov if s>0 else 0)
    for sg,xe in((-1,x0-ov),(1,x1+ov)):
        P=[[c,ye+rise+.14,-a],[c,ye+rise+.14,-b],[xe,ye-k*ov+.14,-b],[xe,ye-k*ov+.14,-a]];face(roof_,P,[0,1,0]);D=[[p[0],p[1]-.15,p[2]] for p in P];face('trim',D,[0,-1,0]);face('trim',[D[3],D[2],P[2],P[3]],[sg,0,0]);i,j=(1,2) if s>0 else (0,3);face('trim',[D[i],D[j],P[j],P[i]],[0,0,-s])
GB={i:g for i,_,g in BL if not RB.has(i)}
def boxat(m,c,u,hx,hy,y0,y1,top=None,solid=0):
    '''upright box centred on c, hx along direction u, hy across'''
    u=np.asarray(u,float)/np.linalg.norm(u);v=np.array([-u[1],u[0]]);c=np.asarray(c,float);q=[c+u*a*hx+v*b*hy for a,b in((1,1),(-1,1),(-1,-1),(1,-1))]
    for i in range(4): a,b=q[i],q[(i+1)%4];n=(a+b)/2-c;face(m,[[a[0],y0,-a[1]],[b[0],y0,-b[1]],[b[0],y1,-b[1]],[a[0],y1,-a[1]]],[n[0],0,-n[1]])
    face(top or m,[[a[0],y1,-a[1]] for a in q],[0,1,0]);face(m,[[a[0],y0,-a[1]] for a in q],[0,-1,0])
    if solid: col.append((np.array(q+q[:1]),y0-.2,max(y1,y0+1.2)))
def polesign(c,u,w,h,yb,txt,fg,bg,pole=.14):
    '''two-sided panel on a post; u = direction along the panel'''
    u=np.asarray(u,float)/np.linalg.norm(u);c=np.asarray(c,float);n=np.array([u[1],-u[0]]);g0=float(gz([c])[0]);boxat('trimdark',c,u,pole,pole,g0-.2,g0+yb);EXT.append((c[0],c[1],g0,pole*1.3));boxat('trimdark',c,u,w/2+.06,.14,g0+yb,g0+yb+h+.12);k=text_cell(txt,fg,bg,w,h)
    for s_ in(1,-1): board(c+n*.15*s_-u*s_*w/2,c+n*.15*s_+u*s_*w/2,g0+yb+.06,g0+yb+h+.06,n*s_,k)
if 283273618 in GB:                                                      # Better World Market: glass entrance on the south side, sign on the west side
    b=GB[283273618].bounds;y=float(gz([(431,b[1]-1.)])[0]);xc=(b[0]+b[2])/2+4;slab('st_dark',xc-3.2,xc+3.2,b[1]-2.4,b[1]+.1,y-.3,y+3.1);
    for k in(-2.1,0,2.1): board((xc+k-1,b[1]-2.44),(xc+k+1,b[1]-2.44),y+.1,y+2.7,(0,-1),TX.cell(3,0),'atlas')
    col.append((np.array([(xc-3.2,b[1]-2.4),(xc+3.2,b[1]-2.4),(xc+3.2,b[1]),(xc-3.2,b[1]),(xc-3.2,b[1]-2.4)]),y-.3,y+3))
    W_=max((e for e in edges(GB[283273618]) if e[3]@np.array([-1,0])>.9),key=lambda e:e[2]);a,b_,l,n=W_;u=(b_-a)/l;yy=float(gz([b_+n])[0]);q=b_-u*7+n*.12;board(q-u*1.5,q+u*1.5,yy+1.75,yy+2.75,n,text_cell('NO EBT','#111111','#f6f6f2',3.,1.));print('NO EBT sign at',np.round(q,1),'facing',np.round(n,2))
if 283273619 in GB:                                                      # JL Records: sign and door on the south end, blue window frames
    g=GB[283273619]
    for a,b,l,n in edges(g):
        u=(b-a)/l;y=float(gz([(a+b)/2+n])[0])
        if n@np.array([0,-1.])>.9 and l>8:
            q=(a+b)/2+n*.3;board(q-u*1.1,q+u*1.1,y+.1,y+2.4,n,TX.cell(3,0),'atlas');q=(a+b)/2+n*.36;board(q-u*2.7,q+u*2.7,y+2.6,y+3.35,n,text_cell('JL RECORDS','#1c1c1c','#f5f4ee',5.4,.75))
            for o in(-5.2,5.2): p=(a+b)/2+n*2.6+u*o;boxat('st_tan',p,u,.6,.6,y-.2,y+.55,'sid_green',1)
            for o in(-2.6,2.6): EXT.append((*((a+b)/2+n*3.2+u*o),y,.12));boxat('st_yellow',(a+b)/2+n*3.2+u*o,u,.09,.09,y-.2,y+1.)
        for k in range(int(l/5.)):
            s_=l*(k+.5)/int(l/5.);q=a+u*s_+n*.28
            if n@np.array([0,-1.])>.9 and abs(s_-l/2)<3.2 or abs(n[0])<.5 and n[1]>0: continue
            board(q-u*.85,q+u*.85,y+1.2,y+2.35,n,(0,0,1,1),'st_blue');q=q+n*.02;board(q-u*.74,q+u*.74,y+1.3,y+2.25,n,TX.cell(3,3),'atlas')
if 116427228 in GB: polesign((-84,-566),(.5,-.86),2.6,2.6,4.6,"M",'#ffc72c','#a8201c',.2);c=np.array(GB[116427228].centroid.coords[0])
# Speedway: canopy over the pumps, store front, street sign
cn=np.array([(105,-714),(119,-720),(112,-736.5),(97,-730)],float);y=float(np.median(gz(cn)));u=cn[1]-cn[0];hc=y+4.5
for i in range(4):
    a,b=cn[i],cn[(i+1)%4];n=(a+b)/2-cn.mean(0);e=(b-a)/np.linalg.norm(b-a);n=n-(n@e)*e;n/=np.linalg.norm(n)
    for m,o,p0,p1 in(('st_white',0,0,1.),('st_red',.02,.18,.5)): a_,b_=a+n*o,b+n*o;face(m,[[a_[0],hc+p0,-a_[1]],[b_[0],hc+p0,-b_[1]],[b_[0],hc+p1,-b_[1]],[a_[0],hc+p1,-a_[1]]],[n[0],0,-n[1]])
    if i in(0,2,3): l,r=(a,b) if np.cross(np.r_[b-a,0],np.r_[n,0])[2]<0 else (b,a);q=(a+b)/2+n*.05;d=(r-l)/np.linalg.norm(r-l);board(q-d*1.9,q+d*1.9,hc+.12,hc+.9,n,text_cell('Speedway','#c01f26','#f4f3ee',3.8,.78))
face('st_white',[[p[0],hc,-p[1]] for p in cn],[0,-1,0]);face('gravel',[[p[0],hc+1,-p[1]] for p in cn],[0,1,0])
for s_ in(.2,.5,.8):
    for t2 in(.27,.73):
        p=(cn[0]*(1-s_)+cn[3]*s_)*(1-t2)+(cn[1]*(1-s_)+cn[2]*s_)*t2;g0=float(gz([p])[0]);ud=cn[3]-cn[0];boxat('brk_brown',p,ud,.32,.32,g0-.2,g0+1.5);boxat('st_white',p,ud,.16,.16,g0+1.5,hc);EXT.append((*p,g0,.45));d=ud/np.linalg.norm(ud)
        for o in(-1.5,1.5): q=p+d*o;boxat('trim',q,ud,.45,.28,g0,g0+1.75,'st_red');boxat('st_dark',q,ud,.3,.30,g0+1.0,g0+1.5);EXT.append((*q,g0,.5))
        boxat('found',p,ud,2.4,.55,g0-.2,g0+.14)
if 860777066 in GB:
    sd=[e for e in edges(GB[860777066]) if e[3]@((cn.mean(0)-np.array(GB[860777066].centroid.coords[0]))/20)>.5 and e[2]>8]
    for a,b,l,n in sd:
        u=(b-a)/l;y=float(gz([(a+b)/2+n])[0]);nb=int(l/3.3)
        for k in range(nb): q=a+u*(l*(k+.5)/nb)+n*.3;board(q-u*1.4,q+u*1.4,y+.15,y+2.5,n,TX.cell(3,0),'atlas')
        q=(a+b)/2+n*.36;board(q-u*2.2,q+u*2.2,y+2.55,y+3.25,n,text_cell('Speedway','#ffffff','#c01f26',4.4,.7))
polesign((144.5,-729),(-.45,-.9),2.4,2.8,.35,'Speedway|REGULAR|DIESEL','#ffffff','#c01f26',.3)
HB={i:(g,info.get(i)) for i,_,g in BL if str(i) in HERO and not RB.has(i)}
if 1117014598 in HB:                                                    # Dehart house: brick sun porch with its own gable, door beside it
    y=float(gz([(-53.2,560.5)])[0]);x0,x1,n0,n1=-53.0,-48.5,559.9,562.1;f=y+.55
    slab('brk_brown',x0,x1,n0,n1,y-.4,f+.75,'s');slab('trim',x0+.04,x1-.04,n0,n1-.04,f+.75,f+2.35,'st');face('trim',[[x0,f+2.35,-n0],[x1,f+2.35,-n0],[x1,f+2.35,-n1],[x0,f+2.35,-n1]],[0,-1,0])
    for i in range(3): w=(x1-x0-.5)/3;pic((3,3),x0+.25+i*w+.05,x0+.25+(i+1)*w-.05,n1-.02,f+.80,f+2.10,1)
    gablet(x0,x1,n0-2.,n1,f+2.35,1.35,'sid_white','roof_light',1);pic((2,1),-54.35,-53.3,560.0+.06,f,f+2.1,1);slab('found',-54.6,-53.05,560.0,561.5,y-.4,f,'s')
    for i in range(3): slab('found',-54.5,-53.15,561.5,561.5+.32*(i+1),y-.4,f-.16*(i+1),'s')
if 1117014597 in HB:                                                    # navy garage beside it: two white doors facing the street
    g,_=HB[1117014597];b=g.bounds;y=float(gz([((b[0]+b[2])/2,b[3]+.4)])[0]);c=(b[0]+b[2])/2
    for q in(c-1.45,c+1.45): pic((3,2),q-1.25,q+1.25,b[3]+.05,y-.02,y+2.15,1)
if 283273616 in HB:                                                     # boathouse: taller middle bay on the south end, brick piers, three high windows
    g,_=HB[283273616];xs=(442.2+484.2)/2;n=-512.95;y=float(gz([(xs,n-1.)])[0]);x0,x1=xs-6.,xs+6.;pr=.7;n0=n-pr;top_=y+6.9
    slab('panel',x0,x1,n0,n+9.,y-.4,top_,'nt');gablet(x0,x1,n0,n+12.,top_,1.5,'panel','metalroof',-1,.45)
    for x in(x0,x0+3.8,x1-4.4,x1-.6): slab('brk_brown',x,x+.6,n0-.18,n0,y-.4,y+5.3,'n')
    for i in range(3): c=xs+(i-1)*3.6;pic((3,3),c-.5,c+.5,n0-.02,y+5.5,y+6.9,-1);pic((3,0),c-1.25,c+1.25,n0-.02,y+.1,y+2.7,-1)
    for c in(xs-9.,xs-12.5,xs+9.,xs+12.5): pic((3,3),c-1.1,c+1.1,n-.06,y+.8,y+2.2,-1)
    gn=HB[283273616][0].bounds[3];yb=float(np.median(gz([(q,gn+1.5) for q in(447,455,463,471,479)])))      # back (north) side: five roll-up boat doors
    for k in range(5): c=(x0+x1)/2+(k-2)*8.1;board((c+2.3,gn+.09),(c-2.3,gn+.09),yb-.02,yb+4.1,(0,1),(0,0,1,1),'baydoor')
    for k in range(5):
        c=(x0+x1)/2+(k-2)*8.1
        for a,b,p,q in((c-2.5,c-2.3,0,4.3),(c+2.3,c+2.5,0,4.3),(c-2.5,c+2.5,4.1,4.3)): slab('trim',a,b,gn,gn+.14,yb+p-(.2 if p==0 else 0),yb+q,'s')
        for o in(-2.75,2.75): slab('st_yellow',c+o-.08,c+o+.08,gn+.5,gn+.66,yb-.2,yb+1.05);EXT.append((c+o,gn+.58,yb,.12))
    pic((2,1),(x0+x1)/2+3.4,(x0+x1)/2+4.5,gn+.08,yb,yb+2.15,1)
    for x in(441.9,484.45):                                            # white downspouts and bay doors along the sides
        for q in np.arange(-508,-476,7.6): slab('trim',x-.06,x+.06,q,q+.12,y-.2,y+4.9,'t')
K.tex=[(a,dds(SA) if a=='signs.dds' else dds(FR.im) if a=='letters.dds' else b) for a,b in K.tex]
bad=[(i,round(f.intersection(road).area,1)) for i,f in FT.items() if f.intersection(road).area>.05];print('finished walls or porches standing in a street:',bad)
print(stat,'failed',len(err),err[:4]);n=B.write(K,'house');K.save(f'{OUT}/houses.kn5','houses');print('houses.kn5',os.path.getsize(f'{OUT}/houses.kn5')>>20,'MB',n,'triangles',len(K.nodes),'meshes')
pickle.dump(dict(posts=EXT,feet=FT,walls=col,polys=[b[2] for b in BL],info=info,real=sorted(RB.IDS)),open('data/houses.pkl','wb'));h=np.array([v['h'] for v in info.values()]);print('wall heights (m): median %.1f, 5-95%% %.1f-%.1f, tallest %.1f'%(np.median(h),*np.percentile(h,[5,95]),h.max()))
