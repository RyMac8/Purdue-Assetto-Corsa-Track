"""Takes trees and small props off the ground of a new building (real.py SHAPE) without replanting the rest: replanting would shuffle every other tree.
The triangles are folded to nothing in place, so file layout and every other triangle stay byte for byte.   cleartrees.py [write]"""
import sys,os,json,pickle;sys.path.insert(0,'scripts')
import numpy as np,kn5,real as RB
from scipy.spatial import cKDTree
from shapely import contains_xy,prepare
from shapely.geometry import Polygon
from shapely.ops import unary_union
W=sys.argv[1:]==['write'];_c='data/buildings/clear.json'                                                             # own terraces and yards outside the map outline: rings per building, kept out of git
Z=unary_union([Polygon(r).buffer(0) for r in RB.SHAPE.values()]+[Polygon(r).buffer(0) for q in (json.load(open(_c)) if os.path.exists(_c) else {}).values() for r in q]);
if Z.is_empty: sys.exit('nothing to clear')
ZT=Z.buffer(2.2);prepare(ZT);ZP=Z.buffer(.2);prepare(ZP);T=pickle.load(open('data/trunks.pkl','rb'));P=np.array([t[:2] for t in T],float);g=contains_xy(ZT,P[:,0],P[:,1]);kd=cKDTree(P);print('trees on the new footprint or against its walls',int(g.sum()),'of',len(T))
def fold(f,pick):
    k=kn5.read(f);raw=bytearray(k['raw']);n=0
    for m in k['nodes']:
        if m['cls']!=2: continue
        v=np.frombuffer(raw,'<f4',m['nv']*11,m['v']).reshape(-1,11)[:,:3];t=np.frombuffer(raw,'<u2',m['ni'],m['i']).reshape(-1,3).copy();c=v[t].mean(1);q=np.c_[c[:,0],-c[:,2]]
        b=ZT.bounds
        if q[:,0].max()<b[0]-15 or q[:,0].min()>b[2]+15 or q[:,1].max()<b[1]-15 or q[:,1].min()>b[3]+15: continue
        h=pick(q)
        if h.any(): t[h]=t[h][:,:1];raw[m['i']:m['i']+2*m['ni']]=t.astype('<u2').tobytes();n+=int(h.sum());print('  ',os.path.basename(f),m['name'],int(h.sum()),'triangles')
    if W and n: open(f+'.new','wb').write(raw);os.replace(f+'.new',f)
    return n
tree=lambda q:g[kd.query(q)[1]]&(kd.query(q)[0]<12)
for d in('build/west_lafayette','build/skin'):
    print(d,'trees',fold(f'{d}/trees.kn5',tree));print(d,'props',fold(f'{d}/props.kn5',lambda q:contains_xy(ZP,q[:,0],q[:,1])))
if W: pickle.dump([t for t,z in zip(T,g) if not z],open('data/trunks.pkl','wb'))
po=pickle.load(open('data/posts.pkl','rb'));print('posts on it',sum(bool(contains_xy(ZP,p[0],p[1])) for p in po))
