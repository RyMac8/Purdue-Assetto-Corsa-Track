"""Road wear and street furniture of the new roads -> build/land/detail.pkl and build/land/detail_solids.pkl
seen on street pictures of 2025/26: which roads carry black crack seals and how dense, lamp type, white rail fence, garden wall, hydrants. From the map: marked crossings.
By rule (guess): where each seal, patch, drain, cover, lamp and hydrant stands"""
from land_kit import *
import land_over as OV,kn5,collections,struct
surf=OV.Over(surf)
from land_roads import at_line
from land_lines import wear
from land_posts import free
from PIL import ImageDraw,ImageFont
XY=lambda la,lo:np.array([(lo+86.9035)*84700,(la-40.4275)*111050])
BL,LW=32.,3.7                                                                                                    # one picture of seals: 32 m of one lane
def webs():
    """crack seals on one lane, 4 kinds above each other: dense web, along the lane lines and wandering, joints with a few across, thin open cracks"""
    n,h=4096,512;px=n/BL;R=np.random.default_rng(17);A=np.zeros((h*4,n,4),'f4');A[...,:3]=(31,31,33)
    def walk(d,x,y,a,l,w,turn,pull=None,col=255):
        """one uneven line; a = heading, l = length and w = width in metres. The heading swings round its main direction, so nothing curls up"""
        P=[(x,y)];c=0.;a0=a;x0=x
        for _ in range(int(l/.12)):
            c=.90*c+R.normal()*min(turn,.10)*1.5;c=np.clip(c,-.9,.9)
            if pull is not None and abs(np.sin(pull))>.9: a=pull+c*.8;x+=np.cos(a)*.12-(x-x0)*.06;y+=np.sin(pull)*.12
            else: x+=np.cos(a0+c)*.12;y+=np.sin(a0+c)*.12
            if not(-.05<y<LW+.05) or not(.25<x<BL-.25): break
            P.append((x,y))
        if pull is not None and abs(np.sin(pull))>.9 and len(P)>6: k=np.linspace(0,1,len(P));e=P[-1][0]-x0;P=[(u-e*q,v) for (u,v),q in zip(P,k)]        # ends where it began: meets the seal of the next lane
        if len(P)>2:
            q=[(u*px,v*h/LW) for u,v in P];d.line(q,fill=col,width=max(1,int(w*px)),joint='curve')
            for u,v in(q[0],q[-1]): r_=w*px/2;d.ellipse((u-r_,v-r_,u+r_,v+r_),fill=col)
    for k in range(4):
        im=Image.new('L',(n,h),0);d=ImageDraw.Draw(im)
        if k==0:
            for y in(.12,1.0,1.9,2.7,3.55):
                for s in range(3): walk(d,.4+s*10.4+R.uniform(0,2),y+R.normal()*.15,0,R.uniform(7,12),R.uniform(.035,.06),.05,0.)
            for _ in range(20): walk(d,R.uniform(.5,31),.02,1.57,5.,R.uniform(.035,.055),.10,1.57)
            for _ in range(26): walk(d,R.uniform(.5,31),R.uniform(.2,3.5),R.uniform(0,6.28),R.uniform(1.5,4.5),R.uniform(.03,.05),.10)
        elif k==1:
            for y in(.10,3.6): 
                for s in range(3): walk(d,.4+s*10.5,y+R.normal()*.03,0,R.uniform(8,10.4),R.uniform(.045,.065),.02,0.)
            for s in range(3): walk(d,.5+s*10,R.uniform(1.2,2.5),0,R.uniform(6,11),.045,.05,0.)
            for _ in range(8): x=R.uniform(1,31);walk(d,x,.02,1.57+R.normal()*.15,5,R.uniform(.04,.06),.04,1.57)
            for _ in range(7): walk(d,R.uniform(.5,31),R.uniform(.2,3.5),R.uniform(0,6.28),R.uniform(1,3),.04,.10)
        elif k==2:
            for s in range(3): walk(d,.3+s*10.6,.06,0,10.4,.045,.008,0.)
            for x in(3.,9.5,15.2,21.8,28.): walk(d,x+R.normal()*.5,.02,1.57+R.normal()*.12,5,R.uniform(.045,.06),.025,1.57)
            for _ in range(2): walk(d,R.uniform(.5,31),R.uniform(.5,3.),R.uniform(0,6.28),R.uniform(1.5,3),.035,.1)
        else:
            for _ in range(7): walk(d,R.uniform(1,31),R.uniform(.1,3.6),R.choice([0.,1.57,.4]),R.uniform(1.5,6),.012,.12,col=190)
            for s in range(2): walk(d,R.uniform(.5,18),.12,0,R.uniform(5,12),.014,.05,0.,col=190)
        a=GF(np.asarray(im).astype('f4'),.8);g=GF(R.normal(size=(h,n)),3.);a*=np.clip(.93+.05*g/g.std(),.6,1);y=np.linspace(-1,1,h)[:,None]
        st=np.clip(1-np.abs(y)/.42,0,1)**1.2*(22+7*GF(R.normal(size=(h,n)),(30,90))*400/30);st=np.clip(st,0,34)*np.clip(np.minimum(np.arange(n),np.arange(n)[::-1])/260,0,1)                         # faint dark stain between the wheels
        A[k*h:(k+1)*h,:,3]=np.maximum(a*(.92 if k<3 else .62),st if k<3 else st*.6)
    e=np.arange(h);f=np.clip(np.minimum(e,e[::-1])/3.,0,1)[:,None]
    for k in range(4): A[k*h:(k+1)*h,:,3]*=f
    return Image.fromarray(A.clip(0,255).astype('u1'),'RGBA')
