"""Step 13: one menu entry per way to drive. All share west_lafayette.kn5; each adds a small file with its own spawns, timing gates and start line."""
from common import *
import sys,pickle;sys.path.insert(0,'scripts')
from gl import Surf
from kn5write import KN5,Batch,dds
from PIL import Image,ImageDraw,ImageFont
from shapely.geometry import LineString,Point,Polygon
from shapely import prepare,contains_xy
NAME='west_lafayette';SRC=f'build/{NAME}';OUT=os.environ.get('OUT',f'build/final/{NAME}');S=Surf(np.load('data/surface.npy'));sh=pickle.load(open('data/shapes.pkl','rb'));road,area=sh['road'],sh['area'];prepare(road);up=[0,1.,0]
y=lambda p:float(S([p])[0])
def put(K,n,p,f,h=.1): K.dummy(n,(p[0],y(p)+h,-p[1]),(f[0],-f[1]))
class Lap:
    """a closed or open route given as points; s = distance from its start"""
    def __init__(q,pts): q.l=LineString(pts);q.L=q.l.length
    def at(q,s):
        s=s%q.L;a,b=[np.array(q.l.interpolate(v).coords[0]) for v in(max(s-2,0),min(s+2,q.L))];f=(b-a)/np.linalg.norm(b-a);return np.array(q.l.interpolate(s).coords[0]),f,np.array([f[1],-f[0]])
    def edge(q,s,side):
        """distance from the route to the curb, to the right (+1) or left (-1)"""
        p,f,r=q.at(s)
        for d in np.arange(0,30,.1):
            if not contains_xy(road,*(p+r*side*d)): return d
        return 30.
def gate(K,lap,s,i,left=None,far=None):
    """timing line i across the street, curb to curb (or only `left` metres to the left of the route)"""
    p,f,r=lap.at(s);a,b=lap.edge(s,1)+.8,(lap.edge(s,-1)+.8 if left is None else left);L_=p-r*(b if far is None else far);put(K,f'AC_TIME_{i}_L',L_,f,.5) if np.isfinite(y(L_)) else K.dummy(f'AC_TIME_{i}_L',(*L_[:1],y(p)+.5,-L_[1]),(f[0],-f[1]))
    q=p+r*a;h=y(q) if np.isfinite(y(q)) else y(p);K.dummy(f'AC_TIME_{i}_R',(q[0],h+.5,-q[1]),(f[0],-f[1]));return p-r*b,q,f
def checker():
    im=Image.new('RGB',(128,128),(238,238,234));d=ImageDraw.Draw(im);[d.rectangle((x*32,z*32,x*32+31,z*32+31),fill=(26,26,28)) for x in range(4) for z in range(4) if (x+z)%2];return im
