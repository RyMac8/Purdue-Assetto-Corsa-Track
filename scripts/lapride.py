"""Ride along the lap in both lanes (1.8 m either side of the rounded driving line): height profile, vertical jolt at the speed a quick car carries there, and crests where a car would leave the road.
Usage: lapride.py <track folder> [out.npz]
jolt  = wheel-path vertical acceleration, heights smoothed over about a tyre footprint (sigma 0.5 m), at the lap speed estimate (corners.py), capped at 100 km/h
crest = whole-car scale (sigma 2 m): a car at 100 km/h leaves the road where the road falls away faster than g/v^2
lift  = a single wheel at lap speed would be unloaded completely (jolt below -1 g)"""
from common import *
import sys;sys.path.insert(0,'scripts');import kn5,corners as CN
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d as G1
F=sys.argv[1];k=kn5.read(f'{F}/{os.path.basename(F)}.kn5');raw=k['raw'];T=[];K=[]
for n in k['nodes']:
    if n['cls']==2 and n['name'].startswith(('1ROAD','1GRASS','1PAVED','1KERB')):
        v=np.frombuffer(raw,'<f4',n['nv']*11,n['v']).reshape(-1,11)[:,:3].astype(float);t=np.frombuffer(raw,'<u2',n['ni'],n['i']).reshape(-1,3).astype(int);T.append(v[t]);K+=[n['name'][1:5]]*len(t)
T=np.concatenate(T);K=np.array(K);C=cKDTree(np.column_stack([T[:,:,0].mean(1),T[:,:,2].mean(1)]))
A,B,D=T[:,0],T[:,1],T[:,2];det=(B[:,2]-D[:,2])*(A[:,0]-D[:,0])+(D[:,0]-B[:,0])*(A[:,2]-D[:,2])
def trace(p):
    q=np.column_stack([p[:,0],-p[:,1]]);_,I=C.query(q,k=160);H=[];S=[];h=None
    for (x,z),i in zip(q,I):
        a=((B[i,2]-D[i,2])*(x-D[i,0])+(D[i,0]-B[i,0])*(z-D[i,2]))/det[i];b=((D[i,2]-A[i,2])*(x-D[i,0])+(A[i,0]-D[i,0])*(z-D[i,2]))/det[i];c=1-a-b
        m=(a>-1e-3)&(b>-1e-3)&(c>-1e-3)
        if not m.any(): H.append(np.nan);S.append('hole');continue
        y=(a*A[i,1]+b*B[i,1]+c*D[i,1])[m];s=K[i][m];j=int(np.argmin(np.abs(y-h))) if h is not None else int(np.argmax(y));h=y[j];H.append(h);S.append(s[j])
    return np.array(H),np.array(S)
s1,P1,hd,cv,v1=CN.lap();L=len(s1);DX=.25;s=np.arange(0,L,DX)
_w=np.ones(19)/19;_f=lambda q:np.convolve(np.r_[q[-9:],q,q[:9]],_w,'valid');P1=np.column_stack([_f(_f(P1[:,0])),_f(_f(P1[:,1]))])   # the rounded line a car takes (the same line corners.py works out the speeds on), not the street's sharp centre line
P=np.column_stack([np.interp(s,s1,P1[:,0],period=L),np.interp(s,s1,P1[:,1],period=L)])
f=np.gradient(G1(P,8,axis=0,mode='wrap'),axis=0);f/=np.linalg.norm(f,axis=1)[:,None];r=np.column_stack([f[:,1],-f[:,0]])
v=np.minimum(np.interp(s,s1,v1,period=L),100/3.6);V100=100/3.6
out={};rows=[]
for lane,o in(('left',-1.8),('centre',0.),('right',1.8)):
    h,S=trace(P+r*o);ok=~np.isnan(h)&(S!='GRAS');h=np.interp(s,s[ok],h[ok]);out[lane]=h
    a=np.gradient(np.gradient(G1(h,.5/DX,mode='wrap'),DX),DX);g=a*v*v/9.81
    a2=np.gradient(np.gradient(G1(h,2./DX,mode='wrap'),DX),DX);crest=a2*V100**2/9.81      # -1 = the car goes light at 100 km/h
    out[lane+'_g']=g;out[lane+'_crest']=crest;out[lane+'_surf']=S
    print(f'{lane:6s} ({o:+.1f} m): off road or kerb {(~ok).mean()*100:.1f}%, |jolt|>0.4 g over {(np.abs(g)>.4).sum()*DX:.0f} m, peak {g[np.abs(g).argmax()]:+.2f} g at s {s[np.abs(g).argmax()]:.0f}, rms {np.sqrt((g**2).mean()):.2f} g; worst crest at 100 km/h {crest.min():+.2f} g at s {s[crest.argmin()]:.0f}')
    i=0;bad=np.abs(g)>.4
    while i<len(s):
        if bad[i]:
            j=i
            while j+1<len(s) and bad[j+1:j+9].any(): j+=1
            q=i+np.abs(g[i:j+1]).argmax();rows.append((s[q],lane,g[q],v[q]*3.6,crest[i:j+1].min(),s[j]-s[i]+DX,S[q]));i=j+1
        else: i+=1
    for i in np.flatnonzero((crest<-1)&(np.r_[True,crest[:-1]>=-1])): rows.append((s[i],lane,np.nan,100.,crest[i:i+40].min(),0,'CREST'))
rows.sort()
print(f'\nspots over 0.4 g (jolt at lap speed, capped 100 km/h), and crests that lift a car at 100 km/h: {len(rows)}')
print('   s(m)  lane     jolt   speed  crest@100  length  surface')
for q in rows: print(f'{q[0]:7.0f}  {q[1]:6s} {q[2]:+6.2f}  {q[3]:5.0f}   {q[4]:+6.2f}  {q[5]:5.1f} m  {q[6]}')
lift=sum(1 for q in rows if q[2]<=-1 or q[6]=='CREST');print('take-off spots (a wheel fully unloaded, or a car-scale crest at 100 km/h):',lift)
if len(sys.argv)>2: np.savez(sys.argv[2],s=s,P=P,v=v,**{k:np.asarray(x) for k,x in out.items()})
