"""Shared by the countryside parts (lines, posts, trees, houses): height of the finished surface, and a collector that turns geometry into model pieces for land_merge.py"""
from land_mesh import *
from kn5write import dds
from scipy.interpolate import LinearNDInterpolator
OUTL='build/land';XSPLIT=-5200;part=lambda x:'bypass' if x>=XSPLIT else 'country'
_s={}
def surf(p):
    """height of the finished ground or road (the triangles themselves), nan outside"""
    if 'f' not in _s:
        M=np.load(f'{D}/mesh.npz');_s['q'],_s['z'],_s['tri'],_s['lab']=M['q'],M['z'],M['tri'],M['lab'];_s['f']=Tri(M['q'],M['z'],M['tri'],M['lab'])
    return _s['f'](p)
class Tri:
    """point -> triangle by a grid of triangle boxes; exact heights on the finished mesh"""
    def __init__(s,q,z,tri,lab,c=4.):
        k=lab>=0;s.q,s.z,s.t,s.lab,s.c=q,z,tri[k],lab[k],c;P=q[s.t];lo,hi=np.floor(P.min(1)/c).astype(int),np.floor(P.max(1)/c).astype(int);n=(hi-lo+1);m=n[:,0]*n[:,1];i=np.repeat(np.arange(len(m)),m);o=np.arange(m.sum())-np.repeat(np.cumsum(m)-m,m);x=lo[i,0]+o%n[i,0];y=lo[i,1]+o//n[i,0]
        key=(x+20000)*50000+(y+20000);a=np.argsort(key,kind='stable');s.key=key[a];s.idx=i[a]
    def find(s,p):
        p=np.asarray(p,float).reshape(-1,2);k=(np.floor(p[:,0]/s.c).astype(int)+20000)*50000+(np.floor(p[:,1]/s.c).astype(int)+20000);a=np.searchsorted(s.key,k);b=np.searchsorted(s.key,k,'right');n=b-a;i=np.repeat(np.arange(len(p)),n);j=s.idx[np.repeat(a,n)+np.arange(n.sum())-np.repeat(np.cumsum(n)-n,n)];A,B,C=(s.q[s.t[j,e]] for e in range(3));v0,v1,v2=B-A,C-A,p[i]-A;d=v0[:,0]*v1[:,1]-v1[:,0]*v0[:,1];d=np.where(abs(d)<1e-12,1e-12,d);u=(v2[:,0]*v1[:,1]-v1[:,0]*v2[:,1])/d;w=(v0[:,0]*v2[:,1]-v2[:,0]*v0[:,1])/d;ok=(u>-1e-6)&(w>-1e-6)&(u+w<1+1e-6);o=np.full(len(p),-1);o[i[ok]]=j[ok];uw=np.zeros((len(p),2));uw[i[ok]]=np.column_stack([u,w])[ok];return o,uw
    def __call__(s,p):
        o,uw=s.find(p);z=s.z[s.t[o]];r=z[:,0]*(1-uw.sum(1))+z[:,1]*uw[:,0]+z[:,2]*uw[:,1];r=r.astype(float);r[o<0]=np.nan;return r
def cr2(a,b): a,b=np.asarray(a),np.asarray(b);return a[...,0]*b[...,1]-a[...,1]*b[...,0]
g3=lambda p,h:np.column_stack([np.asarray(p)[:,0],h,-np.asarray(p)[:,1]])
class Out:
    """textures, materials and geometry of one part; geometry is grouped by square and material"""
    def __init__(s,cell=256.): s.c=cell;s.T={};s.M={};s.kw={};s.d={};s.cl={};s.gy={}
    def tex(s,n,im): s.T[n]=im if isinstance(im,bytes) else dds(im);return n
    def mat(s,n,tx,shader='ksPerPixel',mesh=None,name=None,mk=None,cell=None,**pr):
        s.cl[n]=cell or s.c
        s.M[n]=(n,[tx] if isinstance(tx,str) else tx,shader,pr,mk or {});s.kw[n]=(mesh or {},name or n);return n
    def add(s,m,V,N,uv,t,at=None):
        V=np.asarray(V,'f4');p=V.mean(0) if at is None else (at[0],0,-at[1]);c_=s.cl.get(m,s.c);k=(m,int(np.floor(p[0]/c_)),int(np.floor(-p[2]/c_)));b=s.d.setdefault(k,[[],[],[],[],0]);b[0].append(V);b[1].append(np.asarray(N,'f4'));b[2].append(np.asarray(uv,'f4'));b[3].append(np.asarray(t,int)+b[4]);b[4]+=len(V)
    def save(s,name):
        ME={'bypass':[],'country':[]};n=0
        for (m,i,j),(V,N,U,T,_) in sorted(s.d.items()):
            V,N,U,T=map(np.vstack,(V,N,U,T));kw,nm=s.kw[m];cs=s.cl[m];p=part((i+.5)*cs);c=0;kw=dict(kw)
            if kw.pop('pair',False): kw['sphere']=((i+.5)*cs,s.gy.setdefault((cs,i,j),float(V[:,1].min())),-(j+.5)*cs)                 # near and far version of one square share their centre
            elif kw.get('far'): kw['plus']=1
            while len(T):
                e=len(T)
                if len(V)>60000:
                    hi=np.maximum.accumulate(T.max(1));lo=T[0].min();e=max(1,int(np.searchsorted(hi,lo+59000)))
                q=T[:e];u,ix=np.unique(q,return_inverse=True);assert len(u)<65000,(m,len(u));ME[p].append((f'{nm}_{name}_{i}_{j}'+(f'_{c}' if c or e<len(T) else ''),m,V[u],N[u],U[u],ix.reshape(-1,3).astype('u2'),kw));n+=e;T=T[e:];c+=1
        os.makedirs(OUTL,exist_ok=True);pickle.dump(({p:s.T for p in ME},{p:s.M for p in ME},ME),open(f'{OUTL}/{name}.pkl','wb'));print(name,{p:(len(ME[p]),'meshes',sum(len(x[5]) for x in ME[p]),'triangles') for p in ME},'pictures MB',round(sum(map(len,s.T.values()))/2**20,1),flush=True);return n
