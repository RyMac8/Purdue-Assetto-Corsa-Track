"""Step 11: power poles and wires, lamps, signals, signs, the river and the background -> props.kn5"""
from common import *
import sys,pickle,math,collections;sys.path.insert(0,'scripts')
from gl import Surf
from kn5write import KN5,Batch,dds
import tex as TX,ground as GR
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter as GF
from shapely import contains_xy,prepare
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union,polygonize,linemerge
from shapely.strtree import STRtree
OUT='build/west_lafayette';sh=pickle.load(open('data/shapes.pkl','rb'));road,area=sh['road'],sh['area'];S=Surf(np.load('data/surface.npy'));t=np.load('data/terrain.npz');G=__import__('river').carve(t['ground'])[0]-Z0;E=GR.osm();HS=pickle.load(open('data/houses.pkl','rb'));hb=unary_union(HS['polys']);rng=np.random.default_rng(3)
K=KN5();B=Batch();solid=[];up=[0,1,0]
def gz(p):
    p=np.asarray(p,float).reshape(-1,2);z=S(p);i=np.clip((p[:,0]-X0).astype(int),0,G.shape[1]-1);j=np.clip((p[:,1]-Y0).astype(int),0,G.shape[0]-1);h=G[j,i];k=p[:,0]>X1-1;h=h.copy()
    if k.any(): h[k]=__import__('river').beyond(p[k],h[k])
    return np.where(np.isfinite(z),z,h)
def mat(n,im,a=.40,d=.38,**k): K.texture(n+'.dds',dds(im));return K.material(n,n+'.dds',ksAmbient=a,ksDiffuse=d,**k)
WD=mat('polewood',TX.flat((112,94,76),.10));BK=mat('blackmetal',TX.flat((38,40,42),.03),ksSpecular=.2,ksSpecularEXP=40.);ST=mat('steel',TX.flat((150,154,156),.03),ksSpecular=.2,ksSpecularEXP=40.);LG=mat('lampglass',TX.flat((236,232,214),.01),.6,.4);WI=mat('wire',TX.flat((30,30,32),.0,16))
def tube(m,p0,p1,r0,r1,k=6,at=None):
    p0,p1=np.array(p0,float),np.array(p1,float);d=p1-p0;l=np.linalg.norm(d);d/=l;a=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [1.,0,0]);a/=np.linalg.norm(a);b=np.cross(d,a);th=np.linspace(0,2*np.pi,k+1);D=np.outer(np.cos(th),a)+np.outer(np.sin(th),b);V=np.vstack([p0+D*r0,p1+D*r1]);F=[]
    for i in range(k): F+=[[i,i+1,k+2+i],[i,k+2+i,k+1+i]]
    F=np.array(F);f=np.cross(V[F[0][1]]-V[F[0][0]],V[F[0][2]]-V[F[0][0]]);F=F[:,::-1] if f@D[0]<0 else F;B.add(m,V,np.vstack([D,D]),np.column_stack([np.tile(np.linspace(0,1,k+1),2),np.r_[np.zeros(k+1),np.full(k+1,l*.5)]]),F,at=at)
def boxy(m,c,f,hx,hy,hz,uv=None):
    f=np.array([f[0],0,-f[1]])/np.linalg.norm(f);r=np.cross(f,[0,1,0]);u=np.array([0,1.,0]);c=np.array(c,float)
    for n,a,b,h,ha,hb_ in((f,r,u,hx,hy,hz),(-f,-r,u,hx,hy,hz),(r,-f,u,hy,hx,hz),(-r,f,u,hy,hx,hz),(u,r,-f,hz,hy,hx),(-u,r,f,hz,hy,hx)):
        V=np.array([c+n*h-a*ha-b*hb_,c+n*h+a*ha-b*hb_,c+n*h+a*ha+b*hb_,c+n*h-a*ha+b*hb_]);T=[[0,1,2],[0,2,3]]
        if np.cross(V[1]-V[0],V[2]-V[0])@n<0: T=[[0,2,1],[0,3,2]]
        B.add(m,V,np.tile(n,(4,1)),[[0,1],[1,1],[1,0],[0,0]],T)
def wire(p,q,sag=.5,n=8):
    u=np.linspace(0,1,n+1)[:,None];P=np.array(p)*(1-u)+np.array(q)*u;P[:,1]-=4*sag*(u*(1-u))[:,0];d=np.array(q)-np.array(p);s=np.cross(d,[0,1,0]);s=s/np.linalg.norm(s)*.018;v=np.array([0,.018,0])
    for o in(s,v):
        V=np.vstack([P-o,P+o]);F=[]
        for i in range(n): a,b=i,i+n+1;F+=[[a,b,b+1],[a,b+1,a+1],[a,b+1,b],[a,a+1,b+1]]
        B.add(WI,V,np.tile([0,1.,0],(len(V),1)),np.zeros((len(V),2))+.5,F)
W=[w for w in ways() if LineString(w['g']).intersects(area)];wd={int(k):v['w'] for k,v in json.load(open('data/widths.json')).items()};width=lambda w:wd.get(w['id'],8.)
noroad=road.buffer(.7);prepare(noroad);inner=area.buffer(-2.5);prepare(inner);hp=hb.buffer(.6);prepare(hp);taken=[]
def spot(p,d):
    """move a post away from the street until it is off the road"""
    for k in np.arange(0,4.5,.3):
        q=np.array(p)+np.array(d)*k
        if not contains_xy(noroad,*q): return q if contains_xy(inner,*q) and not contains_xy(hp,*q) else None
    return None
def lines(name): 
    L=linemerge([LineString(w['g']) for w in W if w['name']==name]);return list(getattr(L,'geoms',[L]))
import clearway as CW
BH,SH=Batch(1e6),[]                                                               # light posts the lap's walls need out of the way, kept for free roam
def holdable(fn):
    def g(p,*a,**k):
        global B,solid
        if not CW.held('lights',p): return fn(p,*a,**k)
        b,s=B,solid;B,solid=BH,SH;fn(p,*a,**k);B,solid=b,s
    return g
