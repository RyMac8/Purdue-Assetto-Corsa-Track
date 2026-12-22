"""Proof that a change is looks only: everything the car can touch must be the same, byte for byte, in both builds.   05s_same_physics.py <old folder> <new folder>
Compared: every mesh whose name starts with a digit (roads, grass, paving, kerbs, walls: shape, order and name) in all four files, the surfaces, AI, map and layout files, spawns and timing gates."""
import sys,os,hashlib,mmap,struct,filecmp
A,B=sys.argv[1:3];bad=0
def nodes(p):
    f=open(p,'rb');b=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ);I=lambda o:struct.unpack_from('<i',b,o)[0];o=10;n=I(o);o+=4
    for _ in range(n): o+=4;o+=4+I(o);o+=4+I(o)
    n=I(o);o+=4
    for _ in range(n):
        o+=4+I(o);o+=4+I(o);o+=6;k=I(o);o+=4
        for _ in range(k): o+=4+I(o)+40
        k=I(o);o+=4
        for _ in range(k): o+=4+I(o)+4;o+=4+I(o)
    P=[];D=[];V=0
    def walk():
        nonlocal o,V
        c=I(o);z=I(o+4);nm=b[o+8:o+8+z].decode();k=I(o+8+z);o+=13+z
        if c==1: D.append((nm,b[o:o+64]));o+=64
        else:
            nv=I(o+3);ni=I(o+7+44*nv);h=hashlib.sha1()
            if nm[:1].isdigit():
                import numpy as np
                v=np.frombuffer(b,'<f4',11*nv,o+7).reshape(-1,11);h.update(v[:,:6].tobytes());h.update(b[o+11+44*nv:o+11+44*nv+2*ni]);P.append((nm,nv,ni//3,h.hexdigest()))
            else: V+=1
            o+=11+44*nv+2*ni+33
        for _ in range(k): walk()
    walk();assert o==len(b);return P,D,V
for f in('west_lafayette','buildings','lap','freeroam'):
    (p,d,v),(q,e,w)=(nodes(f'{x}/{f}.kn5') for x in(A,B));same=p==q and d==e;bad+=not same;print(f'{f}.kn5: {len(p)} solid meshes, {sum(x[2] for x in p)} triangles, {len(d)-1} spawns and gates:','THE SAME' if same else 'DIFFERENT '+str(sorted(set(p)^set(q))[:6]),f'| only drawn: {v} -> {w}')
n=0
for r,_,F in os.walk(A):
    for f in F:
        x=os.path.join(r,f);y=os.path.join(B,os.path.relpath(x,A))
        if f.endswith('.kn5') or 'extension' in r: continue
        n+=1
        if not os.path.exists(y) or not filecmp.cmp(x,y,False): bad+=1;print('DIFFERENT FILE',os.path.relpath(x,A))
print(n,'other files (surfaces, AI line, layouts, menu) compared');print('PHYSICS THE SAME' if not bad else 'PHYSICS CHANGED');sys.exit(bool(bad))