def board(txt,bg=(24,26,30)):
    im=Image.new('RGB',(1024,192),bg);d=ImageDraw.Draw(im);[d.rectangle((x*24,z*24+(144 if z>1 else 0),x*24+23,z*24+23+(144 if z>1 else 0)),fill=(240,240,236) if (x+z)%2 else (20,20,22)) for x in range(43) for z in(0,1)] ;[d.rectangle((x*24,144+z*24,x*24+23,167+z*24),fill=(240,240,236) if (x+z)%2 else (20,20,22)) for x in range(43) for z in(0,1)];d.text((512,96),txt,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',78),fill=(255,255,255),anchor='mm');return im
def startline(K,a,b,f,txt):
    """painted chequered line from curb to curb, and a banner over it"""
    K.texture('lap_checker.dds',dds(checker()));K.texture('lap_banner.dds',dds(board(txt)));K.texture('lap_gantry.dds',dds(Image.new('RGB',(8,8),(60,62,66))));mc,mb,mg=K.material('checker','lap_checker.dds'),K.material('banner','lap_banner.dds',ksAmbient=.5),K.material('gantry','lap_gantry.dds');B=Batch()
    u=(b-a)/np.linalg.norm(b-a);w=np.linalg.norm(b-a);n=int(w/.5)
    for i in range(n):                                                            # follows the crown of the road
        for j in range(3):
            q=[a+u*(w*(i+k)/n)+f*(.5*(j+m)-.75) for k,m in((0,0),(1,0),(1,1),(0,1))]
            if not all(contains_xy(road,*v) for v in q): continue
            V=np.array([[v[0],y(v)+.012,-v[1]] for v in q]);T=[[0,1,2],[0,2,3]] if np.cross(V[1]-V[0],V[2]-V[0])[1]>0 else [[0,2,1],[0,3,2]];B.add(mc,V,np.tile(up,(4,1)),[[(i+k)/4,(j+m)/4] for k,m in((0,0),(1,0),(1,1),(0,1))],T)
    def box_(m,c,hx,hy,hz,uv=None):
        F=np.array([f[0],0,-f[1]]);R=np.array([u[0],0,-u[1]]);U=np.array(up)
        for nn,p_,q_,h,hp,hq in((F,R,U,hz,hx,hy),(-F,R,U,hz,hx,hy),(R,F,U,hx,hz,hy),(-R,F,U,hx,hz,hy),(U,R,F,hy,hx,hz),(-U,R,F,hy,hx,hz)):
            V=np.array([c+nn*h-p_*hp-q_*hq,c+nn*h+p_*hp-q_*hq,c+nn*h+p_*hp+q_*hq,c+nn*h-p_*hp+q_*hq]);T=[[0,1,2],[0,2,3]] if np.cross(V[1]-V[0],V[2]-V[0])@nn>0 else [[0,2,1],[0,3,2]];face=abs(nn@F)>.5;uv_=[[0,1],[1,1],[1,0],[0,0]] if nn@F<0 else [[1,1],[0,1],[0,0],[1,0]];B.add(m if face else mg,V,np.tile(nn,(4,1)),uv_,T)
    a2,b2=a-u*.9,b+u*.9;ya,yb=[y(v) if np.isfinite(y(v)) else y((a+b)/2) for v in(a2,b2)];top=max(ya,yb)+7.4
    for v,h in((a2,ya),(b2,yb)): box_(mg,np.array([v[0],(h-.3+top)/2,-v[1]]),.14,(top-h+.3)/2,.14)
    c=(a2+b2)/2;box_(mb,np.array([c[0],top-.75,-c[1]]),np.linalg.norm(b2-a2)/2,.75,.12);B.write(K,'start');return a2,b2
def solid(K,pts):
    """unseen one-sided walls round the banner posts"""
    K.texture('lap_gantry.dds',dds(Image.new('RGB',(8,8),(60,62,66))));m=K.material('solid','lap_gantry.dds')
    for i,p in enumerate(pts):
        k=np.array([(p[0]+.2*math.cos(t),p[1]+.2*math.sin(t)) for t in np.linspace(0,2*np.pi,7)]);h=y(p) if np.isfinite(y(p)) else 0.;V=[];N=[];T=[]
        for a,b in zip(k[:-1],k[1:]):
            o=len(V);V+=[[a[0],h-.3,-a[1]],[b[0],h-.3,-b[1]],[b[0],h+2.5,-b[1]],[a[0],h+2.5,-a[1]]];n_=np.cross(np.subtract(V[o+1],V[o]),np.subtract(V[o+2],V[o]));N+=[n_/np.linalg.norm(n_)]*4;T+=[[o,o+1,o+2],[o,o+2,o+3]]
        K.mesh(f'1WALL_post{i}',V,N,np.zeros((len(V),2)),T,m,visible=False,shadow=False)
def concrete():
    """four wall panels of 2 m side by side: grey, joints between them, darker towards the ground"""
    g=np.random.default_rng(4);im=np.full((128,512,3),168.);im*=np.repeat(g.uniform(.95,1.04,4),128)[None,:,None];im+=g.normal(0,3.2,(128,512))[...,None];s=np.repeat(g.normal(0,1,(1,128)),4,1);s=np.convolve(s[0],np.ones(9)/9,'same')*9;im+=(s[None,:]*np.linspace(.2,1,128)[:,None])[...,None]
    im*=np.interp(np.arange(128),[0,10,14,90,127],[1.1,1.1,1.,.97,.74])[:,None,None];im[...,2]*=.975
    for x in range(0,512,128): im[:,x:x+3]*=.55;im[:,x+3:x+5]*=1.08
    return Image.fromarray(np.clip(im,0,255).astype('u1'))
def barrier(K,L):
    '''blocks of 2 m, solid from both sides. L: (line, red): red and white where red is set (one value, or one per metre), plain concrete elsewhere'''
    im=Image.new('RGB',(64,32),(206,40,36));ImageDraw.Draw(im).rectangle((32,0,63,31),fill=(236,236,232));K.texture('lap_blocks.dds',dds(im));K.texture('lap_concrete.dds',dds(concrete()));mr,mc=K.material('blocks','lap_blocks.dds'),K.material('concrete','lap_concrete.dds');B=Batch();solid_=[];tot=[0,0]
    for l,red in L:
        n=max(1,int(round(l.length/2.)));at=np.linspace(0,l.length,n+1);c=[np.array(l.interpolate(v).coords[0]) for v in at];H=[y(v) for v in c]
        for i,(a,b) in enumerate(zip(c[:-1],c[1:])):
            R_=red if isinstance(red,bool) else bool(red[min(int((at[i]+at[i+1])/2),len(red)-1)]);m=mr if R_ else mc;u0,u1=(0,1) if R_ else ((i%4)/4,(i%4+1)/4);tot[R_]+=at[i+1]-at[i]
            u=(b-a)/np.linalg.norm(b-a);w=np.array([-u[1],u[0]])*.3;ha,hb=H[i],H[i+1];ha=hb if np.isnan(ha) else ha;hb=ha if np.isnan(hb) else hb
            if np.isnan(ha): print('   no ground under the wall at',np.round(a));continue
            for p_,q_,s_ in((a-w,b-w,-1),(b+w,a+w,1)):
                h1,h2=(ha,hb) if s_<0 else (hb,ha);V=np.array([[p_[0],h1-.3,-p_[1]],[q_[0],h2-.3,-q_[1]],[q_[0],h2+1.,-q_[1]],[p_[0],h1+1.,-p_[1]]]);nn=np.cross(V[1]-V[0],V[2]-V[0]);nn/=np.linalg.norm(nn);B.add(m,V,np.tile(nn,(4,1)),[[u0,1],[u1,1],[u1,0],[u0,0]],[[0,1,2],[0,2,3]]);S2=V.copy();S2[2:,1]+=.4;solid_.append((S2,nn))
            V=np.array([[(a-w)[0],ha+1,-(a-w)[1]],[(b-w)[0],hb+1,-(b-w)[1]],[(b+w)[0],hb+1,-(b+w)[1]],[(a+w)[0],ha+1,-(a+w)[1]]]);nn=np.cross(V[1]-V[0],V[2]-V[0]);v1=1 if R_ else .1;B.add(m,V,np.tile(up,(4,1)),[[u0,v1],[u1,v1],[u1,0],[u0,0]],[[0,1,2],[0,2,3]] if nn[1]>0 else [[0,2,1],[0,3,2]])
        if np.allclose(c[0],c[-1]): continue
        for e,o in((c[0],c[0]-c[min(1,n)]),(c[-1],c[-1]-c[max(n-1,0)])):       # close the ends
            o=o/np.linalg.norm(o);w=np.array([-o[1],o[0]])*.3;h=y(e)
            if np.isfinite(h): V=np.array([[(e-w)[0],h-.3,-(e-w)[1]],[(e+w)[0],h-.3,-(e+w)[1]],[(e+w)[0],h+1,-(e+w)[1]],[(e-w)[0],h+1,-(e-w)[1]]]);nn=np.cross(V[1]-V[0],V[2]-V[0]);T=[[0,1,2],[0,2,3]] if nn@np.array([o[0],0,-o[1]])>0 else [[0,2,1],[0,3,2]];nn=nn/np.linalg.norm(nn)*(1 if T[0][1]==1 else -1);B.add(m,V,np.tile(nn,(4,1)),[[0,1],[.25,1],[.25,0],[0,0]],T)
    B.write(K,'block')
    for i in range(0,len(solid_),5000):
        q=solid_[i:i+5000];V=np.vstack([v for v,_ in q]);N=np.vstack([np.tile(n_,(4,1)) for _,n_ in q]);K.mesh(f'1WALL_block{i}',V,N,np.zeros((len(V),2)),[[4*j+k for k in t] for j in range(len(q)) for t in((0,1,2),(0,2,3))],mr,visible=False,shadow=False)
    return tot
def box(B,face,side,c,F,R_,hx,hy,hz):
    """upright box; `face` shows on the front (read by someone travelling along F) and back"""
    F,R_=np.array([F[0],0,-F[1]]),np.array([R_[0],0,-R_[1]]);U=np.array(up)
    for nn,p_,q_,h,hp,hq in((F,R_,U,hz,hx,hy),(-F,R_,U,hz,hx,hy),(R_,F,U,hx,hz,hy),(-R_,F,U,hx,hz,hy),(U,R_,F,hy,hx,hz),(-U,R_,F,hy,hx,hz)):
        V=np.array([c+nn*h-p_*hp-q_*hq,c+nn*h+p_*hp-q_*hq,c+nn*h+p_*hp+q_*hq,c+nn*h-p_*hp+q_*hq]);T=[[0,1,2],[0,2,3]] if np.cross(V[1]-V[0],V[2]-V[0])@nn>0 else [[0,2,1],[0,3,2]];B.add(face if nn@F<-.5 else side,V,np.tile(nn,(4,1)),[[0,1],[1,1],[1,0],[0,0]],T)
LANE={0:[(203,0),(212,-1),(220,9),(224,28),(229,44),(233,58),(238,70),(239,79),(240,86),(226,86),(214,48)]}   # turn lanes that belong to the room in front of a corner: turn 1's right-turn lane
RUNOFF=3.0;ROOM={6:2.}                                                           # turn 7 backs onto the narrow River Road median, with the other half of the lap behind it
# RUNOFF: metres from the curb to a corner barrier, room to run a little wide; ROOM: the same for single turns
def corner_lines(lap,S0,prof,CO):
    """barrier lines round the outside of every turn, RUNOFF m behind the lap's own curbs and straight across side streets"""
    from shapely.ops import unary_union,substring
    s,P_,*_=prof;n=len(s);LL,RR=[np.array([min(lap.edge(S0+v,k),16.) for v in s]) for k in(-1,1)];busy=np.zeros(n,bool)
    for q in CO: busy[[i%n for i in range(q['start']-6,q['end']+7)]]=True
    def calm(W):                                                                  # width away from junction mouths
        o=np.empty(n)
        for i in range(n):
            j=[(i+k)%n for k in range(-28,29)];j=[a for a in j if not busy[a]] or j;o[i]=np.percentile(W[j],35)
        return o
    A,B_=calm(LL),calm(RR);WX={};f=np.roll(P_,-1,0)-np.roll(P_,1,0);f/=np.linalg.norm(f,axis=1)[:,None];r=np.column_stack([f[:,1],-f[:,0]]);Z=[]
    for i in range(n):
        j=(i+1)%n;q=Polygon([P_[i]-r[i]*A[i]-f[i]*.3,P_[i]+r[i]*B_[i]-f[i]*.3,P_[j]+r[j]*B_[j]+f[j]*.3,P_[j]-r[j]*A[j]+f[j]*.3]);Z.append(q if q.is_valid else q.buffer(0))
    for q in CO:
        if not(q['end']-q['start']<42 and 35<abs(q['turn'])<100): continue        # a street corner: fill its outer point
        a,b=q['start']%n,q['end']%n;a,b=(a-4)%n,(b+4)%n;k=1 if q['turn']>0 else -1;W=B_ if k>0 else A;u0,u1=P_[a]+r[a]*k*W[a],P_[b]+r[b]*k*W[b];t=np.linalg.solve(np.column_stack([f[a],-f[b]]),u1-u0);X=u0+f[a]*t[0]
        if t[0]>0 and t[1]<0: Z.append(Polygon([P_[a],u0,X,u1,P_[b]]).buffer(0))
    for q,z in zip([q for q in CO if q['end']-q['start']<42 and 35<abs(q['turn'])<100],Z[n:]): WX[id(q)]=z
    for i,p in LANE.items(): e=road.intersection(Polygon(p));Z.append(e);WX[id(CO[i])]=unary_union([WX.get(id(CO[i]),Polygon()),e])
    free=unary_union(Z).buffer(.6).buffer(-.6);ho=pickle.load(open('data/houses.pkl','rb'))['polys'];hp=unary_union([h if hasattr(h,'geom_type') else Polygon(h) for h in ho]).buffer(.5);out=[]
    ob=[(x,y_,r_) for x,y_,_,r_ in pickle.load(open('data/posts.pkl','rb')) if r_>.155]+[(c[0],c[1],.5) for c in json.load(open('data/columns.json'))];OBS=unary_union([Point(x,y_).buffer(r_+.5) for x,y_,r_ in ob])
    for iq,q in enumerate(CO):
        a,b=q['start']-14,q['end']+26;k=1 if q['turn']>0 else -1;side=-1 if k>0 else 1;c=LineString([P_[i%n] for i in range(a,b)]).simplify(.2);w=max((B_ if k>0 else A)[[i%n for i in range(a,b)]])+11
        z=c.buffer(side*w,single_sided=True,join_style='mitre',mitre_limit=3.).buffer(.01);own=unary_union([Z[i%n] for i in range(a-30,b+30)]+([WX[id(q)]] if id(q) in WX else [])).buffer(2).buffer(-2);oth=free.difference(own.buffer(.3)).buffer(-.2);wide=own.buffer(ROOM.get(iq,RUNOFF),join_style='mitre',mitre_limit=2.).difference(oth.buffer(1.1)).difference(OBS);wide=wide.buffer(2.5).buffer(-2.5).difference(OBS).buffer(-2.5).buffer(2.5);ring=unary_union([wide,own.buffer(1.,join_style='mitre',mitre_limit=2.)]).buffer(1.5).buffer(-1.5).simplify(.35).boundary;x=ring.intersection(z).intersection(area).difference(hp).difference(free.buffer(.9));from shapely.ops import linemerge
        x=linemerge(x) if x.geom_type=='MultiLineString' else x;g=[g for g in getattr(x,'geoms',[x]) if g.geom_type=='LineString' and g.length>4];out.append(g)
    return out,free
CHEV=Image.new('RGB',(512,96),(236,236,232));_d=ImageDraw.Draw(CHEV);[_d.polygon([(x+62,4),(x+102,4),(x+46,48),(x+102,92),(x+62,92),(x+6,48)],fill=(206,30,30)) for x in range(0,512,102)]
def number(t):
    im=Image.new('RGB',(256,192),(240,240,236));d=ImageDraw.Draw(im);d.rectangle((0,0,255,191),outline=(20,20,22),width=10);d.text((128,98),str(t),font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',118),fill=(16,16,18),anchor='mm');return im
def boards(K,lap,S0,CO,CB,free,ALL,at={}):
    """arrow boards at the corners and 150 / 100 / 50 m boards before the hard stops. Boards are scenery: a car passes through them"""
    B=Batch();K.texture('lap_grey.dds',dds(Image.new('RGB',(8,8),(92,94,98))));mg=K.material('grey','lap_grey.dds');mt={}
    def tex(n_,im): 
        if n_ not in mt: K.texture('lap_'+n_+'.dds',dds(im));mt[n_]=K.material(n_,'lap_'+n_+'.dds',ksAmbient=.5)
        return mt[n_]
    placed=[]
    for i,(q,g) in enumerate(zip(CO,CB)):
        left=q['turn']>0;hit=[]
        for back,G_,far in[(b_,g,75) for b_ in(6,0,-6,-12,-18,14,-24)]+[(b_,ALL,130) for b_ in(6,14,30)]:
            p,f,r=lap.at(S0+q['start']-back)
            for l in G_:
                x=LineString([p,p+f*far]).intersection(l)
                if not x.is_empty: hit.append(np.array(min(getattr(x,'geoms',[x]),key=lambda v:v.distance(Point(*p))).coords[0]))
            if hit: break
        else: print(f'   turn {i+1}: no place for an arrow board')
        if i in at: p,f,r=lap.at(S0+q['start']-14);hit=[np.array(at[i][0])]
        if hit:
            h=min(hit,key=lambda v:np.hypot(*(v-p)));c=h+f*.45;o_=r*(1 if left else -1);t_,hw=next(((t,w_) for w_ in(3.2,2.) for t in np.arange(0,9,.25) if LineString([c+o_*t-r*(w_+.1),c+o_*t+r*(w_+.1)]).buffer(.15).disjoint(free)),next(((0.,w_) for w_ in(2.,1.5) if LineString([c-r*w_,c+r*w_]).disjoint(free.buffer(-1.6))),(None,0)))
            if i in at: t_,hw=0.,at[i][1]
            if t_ is None: print(f'   turn {i+1}: arrow board would reach over the road, left out');continue
            c=c+o_*t_;z=y(h) if np.isfinite(y(h)) else y(p);box(B,tex('arrow_l' if left else 'arrow_r',CHEV if left else CHEV.transpose(Image.FLIP_LEFT_RIGHT)),mg,np.array([c[0],z+1.6,-c[1]]),f,r,hw,.6,.05);print(f'   turn {i+1}: arrow board at',np.round(c),'shown from',round(float(np.hypot(*(c-p)))),'m')
            for k in(-hw*.8,hw*.8): b=c+r*k;box(B,mg,mg,np.array([b[0],z+.5,-b[1]]),f,r,.05,.6,.04)
        if q['fast']-q['slow']<70: continue
        for m in(150,100,50):
            if m>q['brake']+35: continue
            p,f,r=lap.at(S0+q['start']-m);ok=None
            for k in sorted((1,-1),key=lambda k:lap.edge(S0+q['start']-m,k)-2*k):       # the nearer curb, the right one if they are alike
                e=lap.edge(S0+q['start']-m,k)
                for o in(1.5,1.8,2.2,2.8,3.6,4.5):                                 # behind the wall, looking over it
                    c=p+r*k*(e+o)
                    if e<16 and np.isfinite(y(c)) and not road.intersects(Point(*c).buffer(.75)) and not HP.intersects(Point(*c).buffer(.9)) and min(l.distance(Point(*c)) for l in ALL)>.5 and any(LineString([p,c]).intersects(l) for l in ALL) and not LineString([p,c]).intersects(ALL[-1]): ok=c;break
                if ok is not None: break
            if ok is None:
                w_=[(k_,float(S([p+r*k_*(lap.edge(S0+q['start']-m,k_)+.6)])[0])-y(p)) for k_ in(1,-1)];k_,up_=max(w_,key=lambda v:v[1])
                if up_>2.8:                                                        # between the retaining walls of the sunken lane: hung on the wall, above the cars
                    ok=p+r*k_*(lap.edge(S0+q['start']-m,k_)-.42);box(B,tex(f'brake{m}',number(m)),mg,np.array([ok[0],y(p)+2.75,-ok[1]]),f,r,.7,.52,.03);placed.append((i+1,m,ok,'wall, '+('right' if k_>0 else 'left'),float(Point(*ok).distance(lap.l))));continue
                print(f'   no clear spot for the {m} m board of turn {i+1}');continue
            z=max(y(ok),y(p)-.2);box(B,tex(f'brake{m}',number(m)),mg,np.array([ok[0],z+1.55,-ok[1]]),f,r,.7,.52,.03);box(B,mg,mg,np.array([ok[0],z+.5,-ok[1]]),f,r,.05,.6,.03);placed.append((i+1,m,ok,'right' if k>0 else 'left',float(Point(*ok).distance(lap.l))))
    B.write(K,'board');return placed
import shutil
mp=dict(l.split('=') for l in open(f'{SRC}/data/map.ini').read().split('\n') if '=' in l);ox,oz,sc=float(mp['X_OFFSET']),float(mp['Z_OFFSET']),float(mp['SCALE_FACTOR'])
def menu(lay,name,desc,length,run,pts,tags,pitboxes=4):
    """folder, map and menu texts for one layout"""
    for d in(f'{OUT}/{lay}/data',f'{OUT}/{lay}/ai',f'{OUT}/ui/{lay}'): os.makedirs(d,exist_ok=True)
    for f in('surfaces.ini','lighting.ini','map.ini'): shutil.copy(f'{SRC}/data/{f}',f'{OUT}/{lay}/data/{f}')
    base=Image.open(f'{SRC}/map.png').convert('RGBA');f=lambda k:[((x+ox)/sc*k,(oz-z)/sc*k) for x,z in pts]
    def pic(col,dim,bg,wd):
        a=np.asarray(base.resize((base.width*2,base.height*2))).astype(float);al=a[...,3:]/255*dim;im=Image.fromarray(np.dstack([np.full(a.shape[:2]+(3,),255.),al*255]).astype('uint8'),'RGBA')
        if pts is not None: ImageDraw.Draw(im).line(f(2)+f(2)[:1],fill=col,width=wd,joint='curve')
        o=Image.new('RGBA',im.size,bg);o.alpha_composite(im);return o
    m=pic((255,255,255,255),.28 if pts is not None else 1.,(0,0,0,0),9);m.resize(base.size,Image.LANCZOS).save(f'{OUT}/{lay}/map.png')
    for fn,bg,col in(('outline.png',(0,0,0,0),(255,255,255,255)),('preview.png',(24,30,36,255),(90,230,90,255))):
        q=pic(col,.30 if pts is not None else .9,bg,13)
        if pts is not None: a=np.array(f(2));q=q.crop((int(a[:,0].min()-60),int(a[:,1].min()-60),int(a[:,0].max()+60),int(a[:,1].max()+60)))
        q.thumbnail((355,200),Image.LANCZOS);c=Image.new('RGBA',(355,200),bg);c.alpha_composite(q,((355-q.width)//2,(200-q.height)//2));(c.convert('RGB') if fn[0]=='p' else c).save(f'{OUT}/ui/{lay}/{fn}')
    json.dump(dict(name=name,description=desc+' Map data (c) OpenStreetMap contributors (ODbL). Heights: USGS 3DEP, 2018. Aerial photo: State of Indiana, 2023 (CC0). Sign positions: Mapillary (CC BY-SA 4.0).',tags=tags,geotags=['40.4275','-86.9035'],country='USA',city='West Lafayette',length=str(round(length)),width='8',pitboxes=str(pitboxes),run=run),open(f'{OUT}/ui/{lay}/ui_track.json','w'),indent=1)
    open(f'{OUT}/models_{lay}.ini','w').write(''.join(f'[MODEL_{i}]\nFILE={n}\nPOSITION=0,0,0\nROTATION=0,0,0\n\n' for i,n in enumerate([f'{NAME}.kn5']+['buildings.kn5']*os.path.exists(f'{OUT}/buildings.kn5')+[f'{lay}.kn5'])))
# ---- free roam: spawns at the boathouse, as before
import kn5
K=KN5();old=[n for n in kn5.read(f'{SRC}/{NAME}.kn5')['nodes'] if n['name'].startswith('AC_')]
for n in old: K.dummy(n['name'],n['m'][12:15],(n['m'][8],n['m'][10]))
p=np.array([old[0]['m'][12],-old[0]['m'][14]]);K.texture('lap_gantry.dds',dds(Image.new('RGB',(8,8),(60,62,66))));K.mesh('anchor',[[p[0],-20,-p[1]],[p[0]+.1,-20,-p[1]],[p[0],-20,-p[1]-.1]],[up]*3,[[0,0]]*3,[[0,1,2]],K.material('anchor','lap_gantry.dds'),shadow=False)
import clearway as CW
CW.add_to(K,{**CW.textures(f'{SRC}/trees.kn5'),**CW.textures(f'{SRC}/props.kn5')});K.save(f'{OUT}/freeroam.kn5','freeroam')          # the trees and lights that the lap's walls push aside stand here only
menu('freeroam','West Lafayette - Free roam','The whole map, open. Starts at the Purdue crew boathouse.',5149,'any',None,['street','free roam','USA'])
# ---- the lap the driver drew
D=json.load(open('data/lap.json'));pts=np.array(D['points']);lp=Lap(np.vstack([pts,pts[:1]]));mark=lambda q:lp.l.project(Point(*q))
S0=mark((175,-84));s1=(S0+1498)%lp.L;s2=(S0+3400)%lp.L;rot=lambda s:(s-S0)%lp.L          # lines 1 and 2 stand where turning round gains nothing, see shortcuts.py
import pitlane as PLN
_p,_f,_r=lp.at(S0);_x=LineString([_p,_p-_r*40]).intersection(PLN.outer(road,(102.5,-192.9)));FAR=Point(*_p).distance(_x)-.6 if not _x.is_empty else None;print('start line reaches over the pit lane: %.1f m to the left'%FAR)
K=KN5();a,b,f=gate(K,lp,S0,0,far=FAR);posts=startline(K,a+(b-a)/np.linalg.norm(b-a)*.8,b-(b-a)/np.linalg.norm(b-a)*.8,f,'START / FINISH');solid(K,posts);g=[(a,b,f)]
for i,s in((1,s1),(2,s2)): g.append(gate(K,lp,s,i))
import corners as CN
from shapely.ops import unary_union
HP=unary_union([h if hasattr(h,'geom_type') else Polygon(h) for h in pickle.load(open('data/houses.pkl','rb'))['polys']])
prof=CN.profile(pts,S0);CO=CN.corners(*prof);CB,free=corner_lines(lp,S0,prof,CO);from shapely.geometry import box as _bx
CB[6]=[g for l in CB[6] for g in getattr(l.difference(_bx(60,-200,98.5,-165)),'geoms',[l.difference(_bx(60,-200,98.5,-165))]) if g.length>1]        # beside the sunken lane its own wall does the job
CB[12]=[l for l in CB[12] if l.distance(Point(127,-701))<2];CB[13]=[]                                 # the divider is the outside wall of turns 13 and 14
CF=[l for g in CB for l in g]
def snap(q): return min((np.array(c) for l in CF for c in(l.coords[0],l.coords[-1])),key=lambda c:np.hypot(*(c-np.array(q))))
t7=[snap((102.5,-192.9)),np.array([112.5,-184.2]),np.array([110.2,-201.5]),np.array([107.8,-209.3]),snap((104.,-215.7))];print('turn 7 ends',np.round(t7,1).tolist())          # the open crossing of the River Road median, straight ahead of turn 7
CB[6]=[l for l in CB[6] if l.distance(Point(98.5,-189.8))>1]+[LineString([(95.2,-191.05),(96.6,-191.5),(98.2,-191.85),(100.,-192.05),(101.5,-192.2),tuple(t7[0])]),LineString(t7)]          # along the foot of the slope into the retaining wall, so that nobody drives up and over it
CF=[l for g in CB for l in g]
ARROW={6:(t7[2],1.6)}
def divider():
    '''one wall between the two directions, from the River Road median below turn 7, round the State Street corner, to the outside of turn 13'''
    q=lambda s,o:tuple(lp.at(S0+s)[0]+lp.at(S0+s)[2]*o);a=snap((93.6,-241.7));e=snap((126.9,-700.9))
    c=[a]+[q(s,o) for s,o in((4420,-6.),(4400,-5.8),(4370,-5.9),(4340,-6.1),(4310,-5.9),(4280,-5.8),(4250,-5.8),(4220,-5.9),(4200,-6.),(4170,-6.1),(4150,-6.8),(4130,-7.8),(4110,-8.4),(4090,-8.5),(4080,-8.5))]
    c+=[(-58.4,-576.),(-58.9,-586.),(-58.9,-596.),(-56.3,-607.2),(-49.9,-617.1)]+[q(s,o) for s,o in((4020,-4.4),(4010,-4.6),(4000,-4.6),(3990,-4.4),(3980,-1.9),(3970,.4),(3960,.8),(3950,1.),(3930,1.1),(3920,.9),(3910,.3),(3900,-.2),(3890,-.5),(3870,-.8),(3852,-.8))]+[(116.,-703.4),(122.,-703.4),e]
    l=LineString(c);v=np.array([l.interpolate(x).coords[0] for x in np.linspace(0,l.length,int(l.length)+1)]);from scipy.ndimage import gaussian_filter1d as G_
    w=np.column_stack([G_(v[:,k],6,mode='nearest') for k in(0,1)]);k=np.clip(np.minimum(np.arange(len(v)),np.arange(len(v))[::-1])/10,0,1)[:,None];return LineString(v*(1-k)+w*k).simplify(.04)
dv=divider();ARROW.update({12:((118.8,-703.6),1.6),13:((-88.6,-592.9),3.2)});json.dump([list(c) for c in dv.coords],open('data/divider.json','w'));print('divider %.0f m'%dv.length)
import walls as WL                                                                 # one wall down each side of the whole lap, as on a street circuit
W_=WL.Sides(prof[1],road,S);n_=W_.n;near_=[t for t in WL.things() if np.hypot(*(W_.Q-np.array(t[:2])).T).min()<30];tr={k:WL.trench(W_,k,1950,2300) for k in(1,-1)};print('the retaining walls of the sunken lane take over at',tr)
h7=W_.hit(-1,range(4440,4482),CB[6]+[dv]);j7=int(np.nanargmin(h7));h13=W_.hit(-1,range(2948,2960),[dv]);j13=next(i for i in range(2948,2960) if np.isfinite(h13[i]));e13=int(np.where(np.isfinite(W_.hit(-1,range(3800,3850),CB[12])))[0][-1])
fit=[];BR,RR=WL.distances(W_,1,CO,CB,near_,log=fit);BL,RL_=WL.distances(W_,-1,CO,CB,near_,joins=[(j7,h7[j7],4500),(j13,h13[j13],2988)],log=fit)
from shapely.ops import substring
def run(k,b,red,i0,i1,end=None,cut=0.):
    l=WL.polyline(W_,k,b,i0,i1);l=substring(l,cut,l.length);l=l if end is None else LineString([*l.coords,tuple(end)]);raw=np.array([W_.pt(i,k,b[i%n_]) for i in range(i0,i1+1)]);from scipy.spatial import cKDTree
    j=cKDTree(raw).query(np.array([l.interpolate(v).coords[0] for v in np.arange(0,l.length+1)]))[1];return l,red[(i0+j)%n_]
SIDE=[run(1,BR,RR,tr[1][1]-2,tr[1][0]+3+n_),run(-1,BL,RL_,j7,tr[-1][0]+3+n_,cut=.7),run(-1,BL,RL_,j13,e13,dv.coords[-1])]
SIDE0=list(SIDE);SIDE,PITW,LEFT0=PLN.walls(SIDE,road,t7[0]);POCKET=PLN.pocket(LEFT0,PITW);print('pit lane: wall opened at the entry and the exit, outer wall %.0f m, pit lane area %.0f m2'%(PITW.length,POCKET.area))
json.dump(dict(pocket=[list(c) for c in POCKET.exterior.coords],outer=[list(c) for c in PITW.coords],boxes=[[list(map(float,p)),list(map(float,f_))] for p,f_ in PLN.boxes(road)]),open('data/pitlane.json','w'))
for nm,(l,_) in zip(('right side','left side, north loop','left side, south loop'),SIDE0): print(f'   wall, {nm}: {l.length:.0f} m, crosses itself: {not l.is_simple}')
print('   things the walls are fitted round:',sum(len(f[2]) for f in fit))
CL=[l for l,_ in SIDE]+CB[6]+[dv];tot=barrier(K,SIDE+[(l,True) for l in CB[6]+[dv]]);print('walls %.0f m in all: %.0f m concrete, %.0f m red and white'%(sum(tot),*tot));BD=boards(K,lp,S0,CO,CB,free,CL,ARROW)
json.dump([[list(c) for c in l.coords] for l in CL],open('data/closures.json','w'));json.dump(dict(corners=[dict(n=i+1,**q,at=[float(v) for v in prof[1][q['apex']]],barrier=round(sum(l.length for l in g))) for i,(q,g) in enumerate(zip(CO,CB))],boards=[[a,m,[float(v) for v in c],k] for a,m,c,k,_ in BD]),open('data/lap_furniture.json','w'))
def middle(s):
    '''middle of the lap's own lanes at s: between the curb or barrier on either side'''
    p,f,r=lp.at(s);w=unary_union([l for l,_ in SIDE0]+CB[6]+[dv]);o=[]
    for k in(-1,1): x=LineString([p,p+r*k*30]).intersection(w);o.append(min(lp.edge(s,k),99. if x.is_empty else Point(*p).distance(x)-.3))
    return p+r*(o[1]-o[0])/2,f,r
NGRID=12                                                                           # owner: at least 10 cars
for i in range(NGRID):
    p,f,r=middle(S0-12-i*8);put(K,f'AC_START_{i}',p+r*(1.9 if i%2 else -1.9),f)
BOXES=PLN.boxes(road)
for i,(p,f) in enumerate(BOXES): put(K,f'AC_PIT_{i}',p,f)
put(K,'AC_HOTLAP_START_0',*middle(S0-190)[:2]);K.save(f'{OUT}/lap.kn5','lap')
import racing_line as RL
from shapely import prepare as _pr
room=road.intersection(free.buffer(5).buffer(-5));_cl=unary_union([l for l,_ in SIDE]).buffer(.85).union(unary_union(CB[6]+[dv]).buffer(1.2));room=room.difference(POCKET.buffer(.5));room=max(room.difference(_cl).buffer(-.05).buffer(.05).geoms,key=lambda g:g.area) if room.geom_type=='MultiPolygon' else room.difference(_cl);_pr(room)
r0=road.intersection(free.buffer(5).buffer(-5)).difference(unary_union([l for l in CL if l is not dv]).buffer(.85));r0=max(getattr(r0,'geoms',[r0]),key=lambda g:g.area);_pr(r0);lin=RL.solve(RL.solve(prof[1],r0),room,split=True)          # first a line that keeps right of the middle, then the same with the divider in place
ln=RL.finish(lin,room,y);pickle.dump(ln,open('data/racing_line.pkl','wb'));np.save('data/room.npy',np.array(0))
menu('lap','West Lafayette - Boathouse district lap' if 0 else 'West Lafayette - Lap','Counter-clockwise street lap: River Road, Robinson, Dehart, Salisbury, Stadium, Vine, Wiggins, River Road, State, Tapawingo, Brown, Roebuck and back.',lp.L,'counter-clockwise',pts,['street','circuit','USA'],pitboxes=len(BOXES))
# ---- checks
fine=np.array([lp.l.interpolate(v).coords[0] for v in np.arange(0,lp.L,.5)]);path=LineString(np.vstack([fine,fine[:1]]));print('lap %.0f m = %.2f miles'%(lp.L,lp.L/1609.344))
for i,(a,b,f) in enumerate(g):
    x=path.intersection(LineString([a,b]));n=len(getattr(x,'geoms',[x])) if not x.is_empty else 0;print(f'  gate {i}: {np.hypot(*(b-a)):.1f} m wide, {rot([S0,s1,s2][i]):.0f} m into the lap, crossed {n}x per lap, at',np.round((a+b)/2))
for n in kn5.read(f'{OUT}/lap.kn5')['nodes']:
    if n['name'].startswith(('AC_PIT','AC_START','AC_HOT')):
        q=(n['m'][12],-n['m'][14]);_,f,_r=lp.at(mark(q));print('  ',n['name'],np.round(q,1),'on road',bool(contains_xy(road,*q)),'| curb %.1f m away'%road.boundary.distance(Point(*q)),'| height above road %.2f'%(n['m'][13]-y(q)),'| faces along the lap',bool(f@np.array([n['m'][8],-n['m'][10]])>.98),'| barrier %.1f m away'%unary_union(CL).distance(Point(*q)))
        assert unary_union(CL).distance(Point(*q))>(2.3 if 'PIT' in n['name'] else 2.5),n['name']+' is too close to a barrier'
for i,(q,g) in enumerate(zip(CO,CB)): print(f"   turn {i+1}: {'left' if q['turn']>0 else 'right'} {abs(q['turn']):.0f} deg, {q['fast']:.0f} to {q['slow']:.0f} km/h, barrier {sum(l.length for l in g):.0f} m, {min([l.distance(path) for l in g],default=float('nan')):.1f} m from the lap line")
print('brake boards:',[(a,m,k,round(d,1)) for a,m,_,k,d in BD])
z=0                                                   # the AI files come from 13c_ailine.py only
lnp=[(x,-v) for x,_,v in ln['P']];tr=LineString(lnp+lnp[:1]);print(f"draft line for the turn checks below (not written; 13c_ailine.py writes the racing line): {len(lnp)} points, {tr.length:.0f} m | estimate {ln['time']:.1f} s, {ln['v'].min()*3.6:.0f} to {ln['v'].max()*3.6:.0f} km/h | closest curb {min(road.boundary.distance(Point(p)) for p in lnp):.2f} m | closest barrier {min(l.distance(tr) for l in CL):.2f} m | off the road at {sum(not contains_xy(road,*p) for p in lnp)} points | sharpest bend {1/np.abs(ln['curve']).max():.1f} m radius")
q_=np.array(lnp);st=np.roll(q_,-1,0)-q_;sl=np.hypot(*st.T);hd=np.degrees(np.arctan2(st[:,1],st[:,0]));dh=np.abs((np.roll(hd,-1)-hd+180)%360-180);dy=np.abs(np.roll(ln['P'][:,1],-1)-ln['P'][:,1]);n_=len(q_)
ss=np.cumsum(sl);tw=[]
from scipy.spatial import cKDTree
for i,j in cKDTree(q_).query_pairs(6.):
    if min(abs(i-j),n_-abs(i-j))>80: tw.append(float(np.hypot(*(q_[i]-q_[j]))))
print(f"one loop: steps {sl.min():.2f} to {sl.max():.2f} m, last point to first {sl[-1]:.2f} m, largest kink {dh.max():.1f} deg, largest height step {dy.max()*100:.0f} cm, crosses itself: {not LineString(np.vstack([q_,q_[:1]])).is_simple}, opposite directions at least {min(tw,default=99):.1f} m apart")
ob=[(x,y_,r_) for x,y_,_,r_ in pickle.load(open('data/trunks.pkl','rb'))]+[(x,y_,r_) for x,y_,_,r_ in pickle.load(open('data/posts.pkl','rb')) if r_>.06]
for i,(q,g) in enumerate(zip(CO,CB)):
    if not g: continue
    gl=unary_union(g);e=[lp.l.interpolate((S0+v)%lp.L) for v in np.arange(q['start']-14,q['end']+26,3.)];r=[gl.distance(Point(c)) for c in free.boundary.intersection(unary_union(e).buffer(22)).segmentize(1.).coords] if free.boundary.intersection(unary_union(e).buffer(22)).geom_type=='LineString' else [free.distance(Point(c)) for l in g for c in l.segmentize(1.).coords];n_=0
    for x,y_,r_ in ob:
        p=Point(x,y_)
        if gl.distance(p)<4 and free.distance(p)<3.5 and not free.contains(p):
            c=min(e,key=p.distance);n_+=not LineString([c,p]).intersects(gl)
    print(f"   turn {i+1}: room between curb line and barrier {np.median([free.distance(Point(c)) for l in g for c in l.segmentize(1.).coords]):.1f} m typical, {min(free.distance(Point(c)) for l in g for c in l.segmentize(1.).coords):.1f} least | solid posts or trees left in front of it: {n_}")