@holdable
def cobra(p,d,y0,h=8.5,m=BK,arm=2.4):
    b=np.array([p[0],y0,-p[1]]);d3=np.array([d[0],0,-d[1]]);tube(m,b-[0,.2,0],b+[0,h,0],.10,.06,8);tube(m,b+[0,h,0],b+[0,h+.45,0]+d3*arm,.04,.035,5);boxy(m,b+[0,h+.45,0]+d3*(arm+.3),d,.36,.13,.07);boxy(LG,b+[0,h+.37,0]+d3*(arm+.32),d,.24,.09,.02);solid.append((*p,y0,.12))
cnt=dict(poles=0,lamps=0,signals=0,stop=0,names=0)
def poles(name,side,y0n=-1e9,y1n=1e9,step=38,lampevery=2,arms=1,h=11.,xr=(-1e9,1e9),off=5.,m=None):
    """wood poles with wires along one side (side: compass vector pointing to it)"""
    for L in lines(name):
        if L.length<60: continue
        n=max(2,int(L.length/step));prev=None
        for i in range(n+1):
            s=min(max(i/n*L.length,1),L.length-1);a=np.array(L.interpolate(s-1).coords[0]);b=np.array(L.interpolate(s+1).coords[0]);f=(b-a)/np.linalg.norm(b-a);r=np.array([-f[1],f[0]]);r=r if r@np.array(side)>0 else -r;c=(a+b)/2
            if not(y0n<c[1]<y1n and xr[0]<c[0]<xr[1]): prev=None;continue
            q=spot(c+r*off,r)
            if q is None or any(np.hypot(*(q-z))<15 for z in taken): continue
            taken.append(q);y=float(gz(q)[0]);o=np.array([q[0],y,-q[1]]);tube(m or WD,o-[0,.3,0],o+[0,h,0],.16 if m is None else .3,.11 if m is None else .16,7);r3=np.array([r[0],0,-r[1]]);solid.append((*q,y,.18));cnt['poles']+=1;tip=[]
            for k in range(arms):
                yb=h-.45-k*1.5;tube(WD,o+[0,yb,0]-r3*1.15,o+[0,yb,0]+r3*1.15,.06,.06,4)
                for z in(-1.05,0.,1.05): tube(ST,o+[0,yb+.04,0]+r3*z,o+[0,yb+.22,0]+r3*z,.04,.03,4);tip.append(o+[0,yb+.22,0]+r3*z)
            tip+=[o+[0,h-3.2,0]+r3*-.16,o+[0,h-3.7,0]+r3*-.16]
            if i%lampevery==0: boxy(ST,o+[0,h-2.6,0]-r3*2.2,-r,.32,.12,.07);tube(ST,o+[0,h-2.9,0],o+[0,h-2.6,0]-r3*2.,.03,.03,4)
            if prev is not None and np.linalg.norm(prev[0]-tip[0])<75:
                for p,q_ in zip(prev,tip): wire(p,q_,.55)
            prev=tip
poles('Vine Street',(-1,0));poles('North River Road',(1,0),430,1100,42,2,2,12.);poles('South River Road',(-1,0),-1100,-640,42,3,1,12.);poles('Chauncey Avenue',(1,0),-60,1100,40,3)
if X0<-2000: poles('West Stadium Avenue',(0,-1),300,520,72,99,2,17.,(-2330,-1570),9.,BK);poles('McCormick Road',(1,0),-330,300,45,99,1,12.,(-2480,-2200),7.)     # campus west, 2021 street photos and the aerial photo
def row(name,step,fn,both=False,lo=-1e9,hi=1e9,xr=(-1e9,1e9),side=None):
    for L in lines(name):
        for i,s in enumerate(np.arange(step/2,L.length-4,step)):
            a=np.array(L.interpolate(s-1).coords[0]);b=np.array(L.interpolate(s+1).coords[0]);f=(b-a)/np.linalg.norm(b-a);r=np.array([-f[1],f[0]])*(1 if i%2 else -1);c=(a+b)/2
            if not(lo<c[1]<hi and xr[0]<c[0]<xr[1]): continue
            if side is not None: r=r if r@np.array(side)>0 else -r
            q=spot(c+r*4.5,r)
            if q is None or any(np.hypot(*(q-z))<14 for z in taken): continue
            taken.append(q);fn(q,-r,float(gz(q)[0]));cnt['lamps']+=1
@holdable
def bell(p,d,y):
    """black post with a hanging bell lamp, as on Salisbury"""
    b=np.array([p[0],y,-p[1]]);d3=np.array([d[0],0,-d[1]]);tube(BK,b-[0,.2,0],b+[0,.6,0],.14,.10,8);tube(BK,b+[0,.6,0],b+[0,5.2,0],.07,.05,8);tube(BK,b+[0,5.2,0],b+[0,5.7,0]+d3*.45,.035,.03,5);tube(BK,b+[0,5.7,0]+d3*.45,b+[0,5.45,0]+d3*.8,.03,.03,5);tube(BK,b+[0,5.45,0]+d3*.8,b+[0,5.0,0]+d3*.8,.07,.30,10);tube(LG,b+[0,5.0,0]+d3*.8,b+[0,4.86,0]+d3*.8,.22,.12,8);solid.append((*p,y,.10))
def banner():
    A=Image.new('RGB',(256,512),(24,24,26));d=ImageDraw.Draw(A);d.rectangle((0,330,255,511),fill=(196,164,92));d.text((128,150),'P',(206,176,104),ImageFont.truetype('C:/Windows/Fonts/arialbi.ttf',200),anchor='mm');d.text((128,290),'PURDUE',(236,232,222),ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',50),anchor='mm');d.text((128,420),'BOILER UP',(26,26,28),ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',40),anchor='mm');return A
