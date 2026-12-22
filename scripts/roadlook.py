"""How the roads look: age and colour of every street (from the 2023 aerial photo), and the 208 m road pictures with wheel tracks, oil, curb dirt and repairs that run along the street.
Used by skin.py (pictures) and 08b_decals.py (sharp details on top). Pictures only: nothing here touches a mesh."""
from common import *
import sys,pickle;sys.path.insert(0,'scripts')
import edges as ED
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter as GF,distance_transform_edt as EDT
from scipy.spatial import cKDTree
from shapely.geometry import LineString,box
RANK={'motorway':9,'trunk':8,'primary':7,'secondary':6,'tertiary':5,'primary_link':4,'secondary_link':4,'tertiary_link':3,'unclassified':3,'residential':2,'living_street':1,'service':0}
CONC={52040055,860684572,895146652,926649440,926649441,240897255}                                              # concrete streets: these seen on street photos, others tagged in OpenStreetMap
CACHE='data/roadlook.pkl';_I=None
def _photo(Q):
    import ground as GR
    m=merc(Q);c=np.clip(((m[:,0]-GR.M['x0'])/GR.M['px']).astype(int),0,GR.ort.shape[1]-1);r=np.clip(((GR.M['y1']-m[:,1])/GR.M['px']).astype(int),0,GR.ort.shape[0]-1);return GR.ort[r,c].astype(float)
def info():
    """per street: photo brightness, wear 0 (new, dark) .. 1 (old, bleached), concrete or not, lanes, where drivers stop"""
    global _I
    if _I is not None: return _I
    if os.path.exists(CACHE): _I=pickle.load(open(CACHE,'rb'));return _I
    W=[w for w in ways() if ED.has(w['id']) and LineString(w['g']).length>=4];cnt={};D={}
    for w in W:
        for q in w['nodes']: cnt.setdefault(q,set()).add(w['id'])
    E=__import__('ground').osm();sig=[(x['lat'],x['lon']) for x in E if x['type']=='node' and x.get('tags',{}).get('highway')=='traffic_signals'];sg=cKDTree(ll(sig)) if sig else None
    stop={x['id'] for x in E if x['type']=='node' and x.get('tags',{}).get('highway')=='stop'};hwy={w['id']:RANK.get(w['tags'].get('highway'),1) for w in W}
    for w in W:
        l=LineString(w['g']);t=w['tags'];hw=t.get('highway','');s=np.arange(1,l.length-.5,2.);P,N=ED.along(w['g'],s);a,b=ED.lr(w['id'],s);wd=float(np.median(a-b));p=_photo(np.vstack([P+N*(b+.8+(a-b-1.6)*k)[:,None] for k in np.linspace(0,1,9)]))
        L=p.mean(1);k=(L>60)&(L<215);L=L[k] if k.sum()>8 else L;m=float(np.percentile(L,60))
        one=t.get('oneway')=='yes';nl=int((t.get('lanes') or '0').split(';')[0] or 0) or (1 if one and wd<6.5 else 2);cum=np.r_[0,np.cumsum(np.hypot(*np.diff(np.array(w['g']),axis=0).T))];J=[];ST=[]
        for n_,c in zip(w['nodes'],cum):
            o=[hwy[i] for i in cnt[n_] if i!=w['id']]
            if not o: continue
            q=w['g'][w['nodes'].index(n_)];cross=[v for v in cnt[n_] if v!=w['id']];same=all(next(z for z in W if z['id']==v)['name']==w['name'] for v in cross)
            if same: continue
            J.append(float(c));signal=sg is not None and sg.query(np.array(q))[0]<28
            if signal or max(o)>hwy[w['id']] or any(v in stop for v in w['nodes']): ST.append(float(c))
        D[w['id']]=dict(L=m,len=l.length,name=w['name'],w=wd,nl=nl,one=one,rank=hwy[w['id']],conc=w['id'] in CONC or t.get('surface')=='concrete',J=J,stop=ST)
    by={}
    for i,v in D.items(): by.setdefault(v['name'],[]).append(i)
    G={w['id']:np.array(w['g']).mean(0) for w in W}
    for i,v in D.items():                                                       # neighbouring pieces of one street were laid together: share most of their tone
        q=[j for j in by[v['name']] if np.hypot(*(G[j]-G[i]))<220] if len(by[v['name']])>1 and v['name'] not in RANK else [i];u=np.array([D[j]['len'] for j in q]);v['L2']=.45*v['L']+.55*float((np.array([D[j]['L'] for j in q])*u).sum()/u.sum())
        r=np.random.default_rng(i%2**32);v['wear']=float(np.clip((v['L2']-108)/46+r.normal()*.07,0,1))
    pickle.dump(D,open(CACHE,'wb'));_I=D;return D
