"""Ground, roads, far land and water of the countryside as model pieces. Pictures: 1024 px per 512 m square, summer colours by land cover, shaped by the real relief and the patterns of the aerial photo; close-up grain from CC0 textures.
-> build/land/ground_<part>.pkl (textures, materials, meshes), joined by land_merge.py"""
from land_mesh import *
import skin as SK,roadmat as RM
from kn5write import KN5,Batch,dds
from PIL import ImageDraw
import inspect,hashlib
from concurrent.futures import ProcessPoolExecutor as PP
from scipy.ndimage import zoom,uniform_filter as UF
CL=512;MG=4.;TX=1024;OUTL='build/land';XSPLIT=-5200          # east of this line = bypass.kn5, west of it = country.kn5
part=lambda x:'bypass' if x>=XSPLIT else 'country'
_n={}
def wn(x,y,s,seed):
    """smooth noise fixed to the map; s = size of the spots in metres"""
    if (s,seed) not in _n: r=np.random.default_rng(seed*977+int(s*10));a=GF(r.normal(size=(1024,1024)).astype('f4'),4,mode='wrap');_n[s,seed]=a/a.std()
    a=_n[s,seed];return MC(a,[np.mod(np.asarray(y)*4/s,1024),np.mod(np.asarray(x)*4/s,1024)],order=1,mode='grid-wrap')
COL=np.array([(100,112,60),(84,78,54),(88,103,51),(91,96,56),(180,150,92),(95,120,62),(124,130,74),(58,62,48),(120,116,108),(138,134,126),(86,130,60),(94,146,72),(214,200,160),(112,126,66)],'f4')
ROUGH=np.array([.3,1,.8,.8,.7,0,.85,.6,0,0,0,0,0,.55],'f4');HARD=np.array([0,0,0,0,0,0,0,.2,1,1,0,0,.6,0],'f4')
def under(X,Y): return np.clip(.50+.30*wn(X,Y,4.,31)+.34*wn(X,Y,17.,32)+.16*wn(X,Y,70.,33),0,1)          # share of green undergrowth on the floor of the woods
def colour(cls,X,Y,ph,rel,wash=1.):
    """cls: weights (…,14); ph: photo brightness against its surroundings; rel: height against its surroundings, m"""
    c=cls@COL;gr=cls[...,[0,4,5,6,10,11,13]].sum(-1);dry=np.clip(.5*wn(X,Y,46.,1)+.35*wn(X,Y,150.,2)+.25*wn(X,Y,11.,3)-.25*np.clip(-rel*3,0,2)+.2*np.clip(rel*2,0,1.5),-1.2,1.8)
    k=(cls[...,6]*.9+cls[...,13]*.7+cls[...,5]*.48+cls[...,4]*.3)[...,None]*np.clip(dry,0,2)[...,None]*.42;c=c*(1-k)+np.array((158,144,92),'f4')*k
    ug=(cls[...,1]*under(X,Y)*.8)[...,None];c=c*(1-ug)+np.array((86,102,50),'f4')*ug
    m=1+gr*(.06*wn(X,Y,24.,4)+.05*wn(X,Y,5.5,5)+.045*wn(X,Y,85.,6))+cls[...,1]*(.10*wn(X,Y,6.,7)+.08*wn(X,Y,18.,8))+cls[...,9]*(.05*wn(X,Y,9.,9)+.05*wn(X,Y,3.,10));m=m*np.clip(ph,.72,1.32)**(.55*wash)*(1+np.clip(rel*.10,-.13,.07));return np.clip(c*m[...,None],0,255)
def weights(X,Y,c=2.):
    """class shares at points, borders a little ragged as in nature"""
    a=grid('cls');jx,jy=1.6*wn(X,Y,7.,11),1.6*wn(X,Y,7.,12);i=np.clip(((Y+jy-W[2])/c).astype(int),0,a.shape[0]-1);j=np.clip(((X+jx-W[0])/c).astype(int),0,a.shape[1]-1);v=a[i,j];o=np.eye(14,dtype='f4')[v];return GF(o,(1.5,1.5,0))