BNR=mat('banner',banner(),.45,.40)
@holdable
def lantern(p,d,y,flag=False):
    """black campus post with a tall clear lantern, some with a black and gold banner"""
    b=np.array([p[0],y,-p[1]]);d3=np.array([d[0],0,-d[1]]);s3=np.cross([0,1,0],d3);tube(BK,b-[0,.2,0],b+[0,.75,0],.17,.11,8);tube(BK,b+[0,.75,0],b+[0,3.75,0],.07,.055,8);tube(BK,b+[0,3.75,0],b+[0,3.9,0],.12,.17,8);tube(LG,b+[0,3.9,0],b+[0,4.55,0],.135,.17,8)
    for k in range(4): a=k*np.pi/2;o=np.array([np.cos(a),0,np.sin(a)]);tube(BK,b+[0,3.9,0]+o*.15,b+[0,4.55,0]+o*.185,.012,.012,4)
    tube(BK,b+[0,4.55,0],b+[0,4.72,0],.23,.08,8);tube(BK,b+[0,4.72,0],b+[0,4.9,0],.03,.015,5);solid.append((*p,y,.11))
    if flag:
        for h in(3.55,2.25): tube(BK,b+[0,h,0],b+[0,h,0]+s3*.75,.018,.018,4)
        V=np.array([b+[0,2.27,0]+s3*.1,b+[0,2.27,0]+s3*.72,b+[0,3.53,0]+s3*.72,b+[0,3.53,0]+s3*.1]);n_=np.cross(V[1]-V[0],V[2]-V[0]);n_/=np.linalg.norm(n_)
        B.add(BNR,V+n_*.005,np.tile(n_,(4,1)),[[0,1],[1,1],[1,0],[0,0]],[[0,1,2],[0,2,3]]);B.add(BNR,V-n_*.005,np.tile(-n_,(4,1)),[[1,1],[0,1],[0,0],[1,0]],[[0,2,1],[0,3,2]])
# campus: mapped lamps first, then rows along the streets
CAMP=campus_area();nl_=0;WLN=[LineString(w['g']) for w in W]
for x in E:
    if x['type']=='node' and x.get('tags',{}).get('highway')=='street_lamp':
        p=ll([(x['lat'],x['lon'])])[0]
        if not CAMP.contains(Point(*p)) or not contains_xy(inner,*p) or contains_xy(noroad,*p) or contains_xy(hp,*p): continue
        l=min(WLN,key=lambda l:l.distance(Point(*p)));q=np.array(l.interpolate(l.project(Point(*p))).coords[0])-p;k=np.hypot(*q);taken.append(p);nl_+=1;cnt['lamps']+=1;lantern(p,q/max(k,.1),float(gz(p)[0]),nl_%3==0 and k<16)
def twin(p,d,y):
    """black post with two arms, along the road, as on Stadium Avenue west"""
    cobra(p,d,y,9.5);b=np.array([p[0],y,-p[1]]);d3=-np.array([d[0],0,-d[1]]);tube(BK,b+[0,9.5,0],b+[0,9.9,0]+d3*1.6,.04,.035,5);boxy(BK,b+[0,9.9,0]+d3*1.9,d,.36,.13,.07)
if X0<-2000: row('West Stadium Avenue',30,twin,lo=300,hi=520,xr=(-2400,-1570),side=(0,-1));row('McCormick Road',44,lambda p,d,y:cobra(p,d,y),lo=-340,hi=520);row('Tower Drive',44,lambda p,d,y:cobra(p,d,y,8.,ST));row('David Ross Road',44,lambda p,d,y:cobra(p,d,y,8.,ST))
for n in('North Martin Jischke Drive','3rd Street','MacArthur Drive','1st Street','Mc Cutcheon Drive') if X0<-2000 else (): row(n,38,lambda p,d,y,_c=[0]:(_c.__setitem__(0,_c[0]+1),lantern(p,d,y,_c[0]%4==0)))
for n in('Mitch Daniels Boulevard','North University Street','West Stadium Avenue','Memorial Mall Drive','Oval Drive','North Russell Street','Waldron Street','Cary Drive','John R. Wooden Drive','West Wood Street','Marsteller Street','South University Street','South Russell Street','Agricultural Mall','South Grant Street'): row(n,36,lambda p,d,y,_c=[0]:(_c.__setitem__(0,_c[0]+1),lantern(p,d,y,_c[0]%3==0)))
for L_c in lines('North Grant Street'): pass
row('Northwestern Avenue',44,lambda p,d,y:cobra(p,d,y))
row('North Salisbury Street',46,bell);row('South Salisbury Street',46,bell)
for n in('East State Street','West State Street','Fowler Avenue','Wiggins Street','South River Road','Tapawingo Drive'): row(n,48,lambda p,d,y:cobra(p,d,y))
row('North River Road',50,lambda p,d,y:cobra(p,d,y,9.),hi=430);row('Robinson Street',60,lambda p,d,y:cobra(p,d,y,8.,ST));row('North Grant Street',55,lambda p,d,y:cobra(p,d,y,8.,ST))
# ---- junctions: signals, stop signs, street names
cn={}
for w in W:
    if w['tags'].get('highway')=='service': continue
    for i,q in enumerate(w['nodes']): cn.setdefault(q,[w['g'][i],[]])[1].append((w,i))