def lanes(v,a,b):
    """lane centres across the street and the way they are driven (+1 along the map line), for curb offsets a (left), b (right)"""
    n=v['nl'];o=[]
    for j in range(n):
        c=b+(a-b)*(j+.5)/n
        if n==2 and v['w']>8.4 and not v['one']: c=(a+b)/2+(1 if j else -1)*1.95
        o.append((c,1 if v['one'] or j<n/2 else -1))
    return o
def smooth(x,a,b): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
_N={}
def field(k):
    """periodic noise, mean 0, deviation 1"""
    if k not in _N: a=GF(np.random.default_rng(100+k).normal(size=(512,512)).astype('f4'),1.6,mode='wrap');_N[k]=(a-a.mean())/a.std()
    return _N[k]
def nz(k,u,v):
    a=field(k);i,j=np.floor(u).astype(int),np.floor(v).astype(int);f,g=(u-i).astype('f4'),(v-j).astype('f4');i%=512;j%=512;i1,j1=(i+1)%512,(j+1)%512;return (a[i,j]*(1-g)+a[i,j1]*g)*(1-f)+(a[i1,j]*(1-g)+a[i1,j1]*g)*f
def basecol(wear,conc):
    """colour of dry asphalt by age: new = near black and cool, old = bleached grey, the stones showing; concrete = pale, a little warm"""
    w=np.asarray(wear,'f4')[...,None];new,mid,old=(np.array(c,'f4') for c in((60,61,64),(87,88,88),(113,113,110)));c=np.where(w<.5,new+(mid-new)*w*2,mid+(old-mid)*(w*2-1));return np.where(np.asarray(conc)[...,None],np.array([146,142,132],'f4'),c)
