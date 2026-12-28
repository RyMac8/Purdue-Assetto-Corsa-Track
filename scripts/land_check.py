"""Drive-line check on finished model files: follows street lines every half metre in both lanes and looks for holes, steps and unseen walls across the lane.
land_check.py "file1,file2" lines.json     lines.json = [{"name":..,"pts":[[e,n],..],"off":[metres right of the line,..]}]"""
import sys,json,re;sys.path.insert(0,'scripts')
import numpy as np,kn5,time
C=8.
def tris(files):
    G=[];WL=[]
    for f in files:
        k=kn5.read(f);raw=k['raw']
        for n in k['nodes']:
            if n['cls']!=2 or n['name'][:1]!='1': continue
            V=np.frombuffer(raw,'<f4',11*n['nv'],n['v']).reshape(-1,11)[:,:3].astype('f8');T=np.frombuffer(raw,'<u2',n['ni'],n['i']).reshape(-1,3);(WL if 'WALL' in n['name'] else G).append((V[T],n['name']))
    return G,WL
def cells(A):
    """triangle index for every grid cell its box touches"""
    lo=np.floor(A[:,:,[0,2]].min(1)/C).astype(int);hi=np.floor(A[:,:,[0,2]].max(1)/C).astype(int);n=(hi-lo+1);m=n.prod(1);i=np.repeat(np.arange(len(A)),m);o=np.arange(m.sum())-np.repeat(np.r_[0,np.cumsum(m)[:-1]],m);return i,(lo[i,0]+o%n[i,0])*1000003+lo[i,1]+o//n[i,0]
def join(ka,kb):
    """pairs (a,b) with equal keys"""
    o=np.argsort(kb,kind='stable');s=kb[o];l=np.searchsorted(s,ka);r=np.searchsorted(s,ka,side='right');n=r-l;a=np.repeat(np.arange(len(ka)),n);b=o[np.arange(n.sum())-np.repeat(np.r_[0,np.cumsum(n)[:-1]],n)+np.repeat(l,n)];return a,b
def drop(A,p,names=None,near=None):
    """highest ground under every point (nan = hole), and which triangle"""
    i,k=cells(A);q=np.column_stack([p[:,0],-p[:,1]]);z=np.full(len(p),-1e9);w=np.full(len(p),-1);kp=np.floor(q/C).astype(int);kp=kp[:,0]*1000003+kp[:,1]
    for s in range(0,len(p),60000):
        a,b=join(kp[s:s+60000],k);t=A[i[b]];P=q[s:s+60000][a];x,y=P[:,0],P[:,1];a0,b0,c0=t[:,0],t[:,1],t[:,2];d=(b0[:,2]-c0[:,2])*(a0[:,0]-c0[:,0])+(c0[:,0]-b0[:,0])*(a0[:,2]-c0[:,2])
        with np.errstate(all='ignore'): u=((b0[:,2]-c0[:,2])*(x-c0[:,0])+(c0[:,0]-b0[:,0])*(y-c0[:,2]))/d;v=((c0[:,2]-a0[:,2])*(x-c0[:,0])+(a0[:,0]-c0[:,0])*(y-c0[:,2]))/d
        e=1e-6;ok=(u>=-e)&(v>=-e)&(u+v<=1+e)&(abs(d)>1e-9);h=(u*a0[:,1]+v*b0[:,1]+(1-u-v)*c0[:,1])[ok];a=a[ok]+s;tr=i[b][ok]
        if near is not None: g=h<near[a]+1.6;h,a,tr=h[g],a[g],tr[g]
        o=np.argsort(h,kind='stable');z[a[o]]=h[o];w[a[o]]=tr[o]
    z[z<-1e8]=np.nan;return z,w
def ground(A,kind,p,up):
    """height under the wheels: points of roads that run over a bridge deck (up) see it, all others look below it"""
    dk=np.char.find(kind.astype(str),'deck')>=0
    if not dk.any(): return drop(A,p)
    i=np.where(~dk)[0];z,w=drop(A[i],p);w=np.where(w>=0,i[w],-1)
    if up.any(): z[up],w[up]=drop(A,p[up])
    return z,w
