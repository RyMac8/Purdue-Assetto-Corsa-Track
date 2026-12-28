"""countryside pieces -> model files: land_merge.py out_dir piece ...   (pieces: build/land/<name>.pkl = textures, materials, meshes per part)"""
import sys,pickle,os,re;sys.path.insert(0,'scripts')
from kn5write import KN5
import numpy as np
def fewer(L):
    """road pieces of one kind in one square become one mesh: fewer things to go through for the game"""
    o=[];G={}
    for m in L:
        q=re.fullmatch(r'(1ROAD|1PAVED)_(\w+?)_\d+_(-?\d+)_(-?\d+)(_\d+)?',m[0])
        if q: G.setdefault((q[1],q[2],int(q[3])//2,int(q[4])//2,m[1],tuple(sorted(m[6].items()))),[]).append(m)
        else: o.append(m)
    for (a,b,i,j,mat,_),M in G.items():
        k=0;c=[];n=0
        def flush():
            nonlocal c,n,k
            if c: f=np.cumsum([0]+[len(x[2]) for x in c[:-1]]);o.append((f'{a}_{b}_{i}_{j}_{k}',mat,*[np.vstack([x[v] for x in c]) for v in(2,3,4)],np.vstack([np.asarray(x[5],int)+z for x,z in zip(c,f)]).astype('u2'),c[0][6]));k+=1
            c=[];n=0
        for m in M:
            if n+len(m[2])>60000: flush()
            c.append(m);n+=len(m[2])
        flush()
    return o
def merge(out,names,parts=('bypass','country')):
    os.makedirs(out,exist_ok=True)
    P=[pickle.load(open(f'build/land/{n}.pkl','rb')) for n in names]
    for p in parts:
        K=KN5();ix={}
        for T,M,ME in P:
            used={m[1] for m in ME[p]}
            for n in sorted(used):
                if n in ix: continue
                nm,tx,sh,pr=M[p][n][:4];kw=dict(M[p][n][4]) if len(M[p][n])>4 else {}
                for t in tx: K.texture(t,T[p][t])
                ix[n]=K.material(nm,tx,shader=sh,**kw,**pr)
        nt=0
        for T,M,ME in P:
            for name,mat,V,N,uv,t,kw in fewer(ME[p]):
                kw=dict(kw);V,N,t=np.array(V,'f4'),np.array(N,'f4'),np.asarray(t);b=~np.isfinite(V).all(1);bn=~np.isfinite(N).all(1)     # corners without a height (outside the height grid) go, missing directions point up
                if bn.any(): N[bn]=(0,1,0)
                if b.any():
                    t0=len(t);t=t[~b[t].any(1)];u,t=np.unique(t,return_inverse=True);t=t.reshape(-1,3).astype('u2');V,N,uv=V[u],N[u],np.asarray(uv)[u];print('  ',name,'triangles without a height left out:',t0-len(t))
                    if not len(t): continue
                if kw.pop('plus',0): kw['far']+=float(np.linalg.norm(V-(V.min(0)+V.max(0))/2,axis=1).max())                 # limits count from the middle of a mesh
                K.mesh(name,V,N,uv,t,ix[mat],**kw);nt+=len(t)
        K.save(f'{out}/{p}.kn5',p);print(p,'meshes',len(K.nodes),'triangles',nt,'materials',len(K.mat),'pictures',len(K.tex),round(os.path.getsize(f'{out}/{p}.kn5')/2**20),'MB')
if __name__=='__main__': merge(sys.argv[1],sys.argv[2:])
