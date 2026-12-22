"""Step 14b: road paint, cracks and covers are thin pictures drawn just above the road. Where one lies too close to the surface it flickers, and where another layer
of asphalt was laid over it (bridge approaches) it vanishes. This lifts only those pictures, a centimetre or two. They are only drawn: no road surface, wall or anything
the car can touch is changed. Paint that runs under a sidewalk or lawn is taken out (it could never be seen).
usage: 14b_decalfit.py [track folder]"""
import sys,os,re,collections
import numpy as np
sys.path.insert(0,'scripts');import kn5
F=(sys.argv[1] if len(sys.argv)>1 else 'build/final/west_lafayette');CELL=4.;PAINT,DECAL,SURF=.0165,.0115,r'(fr_)?(road_\d+_\d+|asphalt|bridgeroad|ground_\d+_\d+|sidewalk)'
def tris(k,want):
    b=k['raw']
    for n in k['nodes']:
        if n['cls']==2 and n['rend'] and n['nv']>2 and want(k['mats'][n['mat']][0]):
            yield n,k['mats'][n['mat']][0],np.frombuffer(b,'<f4',11*n['nv'],n['v']).reshape(-1,11),np.frombuffer(b,'<u2',n['ni'],n['i']).reshape(-1,3).astype(np.int64)
class Ground:
    """nearest drawn surface above or below a point, exact on the triangles"""
    def __init__(s,ks):
        P=[];M=[]
        for k in ks:
            for n,m,V,I in tris(k,lambda m:re.fullmatch(SURF,m)): P.append(V[I,:3].astype(np.float64));M+=[bool(re.search('sidewalk|ground',m))]*len(I)
        s.P=np.vstack(P);s.soft=np.array(M);e,f=s.P[:,1]-s.P[:,0],s.P[:,2]-s.P[:,0];ar=np.abs(e[:,0]*f[:,2]-e[:,2]*f[:,0]);s.P=s.P[ar>1e-9];s.soft=s.soft[ar>1e-9]
        lo=np.floor(s.P[:,:,[0,2]].min(1)/CELL).astype(int);hi=np.floor(s.P[:,:,[0,2]].max(1)/CELL).astype(int);s.g=collections.defaultdict(list)
        for t in range(len(lo)):
            for x in range(lo[t,0],hi[t,0]+1):
                for z in range(lo[t,1],hi[t,1]+1): s.g[(x,z)].append(t)
    def gap(s,Q):
        """height over the nearest surface, and whether that is lawn or walk"""
        out=np.full(len(Q),np.nan);soft=np.zeros(len(Q),bool);c=np.floor(Q[:,[0,2]]/CELL).astype(int);u,inv=np.unique(c,axis=0,return_inverse=True);inv=inv.ravel();o=np.argsort(inv,kind='stable');cut=np.r_[np.searchsorted(inv[o],np.arange(len(u))),len(o)]
        for j,(x,z) in enumerate(u):
            t=s.g.get((x,z))
            if not t: continue
            t=np.array(t);T=s.P[t];q=o[cut[j]:cut[j+1]];p=Q[q];a=T[:,0][:,[0,2]];v0=T[:,2][:,[0,2]]-a;v1=T[:,1][:,[0,2]]-a;den=v0[:,0]*v1[:,1]-v0[:,1]*v1[:,0]
            for i0 in range(0,len(q),400):
                w=p[i0:i0+400];d=w[:,None][:,:,[0,2]]-a[None];U=(d[...,0]*v1[:,1]-d[...,1]*v1[:,0])/den;W=(v0[:,0]*d[...,1]-v0[:,1]*d[...,0])/den;ok=(U>=-1e-4)&(W>=-1e-4)&(U+W<=1.0001)
                h=np.where(ok,w[:,1][:,None]-(T[:,0,1]+U*(T[:,2,1]-T[:,0,1])+W*(T[:,1,1]-T[:,0,1])),np.inf);k=np.abs(h).argmin(1);r=np.arange(len(w));hh=h[r,k];f=np.isfinite(hh);out[q[i0:i0+400][f]]=hh[f];soft[q[i0:i0+400][f]]=s.soft[t[k[f]]]
        return out,soft
def fit(path,G):
    k=kn5.read(path);b=bytearray(k['raw']);cnt=collections.Counter();most=0.
    for n,m,V,I in tris(k,lambda m:re.fullmatch(r'(fr_)?(paint_\w+|dc_\w+)',m)):
        V=V.copy();I=I.copy();want=PAINT if 'paint' in m else DECAL;P=V[:,:3].astype(np.float64);_,key=np.unique(np.round(P,3),axis=0,return_inverse=True);key=key.ravel();y0=P[:,1].copy();gone=np.zeros(len(I),bool)
        lift=lambda up:(lambda g:(np.maximum.at(g,key,up),g[key])[1])(np.zeros(key.max()+1))                                   # corners at the same place move together
        gv,sv=G.gap(P);gc,sc=G.gap(P[I].mean(1));low=(gv<.002)&sv;gone=(gc<-.045)|((gc<.002)&sc)|(low[I].sum(1)>1)
        P[:,1]+=lift(np.where((gv>-.045)&(gv<want)&~sv,want-gv,0.))                                                            # corners first
        for r in range(6):                                                                                                     # then the middles, where a crown or an edge pokes through
            gc,_=G.gap(P[I].mean(1));nc=np.where((gc>-.06)&(gc<want-.0005)&~gone,want-.0005-gc,0.)
            if nc.max(initial=0)<2e-4: break
            up=np.zeros(len(P));[np.maximum.at(up,I[:,q],nc) for q in(0,1,2)];up=np.minimum(up,np.maximum(y0+.06-P[:,1],0));P[:,1]+=lift(up)
        gc,_=G.gap(P[I].mean(1));gone|=gc<.0101;cnt['taken out']+=int(gone.sum())
        up=P[:,1]-y0;use=np.zeros(len(P),bool);use[I[~gone].ravel()]=True;up=np.where(use,up,0);ch=up>1e-6;cnt['corners lifted']+=int(ch.sum());cnt['corners']+=len(P);most=max(most,float(up.max()))
        if ch.any(): V[:,1]=(y0+up).astype('<f4');b[n['v']:n['v']+44*n['nv']]=V.astype('<f4').tobytes()
        if gone.any(): I[gone]=I[gone][:,:1];b[n['i']:n['i']+2*n['ni']]=I.astype('<u2').tobytes()
    if bytes(b)!=k['raw']: open(path+'.new','wb').write(b);os.replace(path+'.new',path)
    print(os.path.basename(path),dict(cnt),'highest lift %.1f cm'%(100*most))
if __name__=='__main__':
    ks=[kn5.read(f'{F}/{f}.kn5') for f in('west_lafayette','freeroam')];G=Ground(ks[:1]);print('surface triangles',len(G.P));fit(f'{F}/west_lafayette.kn5',G);fit(f'{F}/freeroam.kn5',Ground(ks))