def walk(files,L,step=.5,quiet=False):
    t0=time.time();G,WL=tris(files);A=np.vstack([a for a,_ in G]);kind=np.repeat([n for _,n in G],[len(a) for a,_ in G]);bad=0;P=[];I=[]
    for j,l in enumerate(L):
        q=np.array(l['pts'],float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
        if s[-1]<4: continue
        t=np.arange(0,s[-1],step);c=np.column_stack([np.interp(t,s,q[:,0]),np.interp(t,s,q[:,1])]);f=np.gradient(c,axis=0);f/=np.linalg.norm(f,axis=1)[:,None]+1e-9
        for o in l.get('off',[0.]): P.append(c+np.column_stack([f[:,1],-f[:,0]])*o);I.append(np.full(len(c),len(I)))
        l['_']=(len(I)-len(l.get('off',[0.])),len(I))
    own=[l for l in L if '_' in l for _ in range(*l['_'])];p=np.vstack(P);I=np.concatenate(I);z,w=ground(A,kind,p,np.array([bool(l.get('deck')) for l in own])[I]);hole=np.isnan(z);rep=[]
    same=I[1:]==I[:-1];dz=np.where(same,np.abs(np.diff(z)),0.);d2=np.r_[0,np.where(same[1:]&same[:-1],np.abs(z[2:]-2*z[1:-1]+z[:-2]),0.),0]
    print('lines',len(own),'| %.1f km checked every %.1f m |'%(len(p)*step/1e3,step),'holes',int(hole.sum()),'| steps over 3 cm in a kink',int(np.nansum(d2>.06)),'| largest climb per half metre %.1f cm'%(100*np.nanmax(dz)))
    for nm,m in(('hole',hole),('kink',np.nan_to_num(d2)>.06)):
        k=np.where(m)[0]
        for g in np.split(k,np.where(np.diff(k)>20)[0]+1)[:int(__import__('os').environ.get('MAXG',25))]:
            if len(g): rep.append((nm,own[I[g[0]]]['name'],[round(float(v),1) for v in p[g[0]]],len(g),round(float(np.nan_to_num(d2)[g].max()),2)))
    if WL:
        B=np.vstack([a for a,_ in WL]);bn=np.repeat([n for _,n in WL],[len(a) for a,_ in WL]);i,k=cells(B);mid=(p[1:]+p[:-1])/2;kp=np.floor(np.column_stack([mid[:,0],-mid[:,1]])/C).astype(int);a,b=join(np.where(same&~hole[1:]&~hole[:-1],kp[:,0]*1000003+kp[:,1],-7),k);t=B[i[b]];h=z[a]+.55
        # cut the triangle at 0.55 m above the road and see whether the step crosses that cut
        y=t[:,:,1]-h[:,None];X=[];ok=(y.min(1)<0)&(y.max(1)>0);a,b,t,y=a[ok],b[ok],t[ok],y[ok];S=[];n=np.arange(len(t));e=[]
        for u,v in((0,1),(1,2),(2,0)): c=(y[:,u]*y[:,v]<0);f=np.where(c,y[:,u]/np.where(c,y[:,u]-y[:,v],1),0);e.append((c,t[:,u][:,[0,2]]*(1-f[:,None])+t[:,v][:,[0,2]]*f[:,None]))
        if len(t):
            cn=np.stack([q[0] for q in e],1);pt=np.stack([q[1] for q in e],1);f1=cn.argmax(1);f2=2-cn[:,::-1].argmax(1);A1,A2=pt[n,f1],pt[n,f2];q=np.column_stack([p[:,0],-p[:,1]]);q1,q2=q[a],q[a+1];cr=lambda o,u,v:(u[:,0]-o[:,0])*(v[:,1]-o[:,1])-(u[:,1]-o[:,1])*(v[:,0]-o[:,0]);x=(cr(q1,q2,A1)*cr(q1,q2,A2)<0)&(cr(A1,A2,q1)*cr(A1,A2,q2)<0);hit=sorted({(own[I[j]]['name'],bn[i[m]],round(float(p[j][0])),round(float(p[j][1]))) for j,m in zip(a[x],b[x])})
        else: hit=[]
        print('unseen walls across a lane:',len(hit));rep+=[('wall',*h) for h in hit[:int(__import__('os').environ.get('MAXW',20))]]
    if not quiet: [print('  ',*r) for r in rep]
    print('%.0f s'%(time.time()-t0));return rep,p,z,w,kind,I,own
if __name__=='__main__': walk(sys.argv[1].split(','),json.load(open(sys.argv[2])))