def cell_pic(ij):
    i,j=ij;x,y=i*CL-MG,j*CL-MG;s=CL+2*MG;t=(np.arange(TX)+.5)/TX*s;X,Y=np.meshgrid(x+t,y+s-t);p=np.column_stack([X.ravel(),Y.ravel()]);w=weights(X,Y);q=at('photo',p).reshape(TX,TX,3).astype('f4');L=q.mean(2);L=np.where(L<4,110,L);ph=GF(L,1.)/np.maximum(GF(L,45),1);g=bare(p).reshape(TX,TX).astype('f4');rel=g-GF(g,14)
    c=colour(w,X,Y,ph,rel);hard=w[...,8]+w[...,9]                                          # yards, lots and drives keep the real brightness of the photo
    pv=np.clip(GF(L,.8)*1.12,92,196)[...,None]*np.array((1.0,.985,.95),'f4');c=c*(1-hard[...,None]*.85)+pv*hard[...,None]*.85
    m=np.stack([1-(r:=w@ROUGH-w[...,1]*under(X,Y)*.75)-(h:=np.clip(w@HARD,0,1)),h,r],2).clip(0,1);m/=m.sum(2,keepdims=True);return ij,dds(Image.fromarray(c.astype('u1'))),dds(Image.fromarray((m*255).astype('u1')).resize((512,512),Image.BOX))
def cached(name,fns,make,*src):
    """keeps slow pictures until their code or their input changes"""
    k=hashlib.md5((''.join(inspect.getsource(f) for f in fns)+COL.tobytes().hex()+ROUGH.tobytes().hex()+HARD.tobytes().hex()+''.join(str(os.path.getmtime(f)) for f in src)).encode()).hexdigest()[:12];f=f'{OUTL}/cache_{name}_{k}.pkl'
    if not os.path.exists(f):
        for o in glob.glob(f'{OUTL}/cache_{name}_*.pkl'): os.remove(o)
        pickle.dump(make(),open(f,'wb'))
    return pickle.load(open(f,'rb'))
def far_pic(n=4096):
    """the land to the horizon in one picture"""
    import land_class as LCC
    b=(-18600,-6600,3600,8600);w,h=n,int(n*(b[3]-b[1])/(b[2]-b[0]));h=h//4*4;X,Y=np.meshgrid(b[0]+(np.arange(w)+.5)/w*(b[2]-b[0]),b[3]-(np.arange(h)+.5)/h*(b[3]-b[1]));p=np.column_stack([X.ravel(),Y.ravel()]);C=LCC.crops();lut=np.full(256,6,'u1');[lut.__setitem__(a,v) for a,v in LCC.CDL.items()];cd=lut[np.concatenate([LCC.crop_at(p[k:k+2000000],C) for k in range(0,len(p),2000000)])].reshape(h,w)
    o=GF(np.eye(14,dtype='f4')[cd],(1.4,1.4,0));fp=Image.open(f'{PH}/far.jpg').convert('RGB');q=merc(p);from get_photo import FAR as F_,merc_box
    B_=merc_box(*F_);a=np.asarray(fp).astype('f4').mean(2);L=MC(a,[(B_[3]-q[:,1])/(B_[3]-B_[1])*a.shape[0]-.5,(q[:,0]-B_[0])/(B_[2]-B_[0])*a.shape[1]-.5],order=1,mode='nearest').reshape(h,w);ph=L/np.maximum(GF(L,14),1);cc=COL.copy();cc[1]=(56,78,38);cc[8]=(150,146,138)
    c=o@cc;br=np.clip((L-140)/60,0,1)*o[...,5];c=c*(1-br[...,None]*.6)+np.array((168,164,156),'f4')*br[...,None]*.6                       # roofs and pavement of the towns shine through
    c*=(np.clip(ph,.7,1.35)**.6*(1+.04*wn(X,Y,90.,21)+.05*wn(X,Y,400.,22)+.03*wn(X,Y,30.,23)))[...,None];return b,dds(Image.fromarray(np.clip(c,0,255).astype('u1')))
