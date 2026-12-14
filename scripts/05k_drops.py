"""Step 5k: places where a car can drive off a high edge. A fall of more than about 5 m breaks through the single-sheet ground in Assetto Corsa (seen in a replay), so every such edge near a street needs a rail.
05k_drops.py <track folder> [least drop m]  -> data/drops.npy (x, y, drop, height, guarded)"""
import sys,pickle,numpy as np;sys.path.insert(0,'scripts')
import kn5
from common import *
from scipy.spatial import cKDTree
from scipy.ndimage import minimum_filter,maximum_filter,label
from shapely import contains_xy,prepare
Z=np.load('data/surface.npy') if len(sys.argv)<4 else np.load(sys.argv[3]);st=(X1-X0)/(Z.shape[1]-1);lim=float(sys.argv[2]) if len(sys.argv)>2 else 2.5
R=pickle.load(open('data/shapes.pkl','rb'))['road'];near=R.buffer(14);prepare(near)
k=int(round(2./st));lo=minimum_filter(Z,2*k+1);d=Z-lo;m=d>lim;top=m&(Z>=maximum_filter(Z,2*int(round(.5/st))+1)-.25)
r,c=np.nonzero(top);x=X0+c*st;y=Y0+r*st;g=contains_xy(near,x,y);r,c,x,y=r[g],c[g],x[g],y[g]
W=[]
for f in(f'{sys.argv[1]}/west_lafayette.kn5',f'{sys.argv[1]}/freeroam.kn5',*[q for q in [f'{sys.argv[1]}/buildings.kn5'] if os.path.exists(q)]):                  # the barriers at the edge of the map are in the free roam file
  raw=open(f,'rb').read()
  for n in kn5.read(f)['nodes']:
      if n['cls']==2 and n['name'].startswith('1WALL') and 'bank' not in n['name']:
          v=np.frombuffer(raw,'<f4',n['nv']*11,n['v']).reshape(-1,11)[:,:3].astype(float);T=v[np.frombuffer(raw,'<u2',n['ni'],n['i']).reshape(-1,3)];l=np.linalg.norm(T-np.roll(T,1,1),axis=2).max(1);q=np.clip((l/.8).astype(int)+1,1,24)
          for s in np.unique(q):
              t=T[q==s];u=np.linspace(0,1,s+1);B=np.array([(a,b) for a in u for b in u if a+b<=1+1e-9]);P=t[:,0,None]*(1-B.sum(1))[None,:,None]+t[:,1,None]*B[:,0][None,:,None]+t[:,2,None]*B[:,1][None,:,None];W.append(P.reshape(-1,3))
W=np.vstack(W);t=cKDTree(W[:,[0,2]]);z=Z[r,c];ok=np.zeros(len(x),bool)
for i,nb in enumerate(t.query_ball_point(np.column_stack([x,-y]),3.)): ok[i]=any(z[i]+.3<W[j,1]<z[i]+2.5 for j in nb)
np.save('data/drops.npy',np.column_stack([x,y,d[r,c],z,ok]));L,n=label(np.isin(np.arange(Z.size),r*Z.shape[1]+c).reshape(Z.shape),np.ones((3,3)));g=L[r,c];o=[]
for i in range(1,n+1):
    q=g==i
    if q.sum()<4: continue
    o.append((round((q&~ok).sum()*st/2,1),round(float(d[r,c][q].max()),1),round(x[q].mean()),round(y[q].mean()),round(np.hypot(np.ptp(x[q]),np.ptp(y[q]))),round(float(ok[q].mean()),2)))
o.sort(reverse=True);print('grid',st,'edges',len(x),'open share %.2f'%(~ok).mean())
bad=[e for e in o if e[0]>2 and e[5]<.95];of='data/open_edges.json';O=json.load(open(of)) if os.path.exists(of) else []
if bad and 'build' in sys.argv[1]:                                                    # remembered for 08c_ramp.py, which builds a wall and railing there
    for i in range(1,n+1):
        q=(g==i)&~ok
        if q.sum()*st/2>2 and ok[g==i].mean()<.95: O+=[[round(float(a),1),round(float(b),1)] for a,b in zip(x[q][::3],y[q][::3])]
    json.dump(sorted(map(list,{tuple(p) for p in O})),open(of,'w'))
print('OPEN HIGH EDGES' if bad else 'no open high edge',len(bad))
for e in o[:26]: print('open ~%5.1f m, drop %.1f, at (%d,%d), extent %d m, guarded %.2f'%e)
