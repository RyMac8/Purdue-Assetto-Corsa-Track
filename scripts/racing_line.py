"""Ideal line for the lap: the smoothest path that stays 1.35 m off the curbs, with speeds, written in the game's own spline format."""
from common import *
import struct
from scipy.optimize import lsq_linear
from scipy.sparse import diags,eye,vstack,csr_matrix
from scipy.spatial import cKDTree
from shapely.geometry import LineString,Point
G=9.81;EDGE=1.35
def _normals(P): d=np.roll(P,-1,0)-np.roll(P,1,0);d/=np.linalg.norm(d,axis=1)[:,None];return d,np.column_stack([-d[:,1],d[:,0]])
def _even(P,step):
    q=np.vstack([P,P[:1]]);d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];n=int(round(d[-1]/step));t=np.arange(n)*d[-1]/n;return np.column_stack([np.interp(t,d,q[:,0]),np.interp(t,d,q[:,1])])
def sides(P,N,room):
    """free width to the left and right of every point"""
    L,R=np.zeros(len(P)),np.zeros(len(P))
    for i,(p,n) in enumerate(zip(P,N)):
        x=LineString([p-n*18,p+n*18]).intersection(room);g=[v for v in getattr(x,'geoms',[x]) if v.geom_type=='LineString' and v.length>.5];g=min(g,key=lambda v:v.distance(Point(*p)));t=[(np.array(c)-p)@n for c in g.coords];L[i],R[i]=max(t),-min(t)
    return L,R
def solve(lap,room,split=False):
    """lap: (n,2) points along the streets from the start line on; room: polygon a car may use; split: a barrier already keeps the two directions apart"""
    P=_even(lap,2.);k=5;w=np.ones(2*k+1)/(2*k+1);f=lambda q:np.convolve(np.r_[q[-k:],q,q[:k]],w,'valid');C=P.copy();cd,cn=_normals(C);T=cKDTree(C);n0=len(C)
    mid=[None]*n0                                                                 # where the lap uses both sides of one street: keep right of the middle
    for i in range(n0):
        j=[a for a in T.query_ball_point(C[i],9.) if min(abs(a-i),n0-abs(a-i))>60 and cd[a]@cd[i]<-.7]
        if j: a=min(j,key=lambda a:np.hypot(*(C[a]-C[i])));mid[i]=(C[a]+C[i])/2
    P=np.column_stack([f(f(P[:,0])),f(f(P[:,1]))])
    for it in range(6):
        P=_even(P,2.);d,N=_normals(P);n=len(P);L,R=sides(P,N,room);L,R=[np.min([np.roll(q,j) for j in range(-3,4)],axis=0) for q in(L,R)];hi,lo=L-EDGE,-(R-EDGE);_,kk=T.query(P,k=14);ix=[next((a for a in q if cd[a]@d[i]>.5),q[0]) for i,q in enumerate(kk)]   # the pass going the same way, not the one coming back
        for i in range(n):
            if not split and mid[ix[i]] is not None and cd[ix[i]]@d[i]>.8: hi[i]=min(hi[i],(mid[ix[i]]-P[i])@N[i]-1.25)
        bad=lo>hi-.05;m=(lo+hi)/2;lo[bad],hi[bad]=m[bad]-.03,m[bad]+.03
        D=diags([1.,-2.,1.],[-1,0,1],shape=(n,n)).tolil();D[0,n-1]=1;D[n-1,0]=1;D=csr_matrix(D);lim=8. if it<3 else 2.5;hi2,lo2=np.clip(hi,-lim*2,lim),np.clip(lo,-lim,lim*2);lo2=np.minimum(lo2,hi2-.02)
        A=vstack([D@diags(N[:,0]),D@diags(N[:,1]),eye(n)*.0015]);b=np.r_[-(D@P[:,0]),-(D@P[:,1]),np.zeros(n)];x=lsq_linear(csr_matrix(A),b,bounds=(lo2,hi2),tol=1e-9,max_iter=150,lsmr_tol='auto').x;P=P+N*x[:,None]
    return P