# ---- road surfaces: one picture across the road (left edge to right edge), 48 m long
def strip(kind,seed,W_=1024,H_=4096,width=8.6,L_=48.):
    r=np.random.default_rng(seed);d=((np.arange(W_)+.5)/W_-.5)*width;v=(np.arange(H_)+.5)/H_*L_
    def nz(sx,sy): a=GF(r.normal(size=(H_//4,W_//4)).astype('f4'),(sy/(L_/H_*4),sx/(width/W_*4)),mode='wrap');return zoom(a/a.std(),4,order=1)[:H_,:W_]
    base=dict(asph=(146,143,136),asph2=(134,132,127),chip=(172,167,154),conc=(182,176,162),lanes=(134,132,127),minor=(156,152,142),gravel=(150,142,124),path=(104,101,95),shoulder=(190,185,174))[kind];c=np.ones((H_,W_),'f4');lane=width/2 if kind not in('conc','shoulder','path','lanes') else width
    hw=width/2;tr=np.zeros(W_,'f4');cen=[-hw/2,hw/2] if lane<width else [0.]
    for m in cen:
        for s in(-.86,.86): tr+=np.exp(-((d-m-s)/.33)**2)
        tr+=-.35*np.exp(-((d-m)/.30)**2) if kind in('conc','lanes') else .55*np.exp(-((d-m)/.28)**2)
    c*=1-({'asph':.085,'asph2':.09,'lanes':.085,'chip':.12,'conc':.075,'minor':.05,'gravel':-.10,'path':.0,'shoulder':.02}[kind])*tr[None]*(1+.35*nz(.4,5));c*=1+.035*nz(.5,2.)+.03*nz(2.,6.)+.02*nz(.12,.12)
    dark=np.zeros((H_,W_),'f4');im=Image.new('L',(W_,H_),0);D_=ImageDraw.Draw(im);px,py=W_/width,H_/L_
    def crack(x,y,dx,dy,n,w,f):
        P_=[(x,y)]
        for _ in range(n): x+=dx+r.normal()*.05;y+=dy+r.normal()*.05;P_.append((x,y))
        for o in(-L_,0,L_): D_.line([((a+hw)*px,(b+o)*py) for a,b in P_],fill=f,width=max(1,int(w*px)),joint='curve')
    if kind in('asph','asph2'):
        for _ in range(9): y=r.uniform(0,L_);s=r.choice([-1,1]);crack(-hw*s,y,.16*s,r.normal()*.015,int(r.uniform(.3,1.)*width/.16),.012,int(r.uniform(110,190)))
        for _ in range(5): crack(r.choice([-hw+.5,hw-.5,0,-hw/2,hw/2])+r.normal()*.15,r.uniform(0,L_),0,.22,int(r.uniform(10,40)),.012,150)
        for _ in range(34 if kind=='asph' else 5): s=r.choice([-1,1]);crack(r.uniform(-hw,hw),r.uniform(0,L_),.20*s*r.random(),.20*r.choice([0,1]),int(r.uniform(6,30)),.05,235)                     # tarred cracks
    if kind=='lanes':
        D_.line([(0,0),(0,H_)],fill=120,width=2)
        for _ in range(7): s=r.choice([-1,1]);crack(-hw*s,r.uniform(0,L_),.16*s,r.normal()*.015,int(r.uniform(.4,1.)*width/.16),.012,int(r.uniform(110,180)))
    if kind=='conc':
        for y in np.arange(0,L_-.1,L_/9): D_.line([(0,y*py),(W_,y*py)],fill=170,width=2)
        D_.line([(0,0),(0,H_)],fill=120,width=2)
    if kind=='shoulder':
        for y in np.arange(0,L_-.1,L_/9): D_.line([(0,y*py),(W_,y*py)],fill=110,width=2)
    if kind=='minor':
        for y in np.arange(0,L_-.1,6.): D_.line([(0,y*py),(W_,y*py)],fill=130,width=2)
        D_.line([(W_//2,0),(W_//2,H_)],fill=120,width=2)
        for _ in range(8): crack(r.uniform(-hw,hw),r.uniform(0,L_),r.normal()*.1,.14,int(r.uniform(6,24)),.012,130)
    dark=GF(np.asarray(im).astype('f4')/255,.6);c*=1-.62*dark
    if kind in('asph','asph2','chip','minor'):                                          # crumbled, dusty edges
        e=np.clip(1-(hw-abs(d))/np.maximum(.34+.16*nz(.3,1.2),.06),0,1);c=c*(1-.18*e);
    else: e=np.zeros((H_,W_),'f4')
    a=np.array(base,'f4')[None,None]*c[...,None];a=a*(1-.55*e[...,None])+np.array((134,124,100),'f4')*.55*e[...,None]
    if kind=='gravel': g=np.exp(-(d/.55)**2)*np.clip(.55+.4*nz(.4,1.5),0,1);a=a*(1-g[...,None]*.6)+np.array((104,112,64),'f4')*g[...,None]*.6            # grass in the middle
    return dds(Image.fromarray(np.clip(a,0,255).astype('u1')))
def strip1(a): k,sd=a;return strip(k,sd,width=3.66 if k in('conc','shoulder','lanes') else 3.4 if k in('gravel','path') else 8.6 if k!='minor' else 7.5,W_=512 if k in('conc','shoulder','lanes','gravel','path') else 1024)
def edge_strip(n=512,h=2048,w=1.5,L_=12.):
    """gravel and dust along the road edge, ragged on both sides"""
    r=np.random.default_rng(8);g=np.asarray(Image.open('data/cc0/Gravel041/'+next(f for f in os.listdir('data/cc0/Gravel041') if f.endswith('_Color.jpg'))).convert('RGB').resize((n,n))).astype('f4');g=np.tile(g,(h//n,1,1));g=g/g.mean((0,1))*np.array((122,114,94),'f4');x=(np.arange(n)+.5)/n*2-1
    def nz(sx,sy): a=GF(r.normal(size=(h//2,n//2)).astype('f4'),(sy,sx),mode='wrap');return zoom(a/a.std(),2,order=1)
    lim=.34+.13*nz(400,26)+.09*nz(9,7);a=np.clip((lim-np.where(x<0,abs(x)*1.9,abs(x))+.12*nz(2,2))*5,0,1);return dds(Image.fromarray(np.dstack([g.clip(0,255),a*235]).astype('u1'),'RGBA'))
def seams(q,z,tri,lab,A,PO,snap=.12):
    """cuts the road triangles along the edge of the more important road, so two surfaces meet in a clean line; the ground keeps its shape and neighbours share the new corners"""
    import shapely as sh
    q=q.copy();z=z.copy();tri=tri.copy();lab=lab.copy();done=lab<=0;n0=len(tri);C=q[tri].mean(1);RM_=float(np.hypot(*(q[tri]-C[:,None]).transpose(2,0,1)).max());say('largest triangle %.1f m'%RM_)
    for i in np.argsort([-r['rank'] for r in A],kind='stable'):
        g=PO[i]
        if g.is_empty: continue
        b=g.bounds;c=C;k=np.where(~done&(c[:,0]>b[0]-20)&(c[:,0]<b[2]+20)&(c[:,1]>b[1]-20)&(c[:,1]<b[3]+20))[0]
        if not len(k): continue
        u=np.unique(tri[k]);P=sh.points(q[u]);sh.prepare(g);d=sh.distance(P,g.boundary);d=np.where(d<snap,0,np.where(sh.contains(g,P),d,-d));f=np.zeros(len(q));f[u]=d
        e=np.sort(np.vstack([tri[k][:,[0,1]],tri[k][:,[1,2]],tri[k][:,[2,0]]]),axis=1);e=e[f[e[:,0]]*f[e[:,1]]<0]
        if len(e):
            e=np.unique(e,axis=0);t=(f[e[:,0]]/(f[e[:,0]]-f[e[:,1]]))[:,None];new=len(q)+np.arange(len(e));q=np.vstack([q,q[e[:,0]]*(1-t)+q[e[:,1]]*t]);z=np.r_[z,z[e[:,0]]*(1-t[:,0])+z[e[:,1]]*t[:,0]]
            B=10**8;key=e[:,0].astype('i8')*B+e[:,1];o=np.argsort(key);key=key[o];new=new[o];mg=21+3*RM_;nb=np.where((c[:,0]>b[0]-mg)&(c[:,0]<b[2]+mg)&(c[:,1]>b[1]-mg)&(c[:,1]<b[3]+mg))[0];tn=tri[nb];x=np.sort(np.stack([tn[:,[0,1]],tn[:,[1,2]],tn[:,[2,0]]],1),axis=2);kk=x[...,0].astype('i8')*B+x[...,1];j=np.searchsorted(key,kk).clip(0,len(key)-1);m=np.where(key[j]==kk,new[j],-1);wi=np.where((m>=0).any(1))[0];w=nb[wi];m=m[wi];add=[];al=[];ad=[];keep=np.ones(len(tri),bool);keep[w]=False
            for a,h in zip(w,m):
                T=tri[a];r=[]                                                          # walk round the triangle with the new corners put in; cut into triangles without thin ones
                for s_ in range(3): r+=[int(T[s_])]+([int(h[s_])] if h[s_]>=0 else [])
                nw={v for v in h if v>=0};out=[]
                if len(nw)==1: v=next(iter(nw));y=r.index(v);r=r[y:]+r[:y];out=[(r[0],r[1],r[2]),(r[0],r[2],r[3])]
                elif len(nw)==2:
                    y=next(y for y in range(5) if r[y] in nw and r[(y+2)%5] in nw);r=r[y:]+r[:y];out=[(r[0],r[1],r[2])];L=lambda a_,b_:np.hypot(*(q[a_]-q[b_]));out+=[(r[0],r[2],r[3]),(r[0],r[3],r[4])] if L(r[0],r[3])<L(r[2],r[4]) else [(r[2],r[3],r[4]),(r[2],r[4],r[0])]
                else: out=[(r[0],r[1],r[5]),(r[1],r[2],r[3]),(r[3],r[4],r[5]),(r[1],r[3],r[5])]
                add+=out;al+=[lab[a]]*len(out);ad+=[done[a]]*len(out)
            ad_=np.array(add,tri.dtype);tri=np.vstack([tri[keep],ad_]);C=np.vstack([C[keep],q[ad_].mean(1)]);lab=np.r_[lab[keep],np.array(al,lab.dtype)];done=np.r_[done[keep],np.array(ad,bool)]
        c=C;k=np.where(~done&(c[:,0]>b[0])&(c[:,0]<b[2])&(c[:,1]>b[1])&(c[:,1]<b[3]))[0];done[k[contains_xy(g.buffer(.03),c[k,0],c[k,1])]]=True
    say('seams: triangles',n0,'->',len(tri));return q,z,tri,lab
def main():
    M=np.load(f'{D}/mesh.npz');S=pickle.load(open(f'{D}/shapes.pkl','rb'));rd=pickle.load(open(f'{D}/roads.pkl','rb'));A=rd['main']+rd['side'];say('loaded');q,z,tri,lab=seams(M['q'],M['z'],M['tri'],M['lab'],A,S['P']);V=np.column_stack([q[:,0],z,-q[:,1]])
    fn=np.cross(V[tri[:,1]]-V[tri[:,0]],V[tri[:,2]]-V[tri[:,0]]);N=np.zeros_like(V);[np.add.at(N,tri[:,i],fn) for i in range(3)];N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;cen=q[tri].mean(1);cx,cy=np.floor(cen[:,0]/CL).astype(int),np.floor(cen[:,1]/CL).astype(int)
    os.makedirs(OUTL,exist_ok=True);T={'bypass':{},'country':{}};MT={'bypass':{},'country':{}};ME={'bypass':[],'country':[]}
    none=dds(Image.new('RGB',(16,16),(0,0,0)));det={'d_grass.dds':SK.cc('Grass004'),'d_pave.dds':None};gd=lambda a,k,hp,col,**kw:RM.grain(a,k,hp,col,**kw);D_={'d_grass.dds':gd('Grass004',1.1,.08,.5,sharp=.4),'d_gravel.dds':gd('Gravel041',1.2,.06,.4,sharp=.4),'d_rough.dds':gd('Ground037',1.35,.07,.55,sharp=.5),**{k:v for k,v in RM.details().items()}}
    for p in T: T[p].update(D_);T[p]['d_none.dds']=none;T[p].update({'m_r.dds':dds(Image.new('RGB',(16,16),(255,0,0))),'m_g.dds':dds(Image.new('RGB',(16,16),(0,255,0))),'m_b.dds':dds(Image.new('RGB',(16,16),(0,0,255)))})
    def put(p,name,mat,sel,uvf,**kw):
        """triangles -> meshes under the 65,000 corner limit"""
        s=tri[sel]
        for i in range(0,len(s),20000): u,ix=np.unique(s[i:i+20000],return_inverse=True);ME[p].append((f'{name}_{i//20000}' if len(s)>20000 else name,mat,V[u].astype('f4'),N[u].astype('f4'),np.asarray(uvf(u),'f4'),ix.reshape(-1,3).astype('u2'),kw))
    from concurrent.futures import ProcessPoolExecutor as PP
    import land_kit as LK
    NEAR_=2600.
    def sheets(b,big=1536.,ng=24):
        """the same ground seen from beyond 2.6 km: squares of 1.5 km on a 64 m grid, a little lower than the lowest real ground nearby so it stays hidden while the real one is drawn; colours from the picture of the distance"""
        from scipy.ndimage import minimum_filter as MNF
        Rb=S['R'].buffer(20);prepare(Rb);B_=S['R'].bounds;d=big/ng;n=0
        for i in range(int(np.floor(B_[0]/big)),int(np.floor(B_[2]/big))+1):
            for j in range(int(np.floor(B_[1]/big)),int(np.floor(B_[3]/big))+1):
                f=np.arange(-2,2*ng+3)*d/2;X,Y=np.meshgrid(i*big+f,j*big+f);P=np.column_stack([X.ravel(),Y.ravel()]);h=LK.surf(P);ok=np.isfinite(h)
                if ok.sum()<4: continue
                h=np.where(ok,h,1e6).reshape(X.shape);H=MNF(h,3)[2:-2:2,2:-2:2];x=i*big+np.arange(ng+1)*d;y=j*big+np.arange(ng+1)*d;X,Y=np.meshgrid(x,y);P=np.column_stack([X.ravel(),Y.ravel()]);good=(H<1e5);in_=contains_xy(Rb,P[:,0],P[:,1]).reshape(H.shape)&good;H=np.where(good,H,np.nan)
                qd=(in_[:-1,:-1]|in_[1:,:-1]|in_[:-1,1:]|in_[1:,1:])&good[:-1,:-1]&good[1:,:-1]&good[:-1,1:]&good[1:,1:]
                if not qd.any(): continue
                H=np.where(good,H,0.)-.8;gy,gx=np.gradient(H,d);nn=np.dstack([-gx,np.ones_like(H),gy]).reshape(-1,3);nn/=np.linalg.norm(nn,axis=1)[:,None];k=np.arange((ng+1)**2).reshape(ng+1,ng+1);a_,b_,c_,d_=k[:-1,:-1][qd],k[:-1,1:][qd],k[1:,1:][qd],k[1:,:-1][qd];t=np.vstack([np.column_stack([a_,b_,c_]),np.column_stack([a_,c_,d_])]);u,ix=np.unique(t,return_inverse=True);V_=np.column_stack([P[:,0],H.ravel(),-P[:,1]])[u]
                ME[part((i+.5)*big)].append((f'gfar_{i}_{j}','far_land',V_.astype('f4'),nn[u].astype('f4'),np.column_stack([(P[u,0]-b[0])/(b[2]-b[0]),(b[3]-P[u,1])/(b[3]-b[1])]).astype('f4'),ix.reshape(-1,3).astype('u2'),dict(near=1850.,sphere=((i+.5)*big,float(np.median(V_[:,1])),-(j+.5)*big),shadow=False)));n+=1
        say('far squares',n)
    gsel=lab==0;cells=np.unique(np.column_stack([cx[gsel],cy[gsel]]),axis=0);say('squares',len(cells));GM=dict(ksAmbient=.40,ksDiffuse=.40,multR=.62,multG=.45,multB=.36,magicMult=1.85)
    todo=[tuple(map(int,c)) for c in cells]
    def paint():
        with PP(int(os.environ.get('JOBS',5))) as ex: return list(ex.map(cell_pic,todo,chunksize=4))
    for (i,j),a,m in cached('cells',(cell_pic,colour,weights,wn,under),paint,f'{D}/cls.npy',f'{D}/mesh.npz'):
            p=part((i+.5)*CL);n=f'land_{i}_{j}';T[p][n+'.dds']=a;T[p]['m_'+n+'.dds']=m;MT[p][n]=(n,[n+'.dds','m_'+n+'.dds','d_grass.dds','d_gravel.dds','d_rough.dds','d_none.dds'],'ksMultilayer',GM);s=CL+2*MG;uf=lambda x,y,i=i,j=j:np.column_stack([(x-i*CL+MG)/s,1-(y-j*CL+MG)/s]);m_=gsel&(cx==i)&(cy==j);put(p,f'1GRASS_{n}',n,m_,lambda u:uf(q[u,0],q[u,1]),far=NEAR_,sphere=((i+.5)*CL,float(np.median(z[tri[m_]])),-(j+.5)*CL))
    say('ground painted')
    # roads: every triangle belongs to the highest ranked road there; its picture runs along that road
    KIND={'conc':('conc',3),'shoulder':('shoulder',9),'asph':('asph',1),'asph2':('asph2',2),'chip':('chip',4),'minor':('minor',5),'gravel':('gravel',6),'path':('path',7),'lanes':('lanes',10)};RP=dict(ksAmbient=.40,ksDiffuse=.40,ksSpecular=.05,ksSpecularEXP=18.,magicMult=1.5,**RM.MUL);GRAIN={'conc':'m_b.dds','shoulder':'m_b.dds','minor':'m_b.dds','asph':'m_r.dds','asph2':'m_g.dds','chip':'m_r.dds','path':'m_g.dds','gravel':'m_r.dds','lanes':'m_g.dds'}
    def surf():
        with PP(4) as ex: return dict(zip(KIND,ex.map(strip1,KIND.values())))
    ST_=cached('strips',(strip,strip1),surf)
    for k in KIND:
        t=ST_[k]
        for p in T: T[p][f'road_{k}.dds']=t;MT[p][f'road_{k}']=(f'road_{k}',[f'road_{k}.dds',GRAIN[k],'d_road_old.dds','d_road_new.dds','d_road_conc.dds' if k!='gravel' else 'd_gravel.dds','d_none.dds'],'ksMultilayer',RP)
    rs=np.where(lab>0)[0];own=np.full(len(tri),-1);PO=S['P'];c_=cen[rs];
    for i in np.argsort([r['rank'] for r in A]):
        b=PO[i].bounds;k=(c_[:,0]>b[0])&(c_[:,0]<b[2])&(c_[:,1]>b[1])&(c_[:,1]<b[3]);k=np.where(k)[0]
        if len(k): h=contains_xy(PO[i].buffer(.03),c_[k,0],c_[k,1]);own[rs[k[h]]]=i
    left=rs[own[rs]<0]
    if len(left): kd=cKDTree(np.vstack([r['P'] for r in A]));wh=np.repeat(np.arange(len(A)),[len(r['P']) for r in A]);own[left]=wh[kd.query(cen[left])[1]]
    HP_=json.load(open(f'{D}/hand.json')) if os.path.exists(f'{D}/hand.json') else {};SURF_={k for k,v in HP_.get('surface',{}).items() if v=='conc'};SURF_I=set(HP_.get('concrete_ids',[]))
    say('road triangles',len(rs),'without own road',len(left));area_={}
    for i,r in enumerate(A):
        t_=np.where(own==i)[0]
        if not len(t_): continue
        u=np.unique(tri[t_]);kd=cKDTree(r['P']);j=kd.query(q[u])[1];v=q[u]-r['P'][j];s_=r['s'][j]+(v*r['t'][j]).sum(1);o=(v*r['n'][j]).sum(1);h=r['h'][j];back=np.zeros(len(q),int);back[u]=np.arange(len(u));by=r['part']=='bypass' and r['one'];hw=r['hw']
        if by:
            jc=kd.query(cen[t_])[1];oc=((cen[t_]-r['P'][jc])*r['n'][jc]).sum(1);kind=np.where((r['h'][jc]>5.6)&((oc>r['h'][jc]-3.05)|(oc<-r['h'][jc]+1.2)),'shoulder','conc')
        elif r['group']=='main': kind=np.full(len(t_),'asph2' if hw=='primary' else 'chip' if hw in('unclassified','residential') else 'asph')
        elif r['group']=='minor': kind=np.full(len(t_),'minor' if hw=='residential' else 'asph2')
        elif r['group']=='path': kind=np.full(len(t_),'conc' if r['tags'][0].get('footway')=='sidewalk' else 'path')
        else:                                                                                # drives: light on the photo = concrete, dark = asphalt, brownish = gravel
            c0=at('photo',r['P']).mean(0);lot=r['tags'][0].get('half');kind=np.full(len(t_),'conc' if r['tags'][0]['surface']=='concrete' else 'asph2') if lot else np.full(len(t_),'gravel' if c0[0]-c0[2]>14 or r['tags'][0].get('surface') in('gravel','unpaved','dirt') or r['tags'][0]['highway']=='track' else 'minor' if c0.mean()>165 else 'asph2')
        if r['group']=='main' and not by: jc=kd.query(cen[t_])[1];kind=np.where((r['h'][jc]*2>11.2)|(r.get('more') is not None),'lanes',kind)                       # wide town-like stretches: one picture per lane, counted from the middle line
        if str(i) in SURF_ or set(np.atleast_1d(r['ids']).ravel().tolist())&SURF_I: kind=np.full(len(t_),'conc')                                         # concrete slabs seen on the photo (hand.json)
        cel=(cx[t_]+500)*10000+cy[t_]+500
        for kn in np.unique(kind):
            wtex=3.66 if kn in('conc','shoulder','lanes') else None
            for cc in np.unique(cel):
                w=t_[(kind==kn)&(cel==cc)]
                if not len(w): continue
                ii,jj=cc//10000-500,cc%10000-500;p=part((ii+.5)*CL);sf=lambda uu,wtex=wtex,kn=kn:np.column_stack([(o[back[uu]]+(0 if kn=='lanes' else h[back[uu]]-1.2))/3.66 if wtex else np.clip(.5+o[back[uu]]/(2*h[back[uu]]),0,1),(s_[back[uu]]+37.*i)/48.])
                m=np.zeros(len(tri),bool);m[w]=True;put(p,f"1{'ROAD' if r['group'] in('main','minor') else 'PAVED'}_{kn}_{i}_{ii}_{jj}",f'road_{kn}',m,sf,far=4500. if by else NEAR_,plus=1)
    say('roads')
    b,fp=cached('far',(far_pic,wn),far_pic);f=np.where(lab==-1)[0];FM=dict(ksAmbient=.40,ksDiffuse=.40,multR=.05,multG=.05,multB=.021,magicMult=1.85)
    for p in T: T[p]['far_land.dds']=fp;MT[p]['far_land']=('far_land',['far_land.dds','m_b.dds','d_grass.dds','d_gravel.dds','d_rough.dds','d_none.dds'],'ksMultilayer',FM)
    fc=np.floor(cen[f]/3000.).astype(int);fk=(fc[:,0]+50)*1000+fc[:,1]+50
    for c in np.unique(fk): m=np.zeros(len(tri),bool);m[f[fk==c]]=True;put('country',f'far_{c}','far_land',m,lambda u:np.column_stack([(q[u,0]-b[0])/(b[2]-b[0]),(b[3]-q[u,1])/(b[3]-b[1])]),shadow=False)
    sheets(b);say('distance');pickle.dump((T,MT,ME),open(f'{OUTL}/ground.pkl','wb'));print({p:(len(ME[p]),'meshes',sum(len(m[5]) for m in ME[p]),'triangles',round(sum(len(v) for v in T[p].values())/2**20),'MB pictures') for p in T});say('done')
if __name__=='__main__': main()
