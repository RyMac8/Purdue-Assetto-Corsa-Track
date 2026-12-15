"""Checks for things that look bad under Custom Shaders Patch (sharper lighting, reflections, rain):
1 flipped normals: vertex normals pointing against the face winding (lit from the wrong side, black in reflections)
2 flicker: paint and decals lying on the road closer than 1 cm (z-fighting at a distance)
3 see-through faces with no back face: alpha materials whose faces have no reversed twin (vanish from behind)
4 emissive: materials that glow (kn5 or ext_config) and whether they have an emissive map
usage: 05o_csp.py [track folder]"""
import sys,re,os,collections
import numpy as np
sys.path.insert(0,'scripts');import kn5
D=sys.argv[1] if len(sys.argv)>1 else 'build/final/west_lafayette';bad=0
def meshes(f):
    K=kn5.read(f);b=K['raw'];M=K['mats']
    for n in K['nodes']:
        if n['cls']!=2 or n['nv']<3: continue
        V=np.frombuffer(b,dtype='<f4',count=11*n['nv'],offset=n['v']).reshape(-1,11)
        I=np.frombuffer(b,dtype='<u2',count=n['ni'],offset=n['i']).reshape(-1,3).astype(np.int64)
        yield n['name'],M[n['mat']][0],V[:,:3].astype(np.float64),V[:,3:6].astype(np.float64),I,n
    return
files=[f for f in(f'{D}/west_lafayette.kn5',f'{D}/buildings.kn5') if os.path.exists(f)]
gnames=[];flip=collections.Counter();card=collections.Counter();tot=collections.Counter();alpha={};deco=[];ground=[];mats={}
for f in files:
    K=kn5.read(f)
    for q in K['mats']: mats[q[0]]=q
    for name,mat,P,N,I,n in meshes(f):
        if n['rend']==0: continue                                             # meshes that are never drawn
        a,b_,c=P[I[:,0]],P[I[:,1]],P[I[:,2]];fn=np.cross(b_-a,c-a);ar=np.linalg.norm(fn,axis=1);k=ar>1e-6
        vn=N[I[:,0]]+N[I[:,1]]+N[I[:,2]];d=(fn[k]*vn[k]).sum(1)
        # a two-sided card (leaves, wires) is a face plus its reversed twin that keeps the same normal, on purpose:
        # it is lit the same from both sides. Only a flipped face without such a twin is a fault.
        cen=np.round((a+b_+c)[k]/3,3);un=fn[k]/ar[k][:,None];seen=collections.defaultdict(list)
        for i,cc in enumerate(map(tuple,cen)): seen[cc].append(i)
        twin=np.zeros(len(cen),bool)
        for ix in seen.values():
            if len(ix)>1:
                for i in ix:
                    if any(un[i]@un[j]<-.9 for j in ix if j!=i): twin[i]=True
        bad_=(d<0)&~twin;card[mat]+=int(((d<0)&twin).sum())
        flip[mat]+=int(bad_.sum());tot[mat]+=int(k.sum())
        m=mats[mat]
        if m[2] or m[3] or 'Alpha' in m[1] or m[1].endswith('AT'): alpha.setdefault(mat,[]).append((a[k],b_[k],c[k],fn[k]/ar[k][:,None]))
        if re.fullmatch(r'(paint_\w+|dc_\w+)',mat): deco.append((mat,(a+b_+c)[k]/3))
        if re.fullmatch(r'(road_\d+_\d+|asphalt|bridgeroad|ground_\d+_\d+|sidewalk)',mat): ground.append((a[k],b_[k],c[k]));gnames.extend([mat]*int(k.sum()))
# 1 flipped normals
print('1 flipped normals (vertex normals against the winding), visible meshes:')
worst=sorted(((flip[m]/max(1,tot[m]),m) for m in tot if flip[m]),reverse=True)
share=sum(flip.values())/max(1,sum(tot.values()))
for r,m in worst[:12]: print(f'   {m:24s} {flip[m]:7d} of {tot[m]:8d} faces ({100*r:.1f}%)')
for m,v in card.most_common():
    if v: print(f'   two-sided card, normal kept on purpose: {m} {v} faces')