def street(x,y,SK):
    """one 208 m road picture and its layer mask (R = open old surface, G = tight surface, B = concrete)"""
    TX,CH,PX=SK.TX,SK.CH,SK.PX;c=SK.ctx();GR=c['GR'];D=info();p,_,_=GR.photo(x,y,1024);L=p.mean(2);R=SK.raster(SK.near(c['rt'],c['road'],x,y),x,y);r1=R[::2,::2];t=SK.even(L,r1,9.);k=PX;world=lambda s,sd:SK.world(x,y,s,sd)
    f=lambda q:[((a-x)*k,(y+CH-b)*k) for a,b in q];here=box(x-6,y-6,x+CH+6,y+CH+6);idm=Image.new('I',(TX,TX),0);di_=ImageDraw.Draw(idm);W=[w for w in c['ways'] if w['id'] in D and LineString(w['g']).intersects(here)];W.sort(key=lambda w:(D[w['id']]['rank'],w['id']));S={}
    for n,w in enumerate(W):                                                    # bigger streets on top: a side street ends at their edge, as when they are paved
        l=LineString(w['g']);s=np.unique(np.r_[np.arange(0,l.length,1.),l.length]);P,N=ED.along(w['g'],s);a,b=ED.lr(w['id'],s);S[n]=(s,P,N,a,b)
        A,B=P+N*(a+.3)[:,None],P+N*(b-.3)[:,None]
        for i in range(len(s)-1):
            if min(A[i:i+2,0].min(),B[i:i+2,0].min())>x+CH or max(A[i:i+2,0].max(),B[i:i+2,0].max())<x or min(A[i:i+2,1].min(),B[i:i+2,1].min())>y+CH or max(A[i:i+2,1].max(),B[i:i+2,1].max())<y: continue
            di_.polygon(f([A[i],A[i+1],B[i+1],B[i]]),fill=n+1)
    I=np.asarray(idm).astype(np.int32);out=EDT(I==0,return_distances=False,return_indices=True) if (I>0).any() else None;I2=I[out[0],out[1]] if out is not None else I
    dE=EDT(R).astype('f4')/k;dO=EDT(~R).astype('f4')/k;use=dO<16.                 # everything the road meshes can show, also where the lap paves past the old edge
    wear=np.full((TX,TX),.5,'f4');conc=np.zeros((TX,TX),bool);T=np.zeros((TX,TX),'f4');O=T.copy();dirt=T.copy();stopm=T.copy();lng=T.copy();streak=T.copy();seam=T.copy();park=T.copy();jd=np.full((TX,TX),99.,'f4');tl=np.full((TX,TX),130.,'f4')
    for n,w in enumerate(W):
        m=(I2==n+1)&use
        if not m.any(): continue
        v=D[w['id']];s,P,N,a,b=S[n];r,q=np.nonzero(m);e=x+(q+.5)/k;nn=y+CH-(r+.5)/k;i=cKDTree(P).query(np.column_stack([e,nn]))[1];dx,dy=e-P[i,0],nn-P[i,1];o=dx*N[i,0]+dy*N[i,1];ss=s[i]+dx*N[i,1]-dy*N[i,0];al,bl=a[i],b[i];sd=(w['id']*7919)%997
        J=np.array(v['J']) if v['J'] else np.array([-999.]);dj=np.abs(ss[:,None]-J[None]).min(1);far=.35+.65*smooth(dj,7,15)
        st1=nz(1,ss/3.+sd,o/.16);st2=nz(2,ss/11.+sd,o/.35);st3=nz(3,ss/1.1,o/.13+sd);tr=np.zeros(len(r),'f4');oi=tr.copy();sp=tr.copy();cen=tr.copy();cl=lanes(v,al,bl);near=np.full(len(r),9.,'f4')
        for co,d in cl:
            u=o-co;wob=.10*nz(4,ss/25.+sd,np.full(len(ss),3.+co.mean() if hasattr(co,'mean') else 3.));u=u+wob;near=np.minimum(near,np.abs(u));g=np.exp(-((np.abs(u)-.82)/.27)**2);tr=np.maximum(tr,g);z=np.exp(-(u/.30)**2);oi=np.maximum(oi,z)
            if v['stop']:
                Z=np.array(v['stop']);ah=(Z[None]-ss[:,None])*d;ah=np.where(ah>5,ah,1e3).min(1);h=np.exp(-np.maximum(ah-9,0)/13.)*(ah<70)*np.exp(-(u/1.5)**4);sp=np.maximum(sp,h)
        k_=(slice(None),);T[r,q]=tr*far*(.72+.28*np.clip(st2,-1.6,1.6));O[r,q]=oi*far*np.clip(.55+.33*st1+.30*st2,0,1.5);stopm[r,q]=sp*np.clip(.62+.30*st2+.20*st1,0,1.4)*np.maximum(oi,.55*tr);streak[r,q]=.6*st1+.4*st3;park[r,q]=smooth(near,1.35,1.9)*far
        wear[r,q]=v['wear'];conc[r,q]=v['conc'];jd[r,q]=dj;tl[r,q]=v['L2'];lng[r,q]=st2
    e1,e2,m2,m3=world(.35,11),world(1.2,12),world(7.,13),world(30.,14);b2=world(2.6,18)
    local=np.clip(t/np.maximum(tl,60),.80,1.20);wv=np.clip(wear+.07*m2+.06*m3+.25*(local-1)*2,0,1);wv=GF(wv.astype('f4'),1.5);cf=GF(conc.astype('f4'),1.2)
    col=basecol(wv,np.zeros_like(conc))*(1-cf[...,None])+basecol(wv,np.ones_like(conc))*cf[...,None]
    v=(local**.55)*(1+.035*m2+.04*m3+.03*b2+.035*e2+.022*e1+.055*streak)                                   # blotches of every size, and streaks along the road
    old=smooth(wv,.25,.8);v*=1+T*(.17*(1-cf)*(.35+.65*old)+.09*(1-old)*(1-cf)-.17*cf)                        # wheels polish asphalt lighter, blacken concrete
    v*=1-np.clip(O,0,1.3)*(.27+.05*old)*(.85+.15*np.clip(m2,-1,1));v*=1-.30*np.clip(stopm,0,1.2)                # oil drips between the wheels, most where cars wait
    v*=1-.10*park*(1-cf);park=park*(dO<.4);spot=np.clip(world(.25,19)-2.1,0,1)*park;v*=1-.35*spot                               # the strips nobody drives on, with drip spots from parked cars
    fine=np.clip(world(.2,20)-2.4,0,1);v*=1-.3*fine
    # repairs, drawn along the street
    tone=Image.new('L',(TX,TX),128);edge=Image.new('L',(TX,TX));T_,E_=ImageDraw.Draw(tone),ImageDraw.Draw(edge);cj=Image.new('L',(TX,TX));CJ=ImageDraw.Draw(cj)
    for n,w in enumerate(W):
        l=LineString(w['g']);q=D[w['id']];rg=np.random.default_rng(w['id']%2**32);age=q['wear'];a_,b_=S[n][3],S[n][4]
        if q['conc']:
            s,P,N,a,b=S[n];nj=max(q['nl'],round(q['w']/3.6))
            for j in range(1,nj): CJ.line(f(P+N*(b+(a-b)*j/nj)[:,None]),fill=150,width=1)
            for u in np.arange(1.,l.length-.5,4.6): i=min(int(u),len(s)-1);CJ.line(f([P[i]+N[i]*(a[i]-.4),P[i]+N[i]*(b[i]+.4)]),fill=190,width=1)
            for _ in range(rg.poisson(l.length/60)): i=int(rg.integers(0,max(int((l.length-6)/4.6),1)));j=int(rg.integers(nj));u0=1+i*4.6;i0,i1=min(int(u0),len(s)-1),min(int(u0+4.6),len(s)-1);oo=lambda i,j:P[i]+N[i]*(b[i]+(a[i]-b[i])*j/nj);T_.polygon(f([oo(i0,j),oo(i1,j),oo(i1,j+1),oo(i0,j+1)]),fill=int(128*rg.uniform(.86,1.12)))
            continue
        for _ in range(rg.poisson(l.length/(24+75*(1-age)))):
            u=rg.uniform(1,max(l.length-1,1.1));kind=rg.random();c0,n0=(z[0] for z in ED.along(w['g'],np.array([u])));a0,b0=(float(z[0]) for z in ED.lr(w['id'],np.array([u])));d0=np.array([n0[1],-n0[0]])
            if kind<.35: ln,wd0=rg.uniform(.7,1.3),rg.uniform(.45,1.)*(a0-b0);o=b0+wd0/2 if rg.random()<.5 else a0-wd0/2
            elif kind<.45: ln,wd0=rg.uniform(12,45),(a0-b0)/2-.1;o=(a0+b0)/2+(1 if rg.random()<.5 else -1)*wd0/2                  # one lane laid again
            else: ln,wd0=rg.uniform(1.2,8.),rg.uniform(.9,max(min(3.0,(a0-b0)/2),1.));o=rg.uniform(b0+.5+wd0/2,a0-.5-wd0/2) if a0-b0-1>wd0 else (a0+b0)/2
            if ln>12: s_=np.linspace(max(u-ln/2,0),min(u+ln/2,l.length),12);P,N=ED.along(w['g'],s_);z=np.vstack([P+N*(o+wd0/2),(P+N*(o-wd0/2))[::-1]])
            else: z=[c0+n0*(o+i*wd0/2)+d0*j*ln/2 for i,j in((1,1),(1,-1),(-1,-1),(-1,1))]
            z=f(z);T_.polygon(z,fill=int(128*(rg.uniform(.66,.86) if rg.random()<.62+.3*age else rg.uniform(1.10,1.24))));E_.line(z+z[:1],fill=170,width=1)
    v*=GF(np.asarray(tone).astype('f4')/128.,.6);v*=1-.42*GF(np.asarray(edge).astype('f4')/255.,.5);v*=1-.5*cf*GF(np.asarray(cj).astype('f4')/255.,.6)
    o=col*v[...,None]
    # dirt and grit washed to the curb, thickest at the gutter, broken up along the street
    g=np.exp(-np.maximum(dE-.46,0)/(.42+.25*np.clip(lng,-1,1.5)))*R;g=g*np.clip(.62+.32*b2+.22*streak,0,1.2);o=o*(1-.34*g[...,None])+np.array([92,80,62],'f4')*(.34*g)[...,None]*.78
    gut=np.clip((.46-dE)/.10,0,1)*R;gd=np.clip(world(.8,15)*.5+.45*b2+.30,0,1);gc=np.array([146,143,135],'f4')*(1+.05*e2+.05*m2)[...,None]*(1-gd[...,None]*.42)+np.array([92,80,62],'f4')*(gd*.16)[...,None];o=o*(1-gut[...,None])+gc*gut[...,None];o*=(1-.40*np.exp(-((dE-.50)/.055)**2)*R)[...,None]
    cr=np.clip(smooth(wv,.32,.85)*.72+.34*m2+.26*b2+.12*e2-.45*T,0,1)*(1-gut)*(1-cf);bl_=np.maximum(cf,gut);q=lambda a:np.asarray(SK.img(a*255).resize((512,512),Image.BOX));M=np.dstack([q(cr),q(np.clip(1-cr-bl_,0,1)),q(bl_)]);return SK.img(o*SK.RB+SK.DITH(x,y)),Image.fromarray(M)
