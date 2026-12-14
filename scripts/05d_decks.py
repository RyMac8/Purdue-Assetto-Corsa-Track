"""On every bridge deck, look for ground or road poking up through the deck surface. Usage: 05d_decks.py <track folder>"""
from common import *
import sys;sys.path.insert(0,'scripts');import kn5
from scipy.spatial import cKDTree
F=sys.argv[1];k=kn5.read(f'{F}/{os.path.basename(F)}.kn5');raw=k['raw'];D=[];O=[];ON=[]
for n in k['nodes']:
    if n['cls']==2 and n['name'].startswith(('1ROAD','1GRASS','1PAVED')):
        v=np.frombuffer(raw,'<f4',n['nv']*11,n['v']).reshape(-1,11)[:,:3].astype(float);t=np.frombuffer(raw,'<u2',n['ni'],n['i']).reshape(-1,3).astype(int)
        if 'bridge' in n['name']: D.append((n['name'],v[t]))
        else: O.append(v[t]);ON+=[n['name'][1:6]]*len(t)
O=np.concatenate(O);ON=np.array(ON);C=cKDTree(O[:,:,[0,2]].mean(1))
def hgt(T,x,z):
    A,B,E=T[:,0],T[:,1],T[:,2];d=(B[:,2]-E[:,2])*(A[:,0]-E[:,0])+(E[:,0]-B[:,0])*(A[:,2]-E[:,2])
    with np.errstate(all='ignore'):
        a=((B[:,2]-E[:,2])*(x-E[:,0])+(E[:,0]-B[:,0])*(z-E[:,2]))/d;b=((E[:,2]-A[:,2])*(x-E[:,0])+(A[:,0]-E[:,0])*(z-E[:,2]))/d;c=1-a-b
    m=(a>-1e-6)&(b>-1e-6)&(c>-1e-6);return np.where(m,a*A[:,1]+b*B[:,1]+c*E[:,1],np.nan)
w=np.array([(i/6,j/6,1-(i+j)/6) for i in range(7) for j in range(7-i)])
print('deck meshes',len(D))
for nm,T in D:
    up=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1];L=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1);T=T[up>.7*L]
    P=np.einsum('ij,tjk->tik',w,T).reshape(-1,3);_,I=C.query(P[:,[0,2]],k=40);bad=[]
    for p,i in zip(P,I):
        h=hgt(O[i],p[0],p[2]);q=h-p[1];q[(q>3)|np.isnan(q)]=-9;j=q.argmax()
        if q[j]>.005: bad.append((q[j],ON[i][j],p[0],-p[2]))
    print(nm,'samples',len(P),'| poking through:',len(bad),('worst %.0f cm %s at (%.0f,%.0f)'%(max(bad)[0]*100,*max(bad)[1:])) if bad else '')
