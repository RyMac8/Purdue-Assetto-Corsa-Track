"""Trees and light posts that would stand in the way of the lap's walls. They are left out of the shared track file and go into freeroam.kn5,
so the lap is clear and free roam keeps them. Positions in metres (east, north)."""
import numpy as np,pickle
HOLD=dict(trees=[(-30.2,579.6),(-178.7,568.4),(-197.9,577.2),(-197.7,569.2),(-177.2,381.3),(-225.8,359.4),(-241.8,360.0),(-372.2,378.3),(-402.5,200.6),(-335.8,-82.2),(367.8,-637.2),(163.4,-597.2),(137.5,-617.9)],
 lights=[(12.0,544.5),(-197.3,569.9),(-351.5,-97.5),(-14.2,-479.6),(-35.0,-636.4),(233.5,-821.9),(299.9,-853.6)])
import common as _C
if _C.AREA: HOLD=dict(trees=[],lights=[])                      # a neighbouring area has no lap walls
def held(kind,p): return any(np.hypot(p[0]-x,p[1]-y)<.15 for x,y in HOLD[kind])
def keep(kind,batches,names,solid):
    """store the geometry: (batch, mesh prefix, options) with material names instead of numbers, and the solid parts (x, y, ground, radius)"""
    out=[]
    for b,pre,kw in batches:
        for (m,*_),(v,n,uv,t,_c) in sorted(b.d.items()): o=np.cumsum([0]+[len(q) for q in v[:-1]]);out.append((pre,names[m],np.vstack(v),np.vstack(n),np.vstack(uv),np.vstack(t),kw))
    assert len(solid)==len(HOLD[kind]),(kind,'found',len(solid),'of',len(HOLD[kind]));pickle.dump(dict(mesh=out,solid=[tuple(float(a) for a in s) for s in solid]),open(f'data/held_{kind}.pkl','wb'));print('kept for free roam only:',len(solid),kind)
def add_to(K,raw):
    """put the kept trees and lights into a layout file. raw: texture name -> bytes; names get a prefix so that they never clash with the shared file"""
    import math
    M={};V=[];N=[];T=[]
    for kind in HOLD:
        h=pickle.load(open(f'data/held_{kind}.pkl','rb'))
        for i,(pre,(mn,tx,o),v,n,uv,t,kw) in enumerate(h['mesh']):
            if mn not in M: K.texture('fr_'+tx,raw[tx]);M[mn]=K.material('fr_'+mn,'fr_'+tx,**o)
            K.mesh(f'fr_{pre}_{i}',v,n,uv,t,M[mn],**kw)
        for x,y,g,r in h['solid']:
            r=max(r,.14) if kind=='trees' else r;k=[(x+r*math.cos(a),y+r*math.sin(a)) for a in np.linspace(0,2*np.pi,7)]
            for a,b in zip(k[:-1],k[1:]): o=len(V);V+=[[a[0],g-.2,-a[1]],[b[0],g-.2,-b[1]],[b[0],g+2.5,-b[1]],[a[0],g+2.5,-a[1]]];q=np.cross(np.subtract(V[o+1],V[o]),np.subtract(V[o+2],V[o]));N+=[q/np.linalg.norm(q)]*4;T+=[[o,o+1,o+2],[o,o+2,o+3]]
    K.mesh('1WALL_kept',V,N,np.zeros((len(V),2)),T,next(iter(M.values())),visible=False,shadow=False)
def textures(path):
    """texture name -> bytes of a KN5 file"""
    import struct
    b=open(path,'rb').read();o=10;i=lambda:struct.unpack_from('<i',b,o)[0];n=i();o+=4;t={}
    for _ in range(n): o+=4;z=i();nm=b[o+4:o+4+z].decode();o+=4+z;z=i();t[nm]=b[o+4:o+4+z];o+=4+z
    return t