font=lambda z:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',z)
names=sorted({w['name'] for w in W if w['name'][0].isupper()});ab=lambda n:n.replace('North ','N ').replace('South ','S ').replace('East ','E ').replace('West ','W ').replace(' Street',' St').replace(' Avenue',' Ave').replace(' Drive',' Dr').replace(' Road',' Rd').replace(' Lane',' Ln').replace(' Court',' Ct')
NS=Image.new('RGB',(1024,2048),(16,96,62));d=ImageDraw.Draw(NS);cellN={}
for i,n in enumerate(names[:128]):
    x,y=(i%4)*256,(i//4)*64;z=38
    while d.textlength(ab(n),font(z))>226: z-=1
    d.rectangle((x+3,y+3,x+252,y+60),outline=(232,236,232),width=3);d.text((x+128,y+32),ab(n),(240,243,240),font(z),anchor='mm');cellN[n]=(x/1024+.001,y/2048+.0005,(x+256)/1024-.001,(y+64)/2048-.0005)
NM=mat('streetnames',NS,.45,.4)
import signs as SG
from PIL import ImageDraw as _D
AT,UV_=SG.atlas();TM=mat('trafficsigns',AT,.45,.42)
def sigface(lit):
    A=Image.new('RGB',(64,192),(30,31,30));d=ImageDraw.Draw(A)
    for i,(on,off) in enumerate((((255,60,44),(58,20,18)),((250,190,50),(60,46,16)),((70,240,150),(16,54,36)))): d.ellipse((11,9+i*60,53,51+i*60),fill=on if lit==i else off)
    return A
SR=mat('signal_red',sigface(0),.85,.3);SGn=mat('signal_green',sigface(2),.85,.3);YB=mat('signalbody',TX.flat((196,158,40),.02));A=Image.new('RGB',(64,64),(26,27,26));d=ImageDraw.Draw(A);d.rectangle((14,14,50,50),fill=(230,96,36));PH=mat('walksignal',A,.8,.3);HT=Image.new('RGB',(4,4),(168,172,172));SB=mat('signback',HT,.42,.36)
def outline(n):
    s=SG.F[n][2];return s or [(-1,-1),(1,-1),(1,1),(-1,1)]
def shape(m,c,n,w,h,uv,pts,back=SB):
    """flat sign of any outline facing n (east, north); c = centre"""
    n=np.array([n[0],0,-n[1]],float);n/=np.linalg.norm(n);r=np.cross([0,1,0],n);c=np.array(c,float);u=np.array([0,1.,0]);V=np.array([c+r*a*w/2+u*b*h/2 for a,b in pts]);a0,b0,a1,b1=uv;U=[[a0+(a+1)/2*(a1-a0),b1-(b+1)/2*(b1-b0)] for a,b in pts];T=[[0,i,i+1] for i in range(1,len(pts)-1)]
    if np.cross(V[1]-V[0],V[2]-V[0])@n<0: T=[q[::-1] for q in T]
    B.add(m,V+n*.02,np.tile(n,(len(V),1)),U,T);B.add(back,V,np.tile(-n,(len(V),1)),U,[q[::-1] for q in T])
def plate(m,c,n,w,h,uv,back=SB): shape(m,c,n,w,h,uv,[(-1,-1),(1,-1),(1,1),(-1,1)],back)
def march(p,d,far=18.,ok=None):
    """walk from p along d until off every street"""
    for k in np.arange(0,far,.25):
        q=np.asarray(p)+np.asarray(d)*k
        if not contains_xy(noroad,*q): return q if contains_xy(inner,*q) and not contains_xy(hp,*q) else None
    return None
# ---- stop lights: centres of the lit junctions on the map and in the street photos
CEN=[(-585,55),(-182,-14),(179,-44),(-294,-464),(-182,-100),(9,-436),(119,-704),(226,83),(111,-204),(-390,-403),(-484,-392),(-75,-600),(-392,-178)];CEN=[np.array(c,float) for c in CEN]
for x in E:
    if x['type']=='node' and x.get('tags',{}).get('highway')=='traffic_signals':
        q=ll([(x['lat'],x['lon'])])[0]
        if contains_xy(inner,*q) and min(np.hypot(*(q-c)) for c in CEN)>45: CEN.append(q)
heads=SG.clusters(lambda v:v.startswith('object--traffic-light--general'),r=2.5,ang=40);black={(119,-704),(-75,-600),(9,-436),(179,-44)};rank=dict(primary=4,secondary=4,tertiary=3,residential=1,unclassified=1)
import edges as ED
def approaches(c):
    """streets carrying traffic towards a junction: (heading, centre of those lanes, right curb point, left limit point, way, lanes)"""
    o=[]
    for w in W:
        if w['tags'].get('highway') in('service',) or not ED.has(w['id']): continue
        l=LineString(w['g'])
        if l.distance(Point(*c))>30 or l.length<6: continue
        s=np.arange(.5,l.length,1.5);p,n=ED.along(w['g'],s);L,R=ED.lr(w['id'],s);dist=np.hypot(*(p-c).T)
        for k in(1,-1):
            if k<0 and w['tags'].get('oneway')=='yes': continue
            f=np.column_stack([n[:,1],-n[:,0]])*k;to=((c-p)*f).sum(1);ok=(dist>17)&(dist<34)&(to>.80*dist)
            if not ok.any(): continue
            i=np.where(ok)[0][np.argmin(np.abs(dist[ok]-22))];right=p[i]+n[i]*(R[i] if k>0 else L[i]);left=p[i]+n[i]*(L[i] if k>0 else R[i]) if w['tags'].get('oneway')=='yes' else p[i]+n[i]*(L[i]+R[i])/2;o.append((f[i],right,left,w))
    o.sort(key=lambda a:-np.hypot(*(a[1]-a[2])));g=[]
    for a in o:
        if all(a[0]@b[0]<.80 for b in g): g.append(a)
    return g
lit=[]
for c in CEN:
    ap=approaches(c)
    if len(ap)<2: continue
    best=max(range(len(ap)),key=lambda i:(rank.get(ap[i][3]['tags'].get('highway'),2),np.hypot(*(ap[i][1]-ap[i][2]))));main=ap[best][0];blk=tuple(int(v) for v in c) in black or c[0]<-430;body=BK if blk else YB
    for f,ri,le,w in ap:
        r=np.array([f[1],-f[0]]);wd_=max(np.dot(ri-le,r),3.);hd=[p for p,u,_ in heads if np.hypot(*(p-c))<32 and u@-f>.75];al=np.clip(np.median([(p-c)@f for p in hd]) if len(hd)>1 else 10.,5.,17.);best_=None
        for da in(0,2,4,-2,6,-4,8,10,13,-7):                             # far side of the junction, where the arm is shortest
            a=al+da
            if a<3: continue
            q0=ri+f*((c+f*a-ri)@f);q=march(q0,r,14.)
            if q is None: continue
            k=np.hypot(*(q-q0))+abs(da)*.5
            if best_ is None or k<best_[0]: best_=(k,q)
        if best_ is None: continue
        q=best_[1]+r*.4;q=q if contains_xy(inner,*q) and not contains_xy(hp,*q) else best_[1];y=float(gz(q)[0]);b=np.array([q[0],y,-q[1]]);e=-np.array([r[0],0,-r[1]]);le_=(q-le)@r;ri_=(q-ri)@r;n=int(np.clip(round(wd_/3.4),2,3));at=[ri_+wd_*(i+.5)/n for i in range(n)]
        if at[-1]-at[0]<2.6: at=[at[0],at[0]+2.6]
        L_=max(at)+.5;share=next((z for z in lit if np.hypot(*(z-q))<1.6),None);arm=lambda a:5.35+1.2*(1-(1-np.clip(a/L_,0,1))**2.3);zs=np.linspace(0,1,7)*L_;tube(BK,b-[0,.2,0],b+[0,.35,0],.24,.20,8);tube(BK,b+[0,.35,0],b+[0,8.7 if blk else 6.0,0],.14,.08,8)
        for a0,a1 in zip(zs[:-1],zs[1:]): tube(BK,b+[0,arm(a0),0]+e*a0,b+[0,arm(a1),0]+e*a1,.10-.05*a0/L_,.10-.05*a1/L_,6)
        if blk: tube(BK,b+[0,8.6,0],b+[0,8.95,0]+e*1.5,.045,.04,5);boxy(BK,b+[0,8.95,0]+e*1.75,r,.34,.14,.06);boxy(LG,b+[0,8.88,0]+e*1.75,r,.26,.10,.02)
        lit.append(q);taken.append(q)
        if share is None: solid.append((*q,y,.16))
        go=SGn if abs(f@main)>.8 else SR;cnt['signals']+=1;f3=np.array([f[0],0,-f[1]])
        for a in at: p=b+[0,arm(a)-.12,0]+e*a;boxy(body,p,f,.12,.19,.54);plate(go,p-f3*.13,-f,.36,1.04,(0,0,1,1),body);cnt['heads']=cnt.get('heads',0)+1
        p=b+[0,3.2,0]-f3*.25;boxy(body,p,f,.12,.19,.54);plate(go,p-f3*.13,-f,.36,1.04,(0,0,1,1),body)        # one more on the post
        for s_ in(f,r): p=b+[0,2.45,0]+np.array([s_[0],0,-s_[1]])*.24;boxy(BK,p,s_,.10,.2,.2);plate(PH,p+np.array([s_[0],0,-s_[1]])*.11,s_,.36,.36,(0,0,1,1),BK)
        if np.hypot(*(ri-le))>0 and w['name'] in cellN:
            nn=[z for z in ap if abs(z[0]@f)<.6 and z[3]['name'] in cellN and z[3]['name']!=w['name']]
            if nn: p=b+[0,arm(min(L_*.5,at[0]+1.3)),0]+e*min(L_*.5,at[0]+1.3);plate(NM,p-f3*.1,-f,1.7,.43,cellN[nn[0][3]['name']],NM)
# ---- traffic signs where the street photos show them
WS=[w for w in W if w['tags'].get('highway') not in('footway','path','steps')];posts_=[];real=[];away=0;LEFTOK={'keepr','keepl','owr','owl','circ','chevl','chevr','obj','noentry','noleft','noright','nouturn','lanes','left'};cs=collections.Counter()
for name,p,u,seen in sorted(SG.wanted(),key=lambda q:['stop','yield_'].index(q[0]) if q[0] in('stop','yield_') else 5):
    if not contains_xy(inner,*p): continue
    if name=='allway':
        z=[q for q in posts_ if q['n']=='stop' and np.hypot(*(q['q']-p))<14]
        if z: q=min(z,key=lambda q:np.hypot(*(q['q']-p)));shape(TM,q['b']+[0,1.98,0]+q['f3']*.05,q['u'],.46,.15,UV_['allway'],outline('allway'));cs['allway']+=1
        continue
    sn=SG.snap(p,u,WS,12. if name in('stop','yield_') else 16.)
    if sn:
        w,s,k,f,c,a,bb=sn;r=np.array([f[1],-f[0]]);lat=(p-c)@r;mid=(a-bb)/2
        left=name in LEFTOK and lat<mid-.5 and (w['tags'].get('oneway')=='yes' or name in('keepr','circ','obj','chevl','chevr'));q=march(c+(-r*bb if left else r*a),-r if left else r,6.);u=u if u@-f<.5 else (-f if name not in('owr','owl','chevl','chevr') else u)
        if q is None: q=march(p,r,5.)
    else: q=march(p,np.array([-u[1],u[0]]),5.)
    if q is None: away+=1;continue
    wd__,h_,_,lo=SG.F[name];twin=next((z for z in posts_ if np.hypot(*(z['q']-q))<2.6 and z['u']@u>.8),None)
    if twin:
        if any(n==name for n in twin['all']): continue
        y=twin['top']+.05;twin['top']+=h_+.05;twin['all'].append(name);base=twin['b'];f3=twin['f3'];u=twin['u'];tube(ST,base+[0,y-.4,0],base+[0,y+h_,0],.03,.03,5)
    else:
        if any(np.hypot(*(z-q))<1.1 for z in taken): q=q+(r if sn else np.array([-u[1],u[0]]))*1.2
        if contains_xy(noroad,*q): away+=1;continue
        y=lo;g0=float(gz(q)[0]);base=np.array([q[0],g0,-q[1]]);f3=np.array([u[0],0,-u[1]]);tube(ST,base-[0,.2,0],base+[0,lo+h_-.02,0],.03,.03,5);posts_.append(dict(n=name,q=np.asarray(q),u=u,b=base,f3=f3,top=lo+h_,all=[name]));solid.append((*q,g0,.05))
        if name in('stop','yield_'): real.append(np.asarray(q))
    shape(TM,base+[0,y+h_/2,0]+f3*.05,u,wd__,h_,UV_[name],outline(name));cs[name]+=1
print('signs from the street photos',sum(cs.values()),dict(cs),'| no free ground for',away)
# ---- stop signs the photos missed, and street names
done=list(real)
def arm(g,i):
    """directions leaving this junction along a street"""
    o=[]
    for j in(i-1,i+1):
        if 0<=j<len(g): 
            v=np.array(g[j])-np.array(g[i]);k=j
            while np.linalg.norm(v)<9 and 0<=k+(j-i)<len(g): k+=j-i;v=np.array(g[k])-np.array(g[i])
            o.append(v/np.linalg.norm(v))
    return o
for nd,(p,ws) in cn.items():
    p=np.array(p);A_=[(w,v) for w,i in ws for v in arm(w['g'],i)]
    if len(A_)<3 or not contains_xy(inner,*p): continue
    nm={w['name'] for w,_ in A_ if w['name'] in cellN};hs=min(np.hypot(*(p-c)) for c in CEN)<28;top=max(rank.get(w['tags'].get('highway'),2) for w,_ in A_);ring=any(w['tags'].get('junction') for w,_ in A_) or any(np.hypot(p[0]-x,p[1]-y)<40 for x,y in((-228.3,-1018.2),(260.1,-868.5)))
    if not hs and not ring and (top>=3 or len(nm)>1):
        for w,v in A_:
            rk=rank.get(w['tags'].get('highway'),2)
            if (rk<top if top>=3 else False) and w['tags'].get('oneway')!='yes' and 'link' not in w['tags'].get('highway',''):
                f=-v;r=np.array([f[1],-f[0]]);q=spot(p+v*10.5+r*(width(w)/2+.5),r)
                if q is None or any(np.hypot(*(q-z))<16 for z in done): continue
                done.append(q);y=float(gz(q)[0]);b=np.array([q[0],y,-q[1]]);tube(ST,b-[0,.2,0],b+[0,2.84,0],.03,.03,5);shape(TM,b+np.array([-f[0],0,f[1]])*.05+[0,2.48,0],-f,.76,.76,UV_['stop'],outline('stop'));solid.append((*q,y,.05));cnt['stop']+=1
    if len(nm)>1 and not ring and all(np.hypot(*(p-z))>14 for z in [x[0] for x in getattr(arm,'n',[])]):
        arm.n=getattr(arm,'n',[])+[(p,)];a=[v for w,v in A_][0];r=np.array([a[1],-a[0]]);q=spot(p+a*7.5+r*6.,(a+r)/1.414)
        if q is not None:
            y=float(gz(q)[0]);b=np.array([q[0],y,-q[1]]);tube(ST,b-[0,.2,0],b+[0,3.15,0],.03,.03,5);solid.append((*q,y,.05));cnt['names']+=1
            for k,n in enumerate(sorted(nm)[:2]):
                v=next(v for w,v in A_ if w['name']==n);nn=np.array([-v[1],v[0]])
                for sg in(1,-1): plate(NM,b+[0,2.75+.27*k,0]+np.array([nn[0],0,-nn[1]])*sg*.012,nn*sg,.95,.24,cellN[n],NM)
print(cnt)
# ---- the Wabash and the ponds
import river as RV
def ripples(n=512):
    """seamless small waves as a normal map"""
    r=np.random.default_rng(5);f=np.fft.fftfreq(n)*n;kx,ky=np.meshgrid(f,f);k=np.hypot(kx,ky);a=np.exp(1j*r.uniform(0,2*np.pi,(n,n)))*np.where((k>3)&(k<46),np.maximum(k,1)**-1.5,0)*(1+.7*np.cos(np.arctan2(ky,kx)-.6));h=np.real(np.fft.ifft2(a));h/=h.std();gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.9;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.9;v=np.dstack([-gx,-gy,np.ones_like(h)*1.]);v/=np.linalg.norm(v,axis=2)[...,None];return Image.fromarray(((v*.5+.5)*255).clip(0,255).astype('uint8'))
K.texture('water.dds',dds(Image.new('RGBA',(16,16),(70,74,56,225))));K.texture('ripples.dds',dds(ripples()));wm=K.material('water',['water.dds','ripples.dds'],shader='ksPerPixelNM_UVMult',blend=1,depth=1,ksAmbient=.3,ksDiffuse=.1,ksSpecular=2.9,ksSpecularEXP=250.)
WB=Batch(400.);tot=0.
for (g,_),lv in zip(RV.water(),sh['levels']):
    if lv is None or g.is_empty: continue
    far_g=g.buffer(4.5);deep=g.buffer(-1.);prepare(far_g);prepare(deep);b=g.bounds;tot+=g.area
    def tile(x,y,c):
        q=box(x,y,x+c,y+c)
        if not far_g.intersects(q): return
        if c>5 and not deep.contains(q): [tile(x+i*c/2,y+j*c/2,c/2) for i in(0,1) for j in(0,1)];return
        v=np.array([(x,y),(x+c,y),(x+c,y+c),(x,y+c)]);WB.add(wm,np.column_stack([v[:,0],np.full(4,lv),-v[:,1]]),np.tile([0,1.,0],(4,1)),v/160.,[[0,1,2],[0,2,3]])
    c0=80. if g.area>1e5 else 20.
    for x in np.arange(b[0]-5,b[2]+5,c0):
        for y in np.arange(b[1]-5,b[3]+5,c0): tile(x,y,c0)
nw=WB.write(K,'water',shadow=False);print('water',round(tot),'m2 in',nw,'triangles')
# bridges over the river, as a backdrop
CT=mat('bridgeconc',TX.flat((178,172,160),.05));AS=mat('bridgeroad',TX.flat((96,96,98),.05));top_=np.load('data/canopy.npz')['top']-Z0;Rv=RV.water()[0][0];nbr=0
WAYS={x['id']:x for x in E if x['type']=='way'}
for i,hw,kind in((74495138,5.6,'road'),(74495140,5.6,'road'),(74495142,2.6,'rail'),(74495157,2.6,'walk'),(74497417,5.6,'road'),(74516876,5.6,'road')):
    if i not in WAYS: continue
    l=LineString(ll([(p['lat'],p['lon']) for p in WAYS[i]['geometry']]));l=l.difference(area.buffer(1.));l=max(getattr(l,'geoms',[l]),key=lambda q:q.length)
    if i==74495142: l=LineString([l.coords[0],*[(472,-1068),(505,-1085),(600,-1135)]])
    if l.length<40: continue
    s=np.linspace(0,l.length,max(3,int(l.length/12)));c=np.array([l.interpolate(v).coords[0] for v in s]);hh=[]
    for x,y in c:
        a,b=int((x-X0)*2),int((y-Y0)*2);q=top_[max(b-2,0):b+3,max(a-2,0):a+3] if 2<a<top_.shape[1]-3 and 2<b<top_.shape[0]-3 else np.array([np.nan]);hh.append(np.nanmedian(q) if np.isfinite(q).sum()>5 else np.nan)
    hh=np.array(hh);ok=np.isfinite(hh);ok&=hh>RV.LEVEL+4
    if ok.sum()<2:                                                            # the scan stops short of this one: level deck at the height of its west end
        o_=LineString(ll([(p['lat'],p['lon']) for p in WAYS[i]['geometry']]));qq=[o_.interpolate(v).coords[0] for v in np.linspace(0,o_.length,80)];zz=[top_[int((y-Y0)*2),int((x-X0)*2)] for x,y in qq if X0<x<X1-1 and Y0<y<Y1-1];zz=np.array([v for v in zz if np.isfinite(v) and v>RV.LEVEL+4]);hh[:]=float(np.median(zz)) if len(zz)>2 else RV.LEVEL+8.5;ok[:]=True
    print('  bridge',i,round(l.length),'m long, deck',round(float(np.median(hh[ok])),1),'m');m=np.median(hh[ok]);ok&=np.abs(hh-m)<3;h=np.interp(s,s[ok],hh[ok]);h=GF(h,1.5,mode='nearest');d=np.gradient(c,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];nn=np.column_stack([-d[:,1],d[:,0]]);A=c+nn*hw;C_=c-nn*hw;nbr+=1;P3=lambda q,z:[q[0],z,-q[1]]
    def quad(m,V):
        V=np.array(V,float);n_=np.cross(V[1]-V[0],V[2]-V[0]);n_/=np.linalg.norm(n_)+1e-9;B.add(m,np.vstack([V,V]),np.vstack([np.tile(n_,(4,1)),np.tile(-n_,(4,1))]),np.tile([[0,0],[2,0],[2,1],[0,1]],(2,1)),[[0,1,2],[0,2,3],[4,6,5],[4,7,6]])
    for k in range(len(s)-1):
        quad(AS if kind=='road' else CT,[P3(C_[k],h[k]),P3(C_[k+1],h[k+1]),P3(A[k+1],h[k+1]),P3(A[k],h[k])]);quad(CT,[P3(C_[k],h[k]-1.6),P3(C_[k+1],h[k+1]-1.6),P3(A[k+1],h[k+1]-1.6),P3(A[k],h[k]-1.6)])
        for S_ in(A,C_): quad(CT,[P3(S_[k],h[k]-1.6),P3(S_[k+1],h[k+1]-1.6),P3(S_[k+1],h[k+1]+(.85 if kind=='road' else .1)),P3(S_[k],h[k]+(.85 if kind=='road' else .1))])
        if kind=='walk':
            for S_ in(A,C_): tube(BK,P3(S_[k],h[k]+1.2),P3(S_[k+1],h[k+1]+1.2),.04,.04,4);tube(BK,P3(S_[k],h[k]),P3(S_[k],h[k]+1.2),.04,.04,4);tube(BK,P3(S_[k],h[k]+.65),P3(S_[k+1],h[k+1]+.65),.025,.025,4)
    for v in np.arange(18,l.length-8,36):
        p=np.array(l.interpolate(v).coords[0]);z=float(np.interp(v,s,h));k=int(np.argmin(np.abs(s-v)))
        if not Rv.buffer(12).contains(Point(*p)): continue
        y0=RV.LEVEL-3.;boxy(CT,[p[0],(y0+z-1.6)/2,-p[1]],d[k],.8,hw*.85,(z-1.6-y0)/2)
print('river bridges',nbr)
# ---- background: ground, buildings and woods outside the drivable area
n=2048;size=max(X1-X0,Y1-Y0);pic=GF(rng.normal(size=(n,n)),9)+.5*GF(rng.normal(size=(n,n)),2);pic=pic/pic.std();pic=Image.fromarray(np.clip(np.array([104,101,72])+pic[...,None]*np.array([9,9,7]),0,255).astype('uint8'))
for a in range(0,int(np.ceil((X1-X0)/200))):
    for b_ in range(0,11):
        x,y=X0+a*200.,Y0+b_*200.
        if x<X1 and y<Y1: im,g_=GR.ground(x-4,y-4);k=n/size;im=im.crop((im.width*4//208,im.height*4//208,im.width*204//208,im.height*204//208)).resize((int(200*k)+1,)*2,Image.BOX);q_=int((X1-x)*k);im=im.crop((0,0,min(im.width,q_),im.height)) if q_<im.width else im;pic.paste(im,(int((x-X0)*k),int((Y1-y-200)*k)))
BG=mat('background',pic,.40,.38);BF=mat('farland',TX.flat((82,98,58),.06),.40,.38);hole=area.buffer(-1.);prepare(hole);st=10.;xs=np.arange(X0,RV.XE+1,st);ys=np.arange(Y0,Y1+1,st);ZZ=gz(np.column_stack([a.ravel() for a in np.meshgrid(xs,ys)])).reshape(len(ys),len(xs));near_=contains_xy(area,*[a.ravel() for a in np.meshgrid(xs,ys)]).reshape(ZZ.shape);ZZ=ZZ-np.where(near_,.6,.05);q=[]
for j in range(len(ys)-1):
    for i in range(len(xs)-1):
        c=[(xs[i],ys[j]),(xs[i+1],ys[j]),(xs[i+1],ys[j+1]),(xs[i],ys[j+1])]
        if all(contains_xy(hole,*z) for z in c): continue
        V=np.array([[c[0][0],ZZ[j,i],-c[0][1]],[c[1][0],ZZ[j,i+1],-c[1][1]],[c[2][0],ZZ[j+1,i+1],-c[2][1]],[c[3][0],ZZ[j+1,i],-c[3][1]]]);nn=np.cross(V[1]-V[0],V[2]-V[0]);nn/=np.linalg.norm(nn);T=[[0,1,2],[0,2,3]] if nn[1]>0 else [[0,2,1],[0,3,2]];B.add(BG,V,np.tile(nn*np.sign(nn[1]),(4,1)),[[(z[0]-X0)/size,(Y1-z[1])/size] for z in c],T)
R_=[0,300,900,2600];ring=[(x,Y0) for x in xs]+[(RV.XE,y) for y in ys[1:]]+[(x,Y1) for x in xs[::-1][1:]]+[(X0,y) for y in ys[::-1][1:]];ring=np.array(ring);cc=np.array([(X0+RV.XE)/2,(Y0+Y1)/2]);dr=ring-cc;dr/=np.linalg.norm(dr,axis=1)[:,None];z0=gz(np.clip(ring,[X0+1,Y0+1],[RV.XE-1,Y1-1]))-.05;zm=GF(z0,12,mode='wrap')
for a in range(3):
    P0,P1=ring+dr*R_[a],ring+dr*R_[a+1];h0=z0 if a==0 else zm;h1=zm
    for i in range(0,len(ring)-1,1 if a==0 else 4):
        j=min(i+(1 if a==0 else 4),len(ring)-1);V=np.array([[P0[i][0],h0[i],-P0[i][1]],[P0[j][0],h0[j],-P0[j][1]],[P1[j][0],h1[j],-P1[j][1]],[P1[i][0],h1[i],-P1[i][1]]]);nn=np.cross(V[1]-V[0],V[2]-V[0])
        if np.linalg.norm(nn)<1e-6: continue
        B.add(BF,V,np.tile([0,1.,0],(4,1)),V[:,[0,2]]/40.,[[0,1,2],[0,2,3]] if nn[1]>0 else [[0,2,1],[0,3,2]])
top=np.load('data/canopy.npz')['top']-Z0;far_=[mat('bg_'+k,TX.flat(c,.05)) for k,c in(('brick',(128,86,70)),('tan',(176,160,134)),('grey',(160,160,156)))];RF=mat('bg_roof',TX.flat((118,116,112),.05));nb=0
for x in E:
    if 'building' not in x.get('tags',{}) or x['type']!='way' or len(x['geometry'])<4: continue
    g=Polygon(ll([(p['lat'],p['lon']) for p in x['geometry']])).buffer(0)
    if g.geom_type!='Polygon' or g.area<45 or area.buffer(18).contains(g.centroid) or not box(X0+3,Y0+3,X1-3,Y1-3).contains(g): continue
    g=g.simplify(.8);c=np.array(g.exterior.coords);b=g.bounds;i0,i1,j0,j1=int((b[0]-X0)*2),int((b[2]-X0)*2)+1,int((b[1]-Y0)*2),int((b[3]-Y0)*2)+1;s=top[j0:j1,i0:i1];y0=float(gz(c).min());yy,xx=np.mgrid[j0:j1,i0:i1];s=s[contains_xy(g,X0+xx.ravel()*.5+.25,Y0+yy.ravel()*.5+.25).reshape(xx.shape)[:s.shape[0],:s.shape[1]]] if s.size else s;h=float(np.nanmedian(s))-y0 if np.isfinite(s).any() else 5.;h=float(np.clip(h,3,45));m=far_[0 if g.area>420 else int(rng.integers(0,3))];nb+=1
    for a,b_ in zip(c[:-1],c[1:]):
        V=np.array([[a[0],y0-.5,-a[1]],[b_[0],y0-.5,-b_[1]],[b_[0],y0+h,-b_[1]],[a[0],y0+h,-a[1]]]);nn=np.cross(V[1]-V[0],V[2]-V[0]);l=np.linalg.norm(nn)
        if l<1e-6: continue
        nn/=l;mid=(a+b_)/2+np.array([nn[0],-nn[2]])*.3;T=[[0,1,2],[0,2,3]]
        if contains_xy(g,*mid): nn=-nn;T=[[0,2,1],[0,3,2]]
        B.add(m,V,np.tile(nn,(4,1)),np.column_stack([[0,l/6,l/6,0],V[:,1]/6]),T)
    from shapely.ops import triangulate
    for z in triangulate(g):
        if g.contains(z.representative_point()): v=np.array(z.exterior.coords[:3]);V=np.column_stack([v[:,0],np.full(3,y0+h),-v[:,1]]);B.add(RF,V,np.tile([0,1.,0],(3,1)),v/8.,[[0,1,2]] if np.cross(V[1]-V[0],V[2]-V[0])[1]>0 else [[0,2,1]])
if X0<-2000: import substation;print('substation',substation.build(tube,boxy,wire,mat,TX,gz,B,ST,solid))
print('background buildings',nb);n=B.write(K,'prop');K.save(f'{OUT}/props.kn5','props');print('props.kn5',os.path.getsize(f'{OUT}/props.kn5')>>20,'MB',n,'triangles',len(K.nodes),'meshes');pickle.dump(solid,open('data/posts.pkl','wb'));CW.keep('lights',[(BH,'light',{})],{i:(m[0],m[1][0],dict(shader=m[2],at=m[4],**m[6])) for i,m in enumerate(K.mat)},SH)
