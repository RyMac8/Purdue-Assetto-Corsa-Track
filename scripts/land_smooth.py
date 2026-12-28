"""The new roads ride like the lap: one height correction for all new road surfaces together (South campus, bypass, country roads), found by least squares.
Asked for: as little jolt as possible in every wheel path at speed (the lap's measure, lapride.py), as close as possible to the scanned ground, old roads not moved at all.
Real hills and dips of more than about 40 m stay. Everything on or beside a road (paint, curbs, signs, verges, trees) moves with it and settles back to its own height within FADE metres.
Only heights change, in finished model files; nothing is added or removed.
land_smooth.py solve <folder with town, south, bypass, country .kn5>      -> data/expand/land/smooth.npz
land_smooth.py apply <that folder> <folder to write to>"""
import sys,json,pickle,os,time;sys.path.insert(0,'scripts')
import numpy as np,kn5,land_check as LC,scipy.sparse as sp
from scipy.spatial import cKDTree
from scipy.sparse.linalg import splu
from scipy.sparse.csgraph import connected_components
from scipy.ndimage import gaussian_filter1d as G1
# TOP: top speeds on the bypass, country main roads, side streets, campus streets; CAP: largest move; PITS: roundabouts newer than the scan, which shows a building site there
import land_over as OV
NEW=('south','bypass','country');OUT='data/expand/land/smooth.npz';FADE=9.;TOP=(130.,100.,70.,80.);CAP=.4;PITS=((-4900,2024,110),(-3190,-330,90))
DX=.5;GV=9.81;t0=time.time()
say=lambda *a:print('%4.0f s'%(time.time()-t0),*a,flush=True);smooth=lambda u:np.clip(u,0,1)**2*(3-2*np.clip(u,0,1))
def surfaces(folder,files):
    A=[];K=[];F=[]
    for i,f in enumerate(files):
        g,_=LC.tris([f'{folder}/{f}.kn5'])
        for t,n in g:
            if 'deck' in n: continue
            A.append(t);K+=[n[:5]]*len(t);F+=[i]*len(t)
    return np.vstack(A),np.array(K),np.array(F)
def lines():
    """every new road: line, wheel paths across it, and at which ends one has to stop or turn off"""
    R=pickle.load(open('data/expand/land/roads.pkl','rb'));L=[]
    for g in('main','side'):
        for i,r in enumerate(R[g]):
            if r['group'] not in('main','minor') and not r['tags'][0].get('half'): continue
            if r.get('deck'):                                                             # a bridge deck is not part of the solution, it follows the road at both its ends
                for q in OV.cut(r): f=(-.75,-.5,-.25,0,.25,.5,.75);L.append(dict(name=f"{g[0]}{i} {r['name'][:18]}",pts=q['P'],paths=[q['n']*(q['h']*v)[:,None] for v in f],top=TOP[1],go=[bool(np.linalg.norm(q['P'][e]-r['P'][e])>1) for e in(0,-1)]))
                continue
            f=(-.82,-.6,-.4,-.2,0,.2,.4,.6,.82) if r['h'].mean()>5 else (-.75,-.5,-.25,0,.25,.5,.75);L.append(dict(name=f"{g[0]}{i} {r['name'][:18]}",pts=r['P'],paths=[r['n']*(r['h']*v)[:,None] for v in f],top=TOP[0] if r['part']=='bypass' and g=='main' else TOP[1] if g=='main' else TOP[2]))
    for l in json.load(open('x/south/data/lines.json')): L.append(dict(name=l['name'],pts=np.array(l['pts'],float),paths=[float(o) for o in np.arange(-6,6.1,1.)],top=TOP[1] if any(q in l['name'] for q in('primary','River Road')) else TOP[3]))
    return L,R['have']
