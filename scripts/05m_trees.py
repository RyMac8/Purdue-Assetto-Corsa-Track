"""05m_trees.py [track folder]: does every tree stand on the ground, inside the border and outside it?"""
import sys;sys.path.insert(0,'scripts')
from common import *
import numpy as np,kn5,pickle,os
F=sys.argv[1] if len(sys.argv)>1 else 'build/final/west_lafayette';g=np.load('data/terrain.npz')['ground'];at=lambda x,y:g[(y-Y0).astype(int).clip(0,g.shape[0]-1),(x-X0).astype(int).clip(0,g.shape[1]-1)]-Z0
T=np.array(pickle.load(open('data/trunks.pkl','rb')));T=T[T[:,0]<X1-1]
from gl import Surf
import river as RV
s=Surf(np.load('data/surface.npy'))(T[:,:2]);c=RV.carve(g)[0]-Z0;s=np.where(np.isfinite(s),s,c[(T[:,1]-Y0).astype(int).clip(0,g.shape[0]-1),(T[:,0]-X0).astype(int).clip(0,g.shape[1]-1)]);d=T[:,2]-s                                        # s = the ground as built, beside walls too
b=np.abs(d)>1.5;print('trees in the last build',len(T),'| foot more than 1.5 m off the ground:',int(b.sum()),'| largest difference %.1f m'%np.abs(d).max())
for q,e in sorted(zip(T[b],d[b]),key=lambda z:-abs(z[1]))[:10]: print('   at (%d,%d) %+.1f m'%(q[0],q[1],e))
n=0
for f in('west_lafayette.kn5','freeroam.kn5'):
    if not os.path.exists(f'{F}/{f}'): continue
    K=kn5.read(f'{F}/{f}');raw=K['raw'];A=[np.frombuffer(raw,'<f4',q['nv']*11,q['v']).reshape(-1,11)[:,:3] for q in K['nodes'] if q['cls']==2 and 'bark' in K['mats'][q['mat']][0].lower()]
    if not A: continue
    A=np.vstack(A);x,y,z=A[:,0],-A[:,2],A[:,1];h=z-at(x,y);c=(np.round(x/4).astype(np.int64)+2000)*10000+np.round(y/4).astype(np.int64)+2000;u,inv=np.unique(c,return_inverse=True);mn=np.full(len(u),1e9);np.minimum.at(mn,inv,h);ct=np.bincount(inv);k=(mn>14)&(ct>80)&((u//10000-2000)*4<X1-4);n+=int(k.sum())
    print(f,'| wood points',len(A),'| 4 m spots where the wood only starts more than 14 m up:',int(k.sum()))
print('TREES IN THE AIR' if n or b.any() else 'every tree stands on the ground')