print(f'   all: {sum(flip.values())} of {sum(tot.values())} faces ({100*share:.2f}%)')
if share>.005: bad+=1;print('FAIL flipped normals over 0.5%')
else: print('ok   flipped normals')
# 2 paint and decals over the road
if deco and ground:
    gname=gnames;A=np.vstack([g[0] for g in ground]);B=np.vstack([g[1] for g in ground]);C=np.vstack([g[2] for g in ground])
    lo=np.minimum(np.minimum(A,B),C)[:,[0,2]];hi=np.maximum(np.maximum(A,B),C)[:,[0,2]];cell=4.
    grid=collections.defaultdict(list)
    for t in range(len(A)):
        for gx in range(int(lo[t,0]//cell),int(hi[t,0]//cell)+1):
            for gz in range(int(lo[t,1]//cell),int(hi[t,1]//cell)+1): grid[(gx,gz)].append(t)
    gap=collections.defaultdict(list);lowpts=[];bt=None
    for mat,Q in deco:
        for q in Q[::max(1,len(Q)//400)]:
            best=None
            for t in grid.get((int(q[0]//cell),int(q[2]//cell)),()):
                a,b_,c=A[t][[0,2]],B[t][[0,2]],C[t][[0,2]];v0,v1,v2=c-a,b_-a,q[[0,2]]-a
                d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1;den=d00*d11-d01*d01
                if abs(den)<1e-12: continue
                u=(d11*d20-d01*d21)/den;v=(d00*d21-d01*d20)/den
                if u<-1e-4 or v<-1e-4 or u+v>1+1e-4: continue
                y=A[t][1]+u*(C[t][1]-A[t][1])+v*(B[t][1]-A[t][1]);h=q[1]-y
                if best is None or abs(h)<abs(best): best=h;bt=t
            if best is not None: gap[mat].append(best)
            if best is not None and best<.01: lowpts.append((mat,round(best*100,1),tuple(np.round(q,1)),gname[bt]))
    print('2 paint and decals: height over the surface below (z-fighting under 1 cm):')
    low=0
    for mat,h in sorted(gap.items()):
        h=np.array(h);n_=int((h<.01).sum());low+=n_
        print(f'   {mat:16s} samples {len(h):6d}  median {100*np.median(h):5.1f} cm  lowest {100*h.min():6.1f} cm  under 1 cm {n_}')
    import os as _o
    if _o.environ.get('LOWPTS'): [print('   low',*x) for x in lowpts[:80]]
    if low: bad+=1;print('FAIL decals closer than 1 cm to the surface below')
    else: print('ok   decals and paint sit at least 1 cm above the surface')
# 3 see-through faces without a back face
print('3 alpha (see-through) materials, faces with a reversed twin:')
for mat,L in sorted(alpha.items()):
    a=np.vstack([x[0] for x in L]);b_=np.vstack([x[1] for x in L]);c=np.vstack([x[2] for x in L]);nn=np.vstack([x[3] for x in L])
    cen=np.round((a+b_+c)/3,2);S=collections.defaultdict(list)
    for i,(cc,nv) in enumerate(zip(map(tuple,cen),nn)): S[cc].append(nv)
    twin=sum(1 for v in S.values() if len(v)>1 and min(float(x@y) for x in v for y in v)<-.9)
    print(f'   {mat:16s} shader {mats[mat][1]:16s} faces {len(a):7d}  with a back face {2*twin:7d}')
print('   (track glass rb*_glass is opaque and made reflective by ext_config, so it needs no back face)')
# 4 emissive
print('4 glowing materials:')
for n_,m in mats.items():
    e=dict(m[5]).get('ksEmissive',0.);em=[t for t in m[6] if t[0]=='txEmissive']
    if e>0 or em: print(f'   {n_:16s} ksEmissive {e}  emissive map {"yes" if em else "no"}')
ec=f'{D}/extension/ext_config.ini'
if os.path.exists(ec):
    t=open(ec,encoding='utf-8').read()
    for sec in re.findall(r'\[MATERIAL_ADJUSTMENT_\d+\][^\[]*',t):
        if 'ksEmissive' in sec:
            ms=re.search(r'MATERIALS = (.*)',sec).group(1).split(', ');cond=re.search(r'CONDITION = (\w+)',sec)
            nomap=[x for x in ms if x in mats and not any(q[0]=='txEmissive' for q in mats[x][6])]
            print(f'   ext_config glow on {len(ms)} materials ({cond.group(1) if cond else "always"}): {len(nomap)} without an emissive map, the whole surface glows evenly')
print('csp check:', 'ALL OK' if not bad else f'{bad} FAILED')