def tube(o,m,p0,p1,r0,r1,k=6,at=None):
    p0,p1=np.array(p0,float),np.array(p1,float);d=p1-p0;l=np.linalg.norm(d);d/=l;a=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [1.,0,0]);a/=np.linalg.norm(a);b=np.cross(d,a);th=np.linspace(0,2*np.pi,k+1);Dd=np.outer(np.cos(th),a)+np.outer(np.sin(th),b);V=np.vstack([p0+Dd*r0,p1+Dd*r1]);i=np.arange(k);F=np.vstack([np.column_stack([i,i+1,k+2+i]),np.column_stack([i,k+2+i,k+1+i])]);f=np.cross(V[F[0][1]]-V[F[0][0]],V[F[0][2]]-V[F[0][0]]);F=F[:,::-1] if f@Dd[0]<0 else F
    o.add(m,V,np.vstack([Dd,Dd]),np.column_stack([np.tile(np.linspace(0,1,k+1),2),np.r_[np.zeros(k+1),np.full(k+1,l*.5)]]),F,at=at)
def boxy(o,m,c,f,hx,hy,hz,uv=None,at=None):
    """box; f = direction (east, north) its front looks; hx half depth, hy half width, hz half height; c in game coordinates"""
    f=np.array([f[0],0,-f[1]],float);f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);u=np.array([0,1.,0]);c=np.array(c,float);Vs,Ns,Us,Ts=[],[],[],[]
    for n,a,b,h,ha,hb in((f,r,u,hx,hy,hz),(-f,-r,u,hx,hy,hz),(r,-f,u,hy,hx,hz),(-r,f,u,hy,hx,hz),(u,r,-f,hz,hy,hx),(-u,r,f,hz,hy,hx)):
        V=np.array([c+n*h-a*ha-b*hb,c+n*h+a*ha-b*hb,c+n*h+a*ha+b*hb,c+n*h-a*ha+b*hb]);T=[[0,1,2],[0,2,3]]
        if np.cross(V[1]-V[0],V[2]-V[0])@n<0: T=[[0,2,1],[0,3,2]]
        Ts.append(np.array(T)+4*len(Vs));Vs.append(V);Ns.append(np.tile(n,(4,1)));Us.append([[0,1],[1,1],[1,0],[0,0]] if uv is None else uv)
    o.add(m,np.vstack(Vs),np.vstack(Ns),np.vstack(Us),np.vstack(Ts),at=at)
def ribbon(o,m,A,B,u,v0=0.,v1=1.,N=None,two=False,at=None):
    """strip between two rows of points in game coordinates; u along, v across; faces up (or along N)"""
    A,B=np.asarray(A,float),np.asarray(B,float);n=len(A);i=np.arange(n-1);T=np.vstack([np.column_stack([i,i+1,n+i]),np.column_stack([i+1,n+i+1,n+i])]);V=np.vstack([A,B]);f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);w=np.array([0,1.,0]) if N is None else np.asarray(N,float)
    if w.ndim==1: w=np.tile(w,(n,1))
    if (f*np.vstack([w[:-1],w[1:]])).sum()<0: T=T[:,::-1]
    U=np.vstack([np.column_stack([np.full(n,v0),u]),np.column_stack([np.full(n,v1),u])]);NN=np.vstack([w,w])
    if two: T=np.vstack([T,T[:,::-1]+2*n]);V=np.vstack([V,V]);U=np.vstack([U,U]);NN=np.vstack([NN,-NN])
    o.add(m,V,NN,U,T,at=at)
def noise_tex(c,s=.05,n=64,seed=1):
    r=np.random.default_rng(seed);a=GF(r.normal(size=(n,n)),1.2,mode='wrap');a/=a.std();return Image.fromarray(np.clip(np.array(c)*(1+s*a[...,None]),0,255).astype('u1'))