WHITE,BLACK,ORANGE,WOOD,BRICK,STONE,STEEL,GREEN,YELLOW,RED,CONC,TAN,BLUE=range(13);PAL=[(226,225,218),(36,36,38),(206,96,34),(112,94,74),(112,70,54),(178,168,148),(150,154,154),(84,104,88),(214,168,42),(170,40,36),(158,155,148),(150,120,90),(40,66,132)]
def colours():
    """13 plain colours with a little unevenness, 64 pixels each"""
    A=np.zeros((64,1024,3));r=np.random.default_rng(4);g=GF(r.normal(size=(64,1024)),1.);g/=g.std()
    for i in range(16): A[:,i*64:(i+1)*64]=PAL[i%len(PAL)]
    b=A[:,BRICK*64:(BRICK+1)*64];b[::16]=(150,142,130);b[1::16]=(150,142,130);return Image.fromarray((A*(1+.04*g)[...,None]).clip(0,255).astype('u1'))
cu=lambda i:np.tile([(i+.5)/16,.5],(4,1))
class Kit:
    def __init__(s,O): s.O=O;s.solid=[];s.n=collections.Counter()
    def box(s,c,f,hx,hy,hz,col):
        if col==BRICK: q=np.array([[0,hz],[hy,hz],[hy,0],[0,0]])*2/1.63;boxy(s.O,'dt_brick',c,f,hx,hy,hz,uv=q,at=(c[0],-c[2]));return
        boxy(s.O,'dt_col',c,f,hx,hy,hz,uv=cu(col),at=(c[0],-c[2]))
    def tube(s,p0,p1,r0,r1,k,col): 
        o=s.O;n0=[len(b[0]) for b in o.d.values()];p0,p1=np.array(p0,float),np.array(p1,float);d=p1-p0;d/=np.linalg.norm(d);a=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [1.,0,0]);a/=np.linalg.norm(a);b=np.cross(d,a);th=np.linspace(0,2*np.pi,k,endpoint=False);D_=np.outer(np.cos(th),a)+np.outer(np.sin(th),b);V=np.vstack([p0+D_*r0,p1+D_*r1]);i=np.arange(k);j=(i+1)%k;F=np.vstack([np.column_stack([i,j,k+j]),np.column_stack([i,k+j,k+i])])
        if np.cross(V[F[0][1]]-V[F[0][0]],V[F[0][2]]-V[F[0][0]])@D_[0]<0: F=F[:,::-1]
        o.add('dt_col',V,np.vstack([D_,D_]),np.tile([(col+.5)/16,.5],(2*k,1)),F,at=(p0[0],-p0[2]))
    def hit(s,p,y,r,h): s.solid.append((float(p[0]),float(p[1]),float(y),float(r),float(h)))
