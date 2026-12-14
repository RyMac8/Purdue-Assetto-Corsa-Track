"""Distance limits and simplified far versions, used by 12_merge.py. The game's own tracks do the same: nearly every visible mesh there has a far limit, measured from the mesh's own centre.
 near  : the full mesh, up to a distance that depends on its size, so nothing changes closer than GAP metres to any part of it
 far   : one mesh per block with only the triangles that are big enough to see from there; plain walls, roofs and trim share one small colour palette
Near and far overlap by 20 m, so nothing is ever missing; both have the same corners, so the overlap cannot flicker."""
import struct,io,collections
import numpy as np
from PIL import Image
from kn5write import dds
S=lambda s:struct.pack('<i',len(s.encode()))+s.encode()
class M:
    """one visible mesh"""
    def __init__(s,raw,d,mat,mname):
        s.name=d['name'];s.V=np.frombuffer(raw,'<f4',d['nv']*11,d['v']).reshape(-1,11);s.T=np.frombuffer(raw,'<u2',d['ni'],d['i']).reshape(-1,3);s.mat=mat;s.mname=mname;s.flags=d['flags'];s.lin,s.lout=d['lin'],d['lout'];s.c=np.array(d['sph'][:3]);s.r=d['sph'][3];q=s.name.split('_');s.cell=(int(q[-3]),int(q[-2]))
def pack(name,V,T,mat,flags,lin,lout,c,r):
    assert len(V)<65536 and len(T) and T.max()<len(V),(name,len(V));V=np.asarray(V,'<f4');T=np.asarray(T,'<u2')
    return struct.pack('<i',2)+S(name)+struct.pack('<iB',0,1)+struct.pack('<BBB',*flags)+struct.pack('<i',len(V))+V.tobytes()+struct.pack('<i',T.size)+T.tobytes()+struct.pack('<iiff',mat,0,lin,lout)+struct.pack('<4f',*c,r)+struct.pack('<B',1)
def width(V,T):
    """narrowest side of every triangle, m"""
    P=V[T][:,:,:3].astype('f8');e=np.stack([np.linalg.norm(P[:,(i+1)%3]-P[:,i],axis=1) for i in range(3)],1);return np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/np.maximum(e.max(1),1e-9)
def big(V,T,w):
    k=T[width(V,T)>=w]
    if not len(k): return None
    u,i=np.unique(k,return_inverse=True);return V[u],i.reshape(-1,3)
def join(parts,lim=64000):
    """[(V,T)] -> as few meshes as the 16 bit index allows"""
    o=[];v=[];t=[];c=0
    for V,T in parts:
        if c and c+len(V)>lim: o.append((np.vstack(v),np.vstack(t)));v=[];t=[];c=0
        v.append(V);t.append(np.asarray(T,int)+c);c+=len(V)
    if v: o.append((np.vstack(v),np.vstack(t)))
    return o
def sphere(L):
    a=np.min([m.V[:,:3].min(0) for m in L],0);b=np.max([m.V[:,:3].max(0) for m in L],0);c=(a+b)/2;return c,max(float(np.linalg.norm(m.V[:,:3]-c,axis=1).max()) for m in L)
def blocks(L,k):
    d=collections.defaultdict(list)
    for m in L: d[(m.cell[0]//k,m.cell[1]//k)].append(m)
    return d
def palette(names,tex):
    """average colour of every plain material -> one small picture, and where each colour sits in it"""
    assert len(names)<=64;im=np.zeros((64,64,3),'u1');uv={}
    for i,n in enumerate(names):
        y,x=i//8,i%8;im[y*8:y*8+8,x*8:x*8+8]=np.asarray(Image.open(io.BytesIO(tex[n])).convert('RGB')).reshape(-1,3).mean(0).round();uv[n]=((x+.5)/8,(y+.5)/8)
    return dds(Image.fromarray(im)),uv
FAR=20.
def tier(L,k,gap,far,pre,first=0.):
    """near meshes get a limit, every block of k x k cells gets a far version from far(list of meshes) -> [(tag, material, flags, [(V,T)])]"""
    o=[];near=0
    for (a,b),q in sorted(blocks(L,k).items()):
        c,r=sphere(q);l=r+gap
        for m in q: o.append(pack(m.name,m.V,m.T,m.mat,m.flags,m.lin,l+FAR+float(np.linalg.norm(m.c-c)),m.c,m.r));near+=1
        for tag,mat,fl,parts in far(q):
            for i,(V,T) in enumerate(join(parts)): o.append(pack(f'{pre}{tag}_{a}_{b}_{i}',V,T,mat,fl,l,0.,c,r))
    return o,near,len(o)-near
def limit(L,gap): return [pack(m.name,m.V,m.T,m.mat,m.flags,m.lin,m.r+gap,m.c,m.r) for m in L]
def keep(L): return [pack(m.name,m.V,m.T,m.mat,m.flags,m.lin,m.lout,m.c,m.r) for m in L]
def merge(L,k,pre):
    """same material, bigger blocks, no distance limit"""
    o=[];g=collections.defaultdict(list)
    for m in L: g[m.mat].append(m)
    for mat,q in sorted(g.items()):
        for (a,b),w in sorted(blocks(q,k).items()):
            for i,(V,T) in enumerate(join([(m.V,m.T) for m in w])): p=V[:,:3];c=(p.min(0)+p.max(0))/2;o.append(pack(f'{pre}_{mat}_{a}_{b}_{i}',V,T,mat,w[0].flags,0.,0.,c,float(np.linalg.norm(p-c,axis=1).max())))
    return o