def finish(P,room,y,lat=1.05,brk=.95,top=62.,power=170.):
    P=_even(P,1.5);n=len(P);d,N=_normals(P);L,R=sides(P,N,room);Y=np.array([y(p) for p in P]);w=np.ones(9)/9;sm=lambda q:np.convolve(np.r_[q[-4:],q,q[:4]],w,'valid')
    Q=np.column_stack([P[:,0],Y,-P[:,1]]);st=np.roll(Q,-1,0)-Q;l=np.linalg.norm(st,axis=1);F=st/l[:,None];h=np.unwrap(np.arctan2(st[:,2],st[:,0]));c=np.diff(np.r_[h,h[0]+round((h[-1]-h[0])/(2*np.pi))*2*np.pi]);c=sm((c+np.pi)%(2*np.pi)-np.pi)/l
    grade=sm(F[:,1]);v=np.minimum(np.sqrt(lat*G/np.maximum(np.abs(c),1e-4)),top)
    for _ in range(3):
        for i in range(n): a=min(.75*G,power/max(v[i-1],5))-.0004*v[i-1]**2-G*grade[i-1];v[i]=min(v[i],np.sqrt(max(v[i-1]**2+2*a*l[i-1],9.)))
        for i in range(n-1,-1,-1): j=(i+1)%n;v[i]=min(v[i],np.sqrt(v[j]**2+2*(brk+grade[i])*G*l[i]))
    v=np.minimum(v,sm(v));acc=sm(sm((np.roll(v,-1)**2-v**2)/2/l));yl,yr=np.array([y(p+q*.8) for p,q in zip(P,N)]),np.array([y(p-q*.8) for p,q in zip(P,N)]);left3=np.column_stack([N[:,0]*1.6,yl-yr,-N[:,1]*1.6]);nn=np.cross(left3,F)*-1;nn/=np.linalg.norm(nn,axis=1)[:,None];nn*=np.sign(nn[:,1])[:,None]
    return dict(P=Q,step=l,fwd=F,curve=c,v=v,gas=np.clip(acc/(.35*G),0,1)*(acc>=-.3)+((acc>-.3)&(acc<.3))*.3*(acc<0),brake=np.clip(-acc/(brk*G),0,1)*(acc<-.8),L=L,R=R,normal=nn,camber=np.arcsin(np.clip((yl-yr)/1.6,-1,1))*np.where(c>0,1.,-1.),time=float((l/v).sum()))
def write(path,q):
    P,n=q['P'],len(q['P']);s=np.r_[0,np.cumsum(q['step'])[:-1]];a=np.zeros(n,np.dtype([('p','<f4',3),('l','<f4'),('i','<i4')]));a['p'],a['l'],a['i']=P,s,np.arange(n)
    e=np.column_stack([q['v'],np.clip(q['gas'],0,1),q['brake'],np.zeros(n),np.minimum(1/np.maximum(np.abs(q['curve']),1e-7),1e6),q['L'],q['R'],q['camber'],np.where(q['curve']>0,-1.,1.),q['normal'],q['step'],q['fwd'],np.zeros(n),q['fwd'][:,1]]).astype('<f4');assert e.shape[1]==18 and np.isfinite(e).all() and np.isfinite(P).all()
    b=struct.pack('<4i',7,n,0,0)+a.tobytes()+struct.pack('<i',n)+e.tobytes();mx,mn=P.max(0)+350,P.min(0)-350;nx,nz=int((mx[0]-mn[0])/10),int((mx[2]-mn[2])/10)   # lookup table: the ten nearest points for every 10 m square, 350 m beyond the line
    gx,gz=np.meshgrid(mn[0]+(np.arange(nx)+.5)*10,mn[2]+(np.arange(nz)+.5)*10,indexing='ij');_,k=cKDTree(P[:,[0,2]]).query(np.column_stack([gx.ravel(),gz.ravel()]),k=10);k=k.reshape(nx,nz,10).astype('<i4');cell=np.empty((nx,nz,11),'<i4');cell[...,0]=10;cell[...,1:]=k
    b+=struct.pack('<i3f3fif',1,mx[0],0,mx[2],mn[0],0,mn[2],10,10.)+struct.pack('<i',nx)+b''.join(struct.pack('<i',nz)+cell[x].tobytes() for x in range(nx));open(path,'wb').write(b);return len(b)