def stops(L,free):
    """an end is a stop unless a road goes on in the same direction there, or the old town begins"""
    P=[];T=[];I=[]
    for i,l in enumerate(L):
        q=np.asarray(l['pts'],float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];t=np.arange(0,s[-1],2.);c=np.column_stack([np.interp(t,s,q[:,0]),np.interp(t,s,q[:,1])])
        if len(c)<3: continue
        d=np.gradient(c,axis=0);P.append(c);T.append(d/(np.linalg.norm(d,axis=1)[:,None]+1e-9));I.append(np.full(len(c),i))
    P,T,I=np.vstack(P),np.vstack(T),np.concatenate(I);k=cKDTree(P)
    for i,l in enumerate(L):
        q=np.asarray(l['pts'],float);l['stop']=[]
        for e,b in((0,min(3,len(q)-1)),(-1,-min(4,len(q)))):
            d=q[e]-q[b];d/=np.linalg.norm(d)+1e-9;n=np.array(k.query_ball_point(q[e],5.),int);n=n[I[n]!=i];go=len(n)>0 and (abs(T[n]@d)>.82).any() and any((((P[k.query_ball_point(q[e],14.)]-q[e])@d)>5)) ;l['stop'].append(not(go or free(q[e]) or l.get('go',(0,0))[e]))
def speed(l,s,c,top):
    """what a quick car carries: 1 g sideways in bends, 30 km/h at a stop end with 0.8 g before and after it, never more than top"""
    d=np.gradient(c,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;dx=s[1]-s[0];k=np.linalg.norm(np.gradient(G1(d,3/dx,axis=0,mode='nearest'),dx,axis=0),axis=1);v=np.minimum(np.sqrt(GV/np.maximum(k,1e-6)),top/3.6)
    for e,x in zip(l.get('stop',(0,0)),(s,s[-1]-s)):
        if e: v=np.minimum(v,np.sqrt(8.3**2+2*.8*GV*x))
    return v
def bary(A,w,p):
    t=A[w];x,y=p[:,0],-p[:,1];a,b,c=t[:,0],t[:,1],t[:,2];d=(b[:,2]-c[:,2])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,2]-c[:,2]);u=((b[:,2]-c[:,2])*(x-c[:,0])+(c[:,0]-b[:,0])*(y-c[:,2]))/d;v=((c[:,2]-a[:,2])*(x-c[:,0])+(a[:,0]-c[:,0])*(y-c[:,2]))/d;return np.column_stack([u,v,1-u-v])
def weld(V):
    """same corner in different meshes = one corner"""
    q=V*[1,.12,1];pr=cKDTree(q).query_pairs(.005,output_type='ndarray');n=len(V);return connected_components(sp.coo_matrix((np.ones(len(pr)),(pr[:,0],pr[:,1])),(n,n)),directed=False)