def main():
    rd=pickle.load(open(f'{D}/roads.pkl','rb'));E=pickle.load(open(f'{D}/edges.pkl','rb'));S=pickle.load(open(f'{D}/shapes.pkl','rb'));ST=pickle.load(open(f'{D}/stops.pkl','rb'));M=rd['main'];A=M+rd['side'];PO=S['P'];R=S['R'].buffer(-1.5);prepare(R);UC=S['UC'];cb=UC.boundary.buffer(.7);prepare(cb);surf(np.zeros((1,2)));say('loaded')
    O=Out(192.);K=Kit(O);AL=dict(shader='ksPerPixelAlpha',mk=dict(blend=1,depth=1),ksAmbient=.40,ksDiffuse=.40);far=lambda f:dict(far=f,shadow=False)
    O.mat('dt_web',O.tex('dt_web.dds',webs()),mesh=far(190.),**{**AL,'ksSpecular':.10,'ksSpecularEXP':25.})
    raw=kn5.read('../../build/west_lafayette/decals.kn5')['raw'];i=10+(4 if struct.unpack_from('<i',raw,6)[0]>5 else 0);T_={};n_=struct.unpack_from('<i',raw,i)[0];i+=4
    for _ in range(n_): i+=4;n=struct.unpack_from('<i',raw,i)[0];nm=raw[i+4:i+4+n].decode();i+=4+n;z=struct.unpack_from('<i',raw,i)[0];T_[nm]=raw[i+4:i+4+z];i+=4+z
    for n in('spots','strips','manhole','drain'): O.mat('dc_'+n,O.tex(f'dc_{n}.dds',T_[f'dc_{n}.dds']),mesh=far(110.),**{**AL,'ksSpecular':.12 if n=='manhole' else .04})
    O.mat('ln_ladder',O.tex('ln_ladder.dds',wear((210,210,202),8)),shader='ksPerPixelAT',mk=dict(at=1),ksAlphaRef=.35,mesh=far(420.),ksAmbient=.42,ksDiffuse=.42)
    import tex as TX
    O.mat('dt_brick',O.tex('dt_brick.dds',TX.brick((112,70,54),n=512)),mesh=dict(far=520.),ksAmbient=.40,ksDiffuse=.38)
    O.mat('dt_col',O.tex('dt_col.dds',colours()),mesh=dict(far=520.),ksAmbient=.40,ksDiffuse=.38);O.mat('lampglass',O.tex('lampglass.dds',Image.new('RGB',(16,16),(226,224,212))),mesh=far(700.),ksAmbient=.5,ksDiffuse=.35)
    big=[i for i,q in enumerate(A) if q['group'] in('main','minor')];pave=unary_union(list(PO)).buffer(.35);prepare(pave);TR=STRtree([PO[i] for i in big]);bl=unary_union([Polygon(geo(x)).buffer(1.) for x in osm() if x['type']=='way' and 'building' in x.get('tags',{}) and len(x['geometry'])>3]);prepare(bl);sig=ST['sig'];kS=cKDTree(sig);up=np.array([0,1.,0]);say('ready')
    def flat(m,P,uv,lift):
        """four corners on the road"""
        z=surf(np.asarray(P))
        if not np.isfinite(z).all() or np.ptp(z)>.6: return False
        c=float(surf([np.mean(P,0)])[0]);z=z+max(0,c-z.mean())+lift;V=g3(P,z);T=np.array([[0,1,2],[0,2,3]])
        if np.cross(V[1]-V[0],V[2]-V[0])@up<0: T=T[:,::-1]
        O.add(m,V,np.tile(up,(4,1)),uv,T,at=np.mean(P,0));return True
    def strip(m,C,n,w,u,v,lift,st):
        """picture along a row of points C, sideways direction n"""
        a,b=C+n*w/2,C-n*w/2;z,za,zb=surf(C),surf(a),surf(b)
        if not(np.isfinite(z).all() and np.isfinite(za).all() and np.isfinite(zb).all()) or np.abs(za-zb).max()>.45: return False
        g=np.maximum(z-(za+zb)/2,0)+lift;q=len(C);V=np.vstack([g3(a,za+g),g3(b,zb+g)]);i=np.arange(q-1);T=np.vstack([np.column_stack([i,i+1,q+i]),np.column_stack([i+1,q+i+1,q+i])])
        if np.cross(V[T[0][1]]-V[T[0][0]],V[T[0][2]]-V[T[0][0]])@up<0: T=T[:,::-1]
        O.add(m,V,np.tile(up,(2*q,1)),np.vstack([np.column_stack([u,np.full(q,v[0])]),np.column_stack([u,np.full(q,v[1])])]),T,at=C.mean(0));return True
    # ---- how each road looks: row of the seal picture and share of its length
    def style(k,p):
        lo=p[0]/84700-86.9035
        if k==10: return (0,1.) if -87.001<lo<-86.9525 else (1,.75)
        if k==3: return (0,.85) if -87.046<lo<-86.985 else (1,.9)
        return {**{q:(1,1.) for q in(28,29,33,34,36,46)},**{q:(1,.7) for q in(1,15,16,17,18,19)},**{q:(2,.95) for q in(26,30,31,32,42,43,44,45,2,27,37,38,39,40,41)},**{q:(3,.5) for q in(0,4,5,6,7,8,13)}}.get(k)
    side=lambda r,s:(np.interp(s,r['s'],r['t'][:,0]),np.interp(s,r['s'],r['t'][:,1]));curbed=lambda p:contains_xy(cb,*p)
    for k,r in enumerate(M):
        if r['ring'] or r['s'][-1]<20: continue
        if k==11:                                                                                                # the bypass; only its Sagamore part is old
            pass
        rg=np.random.default_rng(100+k);e=E.get(k);s_,l_,r_=(e['s'],e['l'],e['r']) if e else (r['s'],-r['h'],r['h']);surf.on(r);L=r['s'][-1];own=PO[k].buffer(-.05);ot=[big[j] for j in TR.query(PO[k]) if big[j]!=k and not(big[j]<len(M) and M[big[j]]['part']=='bypass' and r['part']=='bypass')];X=unary_union([PO[j] for j in ot]) if ot else Polygon();prepare(own);prepare(X);town=k in(15,26,27,28,29,33,34,36,37) or 30<=k<=45 or k in(2,)
        for s0 in np.arange(1.,L-6,BL):
            s1=min(s0+BL,L-.5);sm=(s0+s1)/2;p=at_line(r,np.array([sm]),0.)[0]
            if not contains_xy(R,*p): continue
            y=style(k,p)
            if k==11 and p[1]>2600 and -2100<p[0]<400: y=(2,.95)
            if y is None: continue
            row,share=y;lo,hi=np.interp(sm,s_,l_),np.interp(sm,s_,r_);wd=hi-lo;nl=max(1,int(round(wd/3.7)));w=wd/nl
            if not 2.4<w<5.4: continue
            fu,fv=rg.random()<.5,rg.random()<.5;go=rg.random()<=share
            for j in range(nl):
                if not go: continue
                q=np.linspace(s0,s1,max(3,int((s1-s0)/2.7)+1));a_,b_=np.interp(q,s_,l_),np.interp(q,s_,r_);o=a_+(b_-a_)*(j+.5)/nl;C=at_line(r,q,o);n=np.column_stack([np.interp(q,r['s'],r['n'][:,i]) for i in(0,1)]);n/=np.linalg.norm(n,axis=1)[:,None];ww=min(w,4.4)
                ok=contains_xy(own,C[:,0],C[:,1])&contains_xy(own,*(C+n*ww*.47).T)&contains_xy(own,*(C-n*ww*.47).T)&contains_xy(R,C[:,0],C[:,1]);u=(q-s0)/BL;u=1-u if fu else u;v=(row/4+.001,(row+1)/4-.001);v=v[::-1] if fv!=(j%2>0) else v
                for a,b in np.where(np.diff(np.r_[0,ok.astype(int),0]))[0].reshape(-1,2):
                    if b-a>2 and strip('dt_web',C[a:b],n[a:b],ww,u[a:b],v,.0105,2.7): K.n['seal strips']+=1
        lane=lambda s:(lambda lo,hi:(lo,hi,max(1,int(round((hi-lo)/3.7)))))(np.interp(s,s_,l_),np.interp(s,s_,r_))
        def one(s,o,hx,hy,m,uv,lift,name):
            p=at_line(r,np.array([s]),np.array([o]))[0];t=np.array(side(r,s));t/=np.linalg.norm(t);n=np.array([t[1],-t[0]]);P=np.array([p-t*hx-n*hy,p+t*hx-n*hy,p+t*hx+n*hy,p-t*hx+n*hy])
            if contains_xy(R,*p) and contains_xy(own,P[:,0],P[:,1]).all() and flat(m,P,uv,lift): K.n[name]+=1
        full=[[0,1],[1,1],[1,0],[0,0]];cell4=lambda i:[[i%4/4+.002,i//4/4+.248],[i%4/4+.248,i//4/4+.248],[i%4/4+.248,i//4/4+.002],[i%4/4+.002,i//4/4+.002]]
        if style(k,r['P'][len(r['P'])//2]):
            for s in np.arange(20,L-20,95. if town else 210.):                                                    # repairs and oil
                s+=rg.uniform(-30,30);lo,hi,nl=lane(s);j=rg.integers(nl);o=lo+(hi-lo)*(j+.5)/nl;one(s,o+rg.normal()*.4,rg.uniform(1.,2.6),rg.uniform(.6,1.4),'dc_spots',cell4(int(rg.integers(8,16))),.0085,'repairs')
        if town:
            for s in np.arange(30,L-15,88.): s+=rg.uniform(-20,20);lo,hi,nl=lane(s);j=rg.integers(nl);o=lo+(hi-lo)*(j+.5)/nl+rg.uniform(-.8,.8);one(s,o,.62,.62,'dc_spots',cell4(int(rg.integers(4,7))),.009,'x');one(s,o,.40,.40,'dc_manhole',full,.012,'covers')
            for sg in(-1,1):
                for s in np.arange(18,L-8,64.):
                    s+=rg.uniform(-9,9);o=np.interp(s,s_,r_ if sg>0 else l_)
                    if not curbed(at_line(r,np.array([s]),np.array([o]))[0]): continue
                    one(s,o-sg*.75,1.,.75,'dc_spots',cell4(int(rg.integers(4,7))),.009,'x');one(s,o-sg*.36,.46,.27,'dc_drain',full,.012,'drains')
                for s in np.arange(4,L-14,12.):                                                                 # grit along the curb
                    if rg.random()<.45: continue
                    q=np.linspace(s,s+12,6);o=np.interp(q,s_,r_ if sg>0 else l_)-sg*.42;C=at_line(r,q,o)
                    if not(contains_xy(cb,*at_line(r,q,o+sg*.42).T).all() and contains_xy(own,C[:,0],C[:,1]).all() and not contains_xy(X,C[:,0],C[:,1]).any()): continue
                    n=np.column_stack([np.interp(q,r['s'],r['n'][:,i]) for i in(0,1)]);rw=2+int(rg.integers(2));strip('dc_strips',C,n,.8,np.linspace(0,1,6),(rw/4+.002,(rw+1)/4-.002) if sg>0 else ((rw+1)/4-.002,rw/4+.002),.0075,2.4);K.n['grit']+=1
        d,_=kS.query(r['P'])                                                                                      # stains where cars wait at the lights
        for i in np.where((d[1:-1]<d[:-2])&(d[1:-1]<=d[2:])&(d[1:-1]<25))[0]+1:
            for sg in(-1,1):
                for h in(0,12.):
                    s=r['s'][i]+sg*(17+h);q=np.linspace(s,s+sg*12,6)
                    if min(q)<1 or max(q)>L-1: continue
                    lo,hi,nl=lane(s)
                    for j in range(nl):
                        o=lo+(hi-lo)*(j+.5)/nl;C=at_line(r,q,np.full(6,o));n=np.column_stack([np.interp(q,r['s'],r['n'][:,z]) for z in(0,1)])
                        if contains_xy(own,C[:,0],C[:,1]).all() and contains_xy(R,C[:,0],C[:,1]).all() and not contains_xy(X,C[:,0],C[:,1]).any(): rw=int(rg.integers(2));strip('dc_strips',C,n,1.1,np.linspace(0,1,6),(rw/4+.002,(rw+1)/4-.002),.009,2.4);K.n['stains at lights']+=1
    surf.r=None;say(dict(K.n))
    # ---- marked crossings of the map: ladder of white bars along the traffic
    BT=cKDTree(np.vstack([A[i]['P'] for i in big]));BD=np.vstack([A[i]['t'] for i in big]);pub=unary_union([PO[i] for i in big]).buffer(-.25);prepare(pub);seen=[]
    for x in osm():
        t=x.get('tags',{})
        if x['type']!='way' or t.get('footway')!='crossing' or not(t.get('crossing') in('marked','zebra','traffic_signals','uncontrolled') or t.get('crossing:markings') in('yes','zebra','lines','ladder')) or t.get('crossing:markings')=='no': continue
        l=LineString(geo(x))
        if l.length<4 or not R.contains(l) : continue
        for g in getattr(l.intersection(pub),'geoms',[l.intersection(pub)]):
            if g.geom_type!='LineString' or g.length<4.5 or g.length>40: continue
            c=np.array(g.interpolate(.5,normalized=True).coords[0])
            if any(np.linalg.norm(c-q)<3 for q in seen): continue
            seen.append(c);n=max(3,int((g.length-.6)/1.2));k=0;tt=BD[BT.query(c)[1]];f=np.array(g.coords[-1])-np.array(g.coords[0]);f/=np.linalg.norm(f)
            if abs(f@tt)>.75: continue
            for a in np.linspace(.6,g.length-.6,n):
                p=np.array(g.interpolate(a).coords[0]);e_=np.array([tt[1],-tt[0]]);P=np.array([p-tt*1.5-e_*.29,p+tt*1.5-e_*.29,p+tt*1.5+e_*.29,p-tt*1.5+e_*.29])
                if contains_xy(pub,P[:,0],P[:,1]).all(): k+=flat('ln_ladder',P,np.array([[0,0],[0,1.5],[.3,1.5],[.3,0]])+(a*.37)%1,.016)
            K.n['crossings']+=k>0
    say('crossings',K.n['crossings'])
    # ---- street furniture
    def stand(k,s,sg,off):
        """free spot beside road k: place, direction to the road, height"""
        r=M[k];e=E.get(k);o=(np.interp(s,e['s'],e['r'] if sg>0 else e['l']) if e else sg*np.interp(s,r['s'],r['h']));p=at_line(r,np.array([s]),np.array([o+sg*off]))[0];n=np.array([np.interp(s,r['s'],r['n'][:,i]) for i in(0,1)]);n/=np.linalg.norm(n)
        if not contains_xy(R,*p): return None
        q=free(pave,p,n*sg,3.)
        if q is None or contains_xy(bl,*q): return None
        z=float(surf([q])[0]);return (q,-n*sg,z) if np.isfinite(z) else None
    def lamp(p,d,z,kind):
        b=np.array([p[0],z,-p[1]]);d3=np.array([d[0],0,-d[1]])
        if kind=='bell':                                                                                         # tall dark pole, hook arm, hanging bell
            K.tube(b-[0,.3,0],b+[0,.9,0],.17,.13,8,BLACK);K.tube(b+[0,.9,0],b+[0,8.7,0],.085,.06,6,BLACK);q=[b+[0,8.7,0],b+[0,9.15,0]+d3*.5,b+[0,9.2,0]+d3*1.15,b+[0,8.95,0]+d3*1.6];[K.tube(q[i],q[i+1],.045,.04,5,BLACK) for i in range(3)];e=b+[0,8.95,0]+d3*1.6;K.tube(e,e-[0,.42,0],.08,.30,8,BLACK);tube(O,'lampglass',e-[0,.42,0],e-[0,.55,0],.22,.10,7,at=p)
        elif kind=='arm':
            K.tube(b-[0,.3,0],b+[0,.6,0],.17,.14,8,BLACK);K.tube(b+[0,.6,0],b+[0,9.4,0],.09,.06,6,BLACK);K.tube(b+[0,9.4,0],b+[0,9.75,0]+d3*2.2,.045,.035,5,BLACK);K.box(b+[0,9.75,0]+d3*2.5,d,.36,.14,.06,BLACK);boxy(O,'lampglass',b+[0,9.68,0]+d3*2.5,d,.26,.10,.02,at=p)
        else:                                                                                                    # car park: square head on a concrete foot
            K.tube(b-[0,.3,0],b+[0,.75,0],.27,.27,8,CONC);K.tube(b+[0,.75,0],b+[0,7.6,0],.07,.06,5,BLACK)
            for sg in(-1,1): K.box(b+[0,7.55,0]+d3*sg*.55,d,.32,.20,.07,BLACK);boxy(O,'lampglass',b+[0,7.47,0]+d3*sg*.55,d,.24,.14,.015,at=p)
        K.hit(p,z,.14,3.);K.n['lamps '+kind]+=1
    for k,kind,st,sides in((33,'bell',46,(-1,1)),(34,'bell',46,(1,)),(36,'bell',46,(1,)),(28,'arm',58,(1,)),(29,'arm',58,(1,)),(30,'arm',55,(1,)),(31,'arm',55,(1,)),(32,'arm',60,(1,)),(26,'bell',52,(1,)),(37,'arm',55,(1,)),(27,'arm',60,(1,)),(15,'arm',70,(1,))):
        L=M[k]['s'][-1]
        for sg in sides:
            for s in np.arange(14+(st/2 if sg<0 else 0),L-10,st*(2 if len(sides)>1 else 1)):
                p=at_line(M[k],np.array([s]),0.)[0]
                if k==26 and not(p[1]>2500 and -2150<p[0]<350): continue
                q=next((v for ds in(0,5,-5,10,-10) if 2<s+ds<L-2 and (v:=stand(k,s+ds,sg,1.1))),None)
                if q: lamp(*q,kind)
    # the eastbound half of Sagamore Parkway is part of the bypass road
    for s in np.arange(10,M[11]['s'][-1]-10,52.):
        p=at_line(M[11],np.array([s]),0.)[0]
        if p[1]>2500 and -2150<p[0]<350:
            q=next((v for ds in(0,6,-6) if (v:=stand(11,s+ds,1,1.1))),None)
            if q: lamp(*q,'bell')
    say({k:v for k,v in K.n.items() if 'lamp' in k})
    def hydrant(p,d,z,col):
        b=np.array([p[0],z,-p[1]]);d3=np.array([d[0],0,-d[1]]);s3=np.array([-d3[2],0,d3[0]]);K.tube(b-[0,.1,0],b+[0,.07,0],.17,.17,8,col);K.tube(b+[0,.07,0],b+[0,.56,0],.11,.10,8,col);K.tube(b+[0,.56,0],b+[0,.74,0],.145,.03,8,col);K.tube(b+[0,.43,0]-s3*.2,b+[0,.43,0]+s3*.2,.055,.055,6,col);K.tube(b+[0,.40,0],b+[0,.40,0]+d3*.19,.075,.075,6,col);K.hit(p,z,.15,.75);K.n['hydrants']+=1
    for k,st in((33,170),(34,170),(28,170),(32,160),(26,180),(11,180),(15,190),(42,180),(43,160),(37,170),(27,170)):
        rg=np.random.default_rng(300+k)
        for s in np.arange(40,M[k]['s'][-1]-10,st):
            p=at_line(M[k],np.array([s]),0.)[0]
            if k in(26,11) and not(p[1]>2500 and -2150<p[0]<350): continue
            q=stand(k,s+rg.uniform(-15,15),1 if k in(34,28,26,11) or rg.random()<.5 else -1,1.7)
            if q: hydrant(*q,YELLOW if k in(26,11) else ORANGE)
            q=stand(k,s+60+rg.uniform(-9,9),1,3.6)                                                                # grey-green cabinets and white marker posts of the utilities
            if q and rg.random()<.5: p,d,z=q;K.box([p[0],z+.45,-p[1]],d,.42,.55,.55,GREEN);K.box([p[0],z-.02,-p[1]],d,.55,.7,.07,CONC);K.hit(p,z,.5,1.);K.n['cabinets']+=1
    # ---- fences and walls that were seen, by their two ends
    def along(k,a,b):
        r=M[k];t=cKDTree(r['P']);return sorted(float(r['s'][t.query(XY(*q))[1]]) for q in(a,b))
    def fence(k,a,b,sg,off,kind,col=WHITE):
        s0,s1=along(k,a,b);prev=None;st=2.44 if kind in('rail3','timber') else 3.
        for s in np.arange(s0,s1,st):
            q=stand(k,s,sg,off)
            if q is None or abs(np.linalg.norm(q[0]-at_line(M[k],np.array([s]),0.)[0])-(prev[3] if prev else 1e9))>1.2 and prev: prev=None
            if q is None: continue
            p,d,z=q;h=dict(rail3=1.32,timber=1.15,chain=1.25,board=1.85)[kind];b=np.array([p[0],z,-p[1]]);w=.065 if kind!='chain' else .03;K.box(b+[0,h/2-.1,0],d,w,w,h/2+.1,col);K.hit(p,z,.08,h);dist=np.linalg.norm(p-at_line(M[k],np.array([s]),0.)[0])
            if prev is not None:
                m=(b+prev[0])/2;v=b-prev[0];l=np.linalg.norm(v)
                if l<st*1.5:
                    f=np.array([v[2],v[0]]);f/=np.linalg.norm(f)+1e-9;ys=dict(rail3=(.35,.78,1.2),timber=(.45,.95),chain=(1.22,.08),board=(.95,))[kind];hz=dict(rail3=.07,timber=.07,chain=.02,board=.9)[kind]
                    for y in ys:                                                                                 # rails follow the slope: a flat four-cornered piece on each side
                        A_,B_=prev[0]+[0,y,0],b+[0,y,0];nn=np.array([d[0],0,-d[1]])
                        for sd in(-1,1):
                            V=np.array([A_-[0,hz,0],B_-[0,hz,0],B_+[0,hz,0],A_+[0,hz,0]])+nn*sd*.03;T=np.array([[0,1,2],[0,2,3]]);T=T[:,::-1] if np.cross(V[1]-V[0],V[2]-V[0])@(nn*sd)<0 else T;O.add('dt_col',V,np.tile(nn*sd,(4,1)),cu(col),T,at=p)
                        V=np.array([A_+[0,hz,0]-nn*.03,B_+[0,hz,0]-nn*.03,B_+[0,hz,0]+nn*.03,A_+[0,hz,0]+nn*.03]);T=np.array([[0,1,2],[0,2,3]]);T=T[:,::-1] if np.cross(V[1]-V[0],V[2]-V[0])[1]<0 else T;O.add('dt_col',V,np.tile(up,(4,1)),cu(col),T,at=p)
                    c2=(prev[1]+p)/2;K.hit(c2,(z+prev[2])/2,.08,h);K.n['fence m '+kind]+=l
            prev=(b,p,z,dist)
    sd=lambda k,q:(lambda r,p:(lambda i:1 if (p-r['P'][i])@r['n'][i]>0 else -1)(cKDTree(r['P']).query(p)[1]))(M[k],XY(*q))
    HD=json.load(open(f'{D}/hand.json'))                                                                         # read by eye off the street pictures: which side, from where to where
    for q in HD.get('fences',[]): fence(q['k'],q['a'],q['b'],sd(q['k'],q['side']),q['off'],q['kind'],q['col'])
    # brown brick garden wall with pillars and stone caps, east side of Northwestern Avenue
    R_=json.load(open('data/expand/route_buildings.json'));near96=next((b for b in R_ if b['id']==str(HD.get('gardenwall'))),None)
    if near96:
        c=np.array(near96['c']);k=min((33,34,36),key=lambda k:cKDTree(M[k]['P']).query(c)[0]);r=M[k];i=cKDTree(r['P']).query(c)[1];s=r['s'][i];sg=1 if (c-r['P'][i])@r['n'][i]>0 else -1;prev=None
        for j,a in enumerate(np.arange(s-19,s+19,3.8)):
            q=stand(k,a,sg,4.2)
            if q is None: prev=None;continue
            p,d,z=q;b=np.array([p[0],z,-p[1]]);K.box(b+[0,.75,0],d,.24,.24,.85,BRICK);K.box(b+[0,1.64,0],d,.29,.29,.05,STONE);K.hit(p,z,.28,1.6)
            if prev is not None and np.linalg.norm(p-prev[1])<4.6:
                m=(b+prev[0])/2;f=np.array([p[1]-prev[1][1],-(p[0]-prev[1][0])]);l=np.linalg.norm(f);K.box(m+[0,.5,0],f/l,.12,l/2,.62,BRICK);K.box(m+[0,1.16,0],f/l,.17,l/2,.04,STONE);[K.hit(prev[1]+(p-prev[1])*u,z,.2,1.2) for u in(.25,.5,.75)]
            prev=(b,p);K.n['garden wall pieces']+=1
    # ---- car parks beside the two shopping roads: lamps on concrete feet
    rt=unary_union([LineString(M[k]['P'][::3]) for k in(26,28,29,30,31,32,34,36)]+[LineString(M[11]['P'][::3])]).buffer(150);prepare(rt);nb=unary_union([PO[i].buffer(1.) for i in big]);prepare(nb)
    put=[];lots=unary_union([PO[i] for i in range(len(A)) if (A[i]['name'] or '').startswith('Walmart')]).buffer(12.);prepare(lots)          # the big store has its own lamps
    for x in osm():
        if x['type']!='way' or x.get('tags',{}).get('service')!='parking_aisle': continue
        l=LineString(geo(x))
        if l.length<18 or not rt.intersects(l): continue
        for a in np.arange(9,l.length-6,30.):                                                                   # between two rows of bays, about 8 m from the middle of the aisle
            p0,p1=np.array(l.interpolate(a).coords[0]),np.array(l.interpolate(a+1).coords[0]);f=p1-p0;f/=max(np.linalg.norm(f),1e-6);n=np.array([f[1],-f[0]])
            for o in(8.2,-8.2,9.5,-9.5):
                p=p0+n*o
                if contains_xy(rt,*p) and contains_xy(R,*p) and not contains_xy(nb,*p) and not contains_xy(pave,*p) and not contains_xy(lots,*p) and not contains_xy(bl,*p) and all(np.linalg.norm(p-q)>27 for q in put):
                    z=float(surf([p])[0])
                    if np.isfinite(z): put.append(p);lamp(p,n,z,'lot')
                    break
    # ---- flags at the fire station on Newman Road and at one restaurant and one bank on Sagamore Parkway
    F=np.zeros((128,256,3));F[:]=(240,238,232)
    for i in range(0,13,2): F[int(i*128/13):int((i+1)*128/13)]=(178,34,48)
    F[:69,:102]=(48,54,104)
    for y in range(9):
        for x_ in range(6 if y%2==0 else 5): c=(6+y*7,9+x_*17+(8 if y%2 else 0));F[c[0]-2:c[0]+2,c[1]-2:c[1]+2]=(240,238,232)
    O.mat('dt_flag',O.tex('dt_flag.dds',Image.fromarray(F.astype('u1'))),mesh=far(420.),ksAmbient=.45,ksDiffuse=.4)
    for la,lo in HD.get('flags',[]):
        p=free(pave,XY(la,lo),np.array([.5,-.86]),14.)
        if p is None or contains_xy(bl,*p): continue
        z=float(surf([p])[0]);b=np.array([p[0],z,-p[1]]);K.tube(b-[0,.2,0],b+[0,8.5,0],.06,.03,6,STEEL);K.hit(p,z,.1,3.);w=np.array([.95,0,.3]);x_=np.linspace(0,1,7);V=[];
        for y in(8.35,7.35): V+=[b+w*1.9*a+[0,y-.12*a,0]+np.array([-.3,0,.95])*.12*np.sin(a*7) for a in x_]
        V=np.array(V);i=np.arange(6);T=np.vstack([np.column_stack([i,i+1,7+i]),np.column_stack([i+1,8+i,7+i])]);U=np.vstack([np.column_stack([x_,np.zeros(7)]),np.column_stack([x_,np.ones(7)])]);nn=np.cross(V[1]-V[0],V[7]-V[0]);nn/=np.linalg.norm(nn);O.add('dt_flag',V,np.tile(nn,(14,1)),U,T,at=p);O.add('dt_flag',V,np.tile(-nn,(14,1)),U,T[:,::-1],at=p);K.n['flags']+=1
    pickle.dump(K.solid,open(f'{OUTL}/detail_solids.pkl','wb'));say(dict(K.n),'solid posts',len(K.solid));O.save('detail')
if __name__=='__main__': main()