def solve(folder):
    A,K,F=surfaces(folder,('town',)+NEW);L,have=lines();say('triangles',len(A))
    town=A[F==0];tk=K[F==0];tr=cKDTree(town[np.isin(tk,('1ROAD','1PAVE'))][:,:,[0,2]].reshape(-1,2));free=lambda p:tr.query([p[0],-p[1]])[0]<9;stops(L,free);say('lines',len(L),'stop ends',sum(sum(l['stop']) for l in L))
    P=[];I=[];V=[];B_=[];n=0
    for l in L:                                                                      # wheel paths
        q=np.asarray(l['pts'],float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
        if s[-1]<8: continue
        t=np.arange(0,s[-1],DX);c=np.column_stack([np.interp(t,s,q[:,0]),np.interp(t,s,q[:,1])]);m=min(int(16/DX),len(c)-1);g=G1(np.concatenate([2*c[0]-c[m:0:-1],c,2*c[-1]-c[-2:-m-2:-1]]),4/DX,axis=0)[m:m+len(c)];d=np.gradient(g,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;r=np.column_stack([d[:,1],-d[:,0]]);v=speed(l,t,g,l['top']);B_.append((len(l['paths']),len(t),np.isscalar(l['paths'][0])))
        for o in l['paths']: P.append(g+(r*o if np.isscalar(o) else np.column_stack([np.interp(t,s,o[:,0]),np.interp(t,s,o[:,1])])));I.append(np.full(len(t),n));V.append(v);n+=1
    P=np.vstack(P);I=np.concatenate(I);V=np.concatenate(V);z,w=LC.drop(A,P);nm_=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);steep=abs(nm_[:,1])<.89*np.linalg.norm(nm_,axis=1);on=(w>=0)&np.isin(K[w],('1ROAD','1PAVE'))&~steep[w];a=0
    for np_,nt,city in B_:                                                                # only road that is joined to the middle at its own level: a wall, a bank or a deck beside it is not part of the ride
        if not city: a+=np_*nt;continue                                              # countryside roads have no second level, and some have a grass island in the middle
        q=slice(a,a+np_*nt);Z=np.where(on[q],z[q],np.nan).reshape(np_,nt);c=np_//2;j=np.isfinite(Z);j[1:]&=True;st_=abs(np.diff(Z,axis=0))<.3;up=np.cumprod(np.vstack([j[c:c+1],j[c+1:]&st_[c:]]),0);dn=np.cumprod(np.vstack([j[c:c+1],(j[:c]&st_[:c])[::-1]]),0)[1:][::-1];on[q]=np.vstack([dn,up]).astype(bool).ravel();a+=np_*nt
    say('wheel path points',len(P),'on a road %.0f%%'%(100*on.mean()))
    use=np.unique(w[on]);mv=np.isin(K,('1ROAD',))&(F>0);mv[use[F[use]>0]]=True;ti=np.where(mv)[0];T0=A[ti];nv,lb=weld(T0.reshape(-1,3));T=lb.reshape(-1,3);X=np.zeros((nv,3));X[lb]=T0.reshape(-1,3);fi=np.zeros(nv,int);fi[lb]=np.repeat(F[ti],3);say('road corners',nv,'triangles',len(ti))
    # corners that lie on the old town stay; corners of the countryside that lie on South move with South
    M=np.full(len(A),-1);M[ti]=np.arange(len(ti));xy=np.column_stack([X[:,0],-X[:,2]]);fix=np.zeros(nv,bool);tie=[];up=np.zeros(nv)                    # up: the edge tucked under an old road comes up to 3 mm below it
    for name,src in(('town',0),('south',1)):
        c=np.where(fi>src)[0];S=np.where((F==src)&np.isin(K,('1ROAD','1PAVE')))[0];kd=cKDTree(A[S][:,:,[0,2]].mean(1));c=c[kd.query(X[c][:,[0,2]])[0]<25];done=np.zeros(len(c),bool)
        for dx,dy in((0,0),(.3,0),(-.3,0),(0,.3),(0,-.3),(.6,0),(-.6,0),(0,.6),(0,-.6)):
            zz,ww=LC.drop(A[S],xy[c]+[dx,dy]);g=np.isfinite(zz)&(abs(np.nan_to_num(zz,nan=1e9)-X[c,1])<.12)&~done
            if dx==dy==0: up[c[g]]=np.clip(zz[g]-.003-X[c[g],1],0,.02)
            if src==0: fix[c[g]]=True
            else:
                g&=M[S[np.maximum(ww,0)]]>=0;b=bary(A[S],ww[g],xy[c[g]]+[dx,dy]);tie+=[(int(a),T[M[S[q]]],e) for a,q,e in zip(c[g],ww[g],b) if not fix[a]]
            done|=g
        say('corners on',name,int(done.sum()))
    ok=np.zeros(nv,bool);ok[T[~steep[ti]]]=True;fix|=~ok;say('corners only on steep banks, left alone',int((~ok).sum()));tie=[q for q in tie if not fix[q[0]]]
    # unknowns
    dep=np.zeros(nv,bool);dep[[a for a,_,_ in tie]]=True;fr=np.where(~fix&~dep)[0];ix=np.full(nv,-1);ix[fr]=np.arange(len(fr));r=list(fr);c=list(range(len(fr)));d=[1.]*len(fr)
    for a,t,b in tie:
        for q,e in zip(t,b):
            if ix[q]>=0: r.append(a);c.append(ix[q]);d.append(float(e))
    E=sp.csr_matrix((d,(r,c)),(nv,len(fr)));m=M[np.maximum(w,0)];mo=on&(m>=0);j=np.where(mo)[0];b=bary(A,w[j],P[j]);B=sp.csr_matrix((b.ravel(),(np.repeat(j,3),T[m[j]].ravel())),(len(P),nv));up[~fix&~dep]=0;zu=z+B@up;B=B@E
    # jolt in g: second difference over 1 m, at the speed of the road
    st=int(1/DX);i=np.arange(st,len(P)-st);ok=np.ones(len(i),bool)
    for a in range(-st,st+1): ok&=on[i+a]&(I[i+a]==I[i])
    ok&=(abs(z[i+st]-2*z[i]+z[i-st])<.6)&((B.getnnz(1)>0)[i]|(B.getnnz(1)>0)[i-st]|(B.getnnz(1)>0)[i+st]);i=i[ok];sc=V[i]**2/GV;D=sp.diags(sc)@(B[i+st]-2*B[i]+B[i-st]);j0=sc*(zu[i+st]-2*zu[i]+zu[i-st]);say('jolt rows',len(i),'before: rms %.3f g, over 0.4 g %.2f%%'%(np.sqrt((j0**2).mean()),100*(abs(j0)>.4).mean()))
    # corners keep near the scan, neighbours move together
    ed=np.unique(np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1),axis=0);ed=ed[ed[:,0]!=ed[:,1]];ln=np.maximum(np.linalg.norm(X[ed[:,0]]-X[ed[:,1]],axis=1),.5);n=len(ed);H=sp.csr_matrix((np.r_[1/ln,-1/ln],(np.r_[np.arange(n),np.arange(n)],np.r_[ed[:,0],ed[:,1]])),(n,nv))@E
    area=np.zeros(nv);a_,b_=X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]];ar=abs(a_[:,0]*b_[:,2]-a_[:,2]*b_[:,0])/2;np.add.at(area,T.ravel(),np.repeat(ar/3,3));per=len(i)/max(area[fr].sum(),1);MU=float(os.environ.get('MU',4.));LA=float(os.environ.get('LA',40.))
    Q=sp.diags(MU*per*np.maximum(area,.2))@E;N0=(E.T@Q)+LA*per*(H.T@H);wt=np.ones(len(i));cw=np.ones(len(fr));lim=np.full(len(fr),CAP)
    for e,n,q in PITS: lim[np.hypot(xy[fr,0]-e,xy[fr,1]-n)<q]=2.5
    Q0=sp.diags(MU*per*np.maximum(area[fr],.2))
    x=np.zeros(len(fr))
    for it in range(int(os.environ.get('IT',16))):
        N=(N0+Q0@sp.diags(cw-1)+D.T@sp.diags(wt)@D).tocsc();x=splu(N,permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0.,options=dict(SymmetricMode=True)).solve(-(D.T@(wt*j0)));g=j0+D@x;say('round',it,'rms %.3f g | over 0.4 g %.3f%% | 99.9%% %.2f | most %.2f g | moved: median %.1f cm, 95%% %.1f, most %.1f'%(np.sqrt((g**2).mean()),100*(abs(g)>.4).mean(),np.percentile(abs(g),99.9),abs(g).max(),*(100*np.percentile(abs(x),[50,95,100]))));wt=np.clip(wt*np.clip(abs(g)/.26,.9,3.)**1.5,1,400);cw=np.clip(cw*np.clip(abs(x)/lim,.7,4.)**2,1,1e5)
    y=E@x+up;np.savez(OUT,X=X,T=T,y=y,fix=fix);k=np.argsort(-abs(y))[:12];say('largest moves (m, at):',[(round(float(y[a]),2),int(X[a,0]),int(-X[a,2])) for a in k]);return X,T,y
class Shift:
    """the correction as a function of the place"""
    def __init__(s,townfile):
        d=np.load(OUT);s.X,s.T,s.y=d['X'],d['T'],d['y'];s.A=s.X[s.T].copy();s.kd=cKDTree(s.X[:,[0,2]]);e=np.sort(np.concatenate([s.T[:,[0,1]],s.T[:,[1,2]],s.T[:,[2,0]]]),1);u,c=np.unique(e,axis=0,return_counts=True);u=u[c==1]                     # rim of the road surface, a point every 0.3 m
        l=np.linalg.norm(s.X[u[:,0]]-s.X[u[:,1]],axis=1);n=np.maximum(np.ceil(l/.3).astype(int),1);i=np.repeat(np.arange(len(u)),n);f=(np.arange(n.sum())-np.repeat(np.r_[0,np.cumsum(n)[:-1]],n))/n[i];s.e=(s.X[u[i,0]]*(1-f)[:,None]+s.X[u[i,1]]*f[:,None])[:,[0,2]];s.ey=s.y[u[i,0]]*(1-f)+s.y[u[i,1]]*f;s.ek=cKDTree(s.e)
        g,_=LC.tris([townfile]);s.tk=cKDTree(np.vstack([t[:,:,[0,2]].mean(1) for t,_ in g]))
    def __call__(s,p):
        """p = x,z in game axes"""
        o=np.zeros(len(p));d,i=s.ek.query(p,distance_upper_bound=FADE+20,workers=-1);k=np.where(np.isfinite(d))[0];o[k]=s.ey[i[k]]*(1-smooth(d[k]/(FADE+7*np.maximum(abs(s.ey[i[k]])-.2,0))));td=s.tk.query(p[k],distance_upper_bound=8.,workers=-1)[0];o[k]*=np.where(np.isfinite(td),smooth((td-1.)/6.),1.)
        q=np.where(s.kd.query(p,distance_upper_bound=12.,workers=-1)[0]<12.)[0]                                 # on the road itself: exactly as its triangles
        if len(q):
            P=np.column_stack([p[q,0],-p[q,1]]);_,w=LC.drop(s.A,P);h=w>=0
            if h.any(): b=bary(s.A,w[h],P[h]);o[q[h]]=(s.y[s.T[w[h]]]*b).sum(1)
        d,i=s.kd.query(p,distance_upper_bound=.006,workers=-1);h=np.isfinite(d);o[h]=s.y[i[h]];return o
    def decks(s,p,y,o):
        """everything on or in a bridge deck moves with the road at its two ends"""
        R=pickle.load(open('data/expand/land/roads.pkl','rb'));o=o.copy()
        for r in R['main']+R['side']:
            for a,b in r.get('deck',[]):
                g=OV.strip(r,1.);q=np.column_stack([p[:,0],-p[:,1]]);k=np.where(OV.contains_xy(g.buffer(.6),q[:,0],q[:,1]))[0]
                if not len(k): continue
                k=k[y[k]>OV.zat(r,q[k])-1.75];v=q[k]-r['P'][a];e=[]
                _,i=cKDTree(r['P']).query(q[k]);off=np.clip(((q[k]-r['P'][i])*r['n'][i]).sum(1)/r['h'][i],-.9,.9);f=smooth((r['s'][i]-r['s'][a])/(r['s'][b]-r['s'][a]))
                for c,sg in((a,-1),(b,1)): u=np.linspace(-.9,.9,13);w=r['P'][c]+r['t'][c]*sg*1.2+r['n'][c]*(u*r['h'][c])[:,None];e.append(np.interp(off,u,s(np.column_stack([w[:,0],-w[:,1]]))))
                o[k]=e[0]*(1-f)+e[1]*f;say('deck of',r['name'],'moves by %.1f cm at one end, %.1f at the other'%(100*np.median(e[0]),100*np.median(e[1])))
        return o
def apply(src,dst):
    S=Shift(f'{src}/town.kn5');say('road surface ready')
    for f in NEW:
        k=kn5.read(f'{src}/{f}.kn5');raw=np.frombuffer(k['raw'],'u1').copy();ns=[n for n in k['nodes'] if n['cls']==2 and n['nv']];off=np.concatenate([n['v']+44*np.arange(n['nv']) for n in ns]);x,y,z=(raw[off[:,None]+np.arange(4*a,4*a+4)].copy().view('<f4').ravel() for a in(0,1,2));pp=np.column_stack([x,z]).astype(float);o=S.decks(pp,y,S(pp));new=(y+o).astype('<f4');raw[off[:,None]+np.arange(4,8)]=new.view('u1').reshape(-1,4);open(f'{dst}/{f}.kn5','wb').write(raw.tobytes());say(f,'corners',len(x),'moved',int((abs(o)>5e-4).sum()),'most %.2f m'%abs(o).max())
if __name__=='__main__':
    if sys.argv[1]=='solve': solve(sys.argv[2])
    else: apply(sys.argv[2],sys.argv[3])
