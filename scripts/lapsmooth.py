"""Step 4b: the lap drives like a street circuit. Smooths the road along the lap only: ripples of a few metres go, crests and dips are
stretched so a car at lap speed stays planted, real hills and each lane's cross shape stay. Runs after 04_build (and before skin.py ground).
Only vertex heights change, in the ground file and in its repainted copy (build/skin, same meshes byte for byte). Usage: lapsmooth.py [--dry]
Roads off the lap keep their shape; where they cross the lap they blend in over FADE-CORE metres. Sidewalks and verges move with the road edge
and settle back to their own height PAST metres from it, so curbs keep their height and houses stay on the ground."""
from common import *
import sys,pickle,hashlib,shutil;sys.path.insert(0,'scripts');import kn5,corners as CN
from gl import heights,Surf
from shapely import contains_xy
from scipy.ndimage import gaussian_filter1d as G1
from scipy.spatial import cKDTree
SIG_S=3.;SIG_O=2.;CREST=.4;SAG=.4;CORE=11.;FADE=17.;PAST=(2.,6.);LEVEL=1.5;DS=.5;DO=.5;OMAX=18.;GV=9.81;MOUTH=4.
RAW=os.environ.get('LS_RAW','build/west_lafayette/west_lafayette.kn5');SKIN='build/skin/west_lafayette.kn5';MARK='data/lapsmooth.md5'                 # outside the track folder, so it is never copied into the game;DRY='--dry' in sys.argv
md5=lambda f:hashlib.md5(open(f,'rb').read()).hexdigest()
if os.path.exists(MARK) and open(MARK).read().split()[0]==md5(RAW): raise SystemExit('lapsmooth: ground file already smoothed, nothing to do')
# ---- the lap as a smooth centre line with frames every 0.5 m
s1,P1,_,_,v1=CN.lap();LT=float(len(s1)*(s1[1]-s1[0]));s=np.arange(0,LT,DS);ns=len(s)
P=np.column_stack([np.interp(s,s1,P1[:,k],period=LT) for k in(0,1)]);P=G1(P,4/DS,axis=0,mode='wrap')
f=np.gradient(P,axis=0);f/=np.linalg.norm(f,axis=1)[:,None];r=np.column_stack([f[:,1],-f[:,0]])
o=np.arange(-OMAX,OMAX+DO/2,DO);no=len(o);vu=np.maximum(np.interp(s,s1,v1,period=LT),12.)
G=P[:,None,:]+r[:,None,:]*o[None,:,None];g2=G.reshape(-1,2)
fw=((np.roll(G,-1,axis=0)-G)*f[:,None,:]).sum(2)/DS;VAL=(fw>.4)&(np.roll(fw,1,axis=0)>.4)                  # inside a tight corner the grid folds over itself: left alone there
VW=np.clip(G1(G1(VAL.astype(float),2/DS,axis=0,mode='wrap'),1/DO,axis=1)*1.6-.6,0,1)
# ---- the built surface, read from the ground file itself
H=heights(RAW);S=Surf(H);Z=S(g2).reshape(ns,no);road=pickle.load(open('data/shapes.pkl','rb'))['road']
M=(contains_xy(road,g2[:,0],g2[:,1]).reshape(ns,no))&np.isfinite(Z)&VAL;c=no//2;M0=M.copy()
# only road joined to the lap at its own level counts: walk out from the centre line until the road ends or jumps (another street above or below)
J=lambda a,b_:np.isfinite(a)&(np.abs(np.nan_to_num(a)-np.nan_to_num(b_))<.2)
kr=np.cumprod(M[:,c+1:]&J(Z[:,c+1:],Z[:,c:-1]),axis=1).astype(bool);kl=np.cumprod((M[:,:c]&J(Z[:,:c],Z[:,1:c+1]))[:,::-1],axis=1)[:,::-1].astype(bool)
M=np.column_stack([kl,M[:,c:c+1],kr]);M[:,1:-1]&=M[:,:-2]&M[:,2:]                                   # the last half metre at each edge (gutter, curb, wall foot) moves with the road but does not shape it
print(f'lap {LT:.0f} m, grid {ns} x {no}, lap road at {M.mean()*100:.0f}% of grid nodes (other road at another level or not joined: {(M0&~M).mean()*100:.1f}%), lap centre on road {M[:,no//2].mean()*100:.1f}%')
# ---- smooth: along the lap SIG_S, across SIG_O, only road nodes count
def nconv(a,w,ss,so): A=G1(G1(np.where(w>0,a,0)*w,ss,axis=0,mode='wrap'),so,axis=1,mode='nearest');B=G1(G1(w,ss,axis=0,mode='wrap'),so,axis=1,mode='nearest');return np.where(B>.15,A/np.maximum(B,1e-9),np.nan)
Wm=M.astype(float);base=Z[:,c];Rs=nconv(Z-base[:,None],Wm,SIG_S/DS,1e-3)                    # along the lap, with the street's own grade taken out first, so a junction edge on a steep street is not pulled up or down
def across(R,w,sg):
    '''across the road: a straight line fitted through the nearby road nodes, so the crown is rounded but gutters and edges are not lifted or dropped'''
    g=lambda a:G1(a,sg,axis=1,mode='constant');R=np.nan_to_num(R);O=o[None,:];S0,S1,S2,T0,T1=g(w),g(w*O),g(w*O*O),g(w*R),g(w*O*R)
    m1=S1-O*S0;m2=S2-2*O*S1+O*O*S0;t1=T1-O*T0;det=S0*m2-m1*m1;ok=det>1e-6*np.maximum(S0,1e-9)**2
    return np.where(S0>.05,np.where(ok,(m2*T0-m1*t1)/np.where(ok,det,1),T0/np.maximum(S0,1e-9)),np.nan)
Zs=across(Rs,Wm,SIG_O/DO)+G1(base,SIG_S/DS,mode='wrap')[:,None]
# ---- crests and dips: the profile of the lanes may not bend faster than CREST g (crest) or SAG g (dip) asks of a car at lap speed
mid=np.abs(o)<=2.5;p=np.array([np.nanmean(Zs[i,mid][M[i,mid]]) if M[i,mid].any() else np.nan for i in range(ns)]);ok=np.isfinite(p);p=np.interp(s,s[ok],p[ok],period=LT)
q=p.copy();kmin=-CREST*GV/vu**2;kmax=SAG*GV/vu**2
curv=lambda q:np.gradient(np.gradient(G1(q,2/DS,mode='wrap'),DS),DS)
for it in range(600):
    a=curv(q);bad=(a<kmin)|(a>kmax)
    if not bad.any(): break
    w=np.clip(G1(bad.astype(float),6/DS,mode='wrap')*5,0,1);q=q*(1-w)+G1(q,5/DS,mode='wrap')*w
a=curv(q);print(f'profile: {it} rounds, crest/dip limit met {"everywhere" if not ((a<kmin)|(a>kmax)).any() else "NOT everywhere"}; profile moved up to {np.abs(q-p).max()*100:.0f} cm, over 5 cm along {(np.abs(q-p)>.05).sum()*DS:.0f} m')
DPf=q-p                                                                                              # the profile change, put on below over the whole width
# ---- change per grid node; beyond the road edge the change of the nearest road node across the street, fading out PAST metres from it
# side-street mouths (road much wider than the street's usual width here) keep most of their own shape, blending over MOUTH metres
from scipy.ndimage import median_filter
er=np.array([o[c+np.flatnonzero(M[i,c:])[-1]] if M[i,c:].any() else 0 for i in range(ns)]);el=np.array([-o[np.flatnonzero(M[i,:c+1])[0]] if M[i,:c+1].any() else 0 for i in range(ns)])
er=G1(median_filter(er,101,mode='wrap'),6/DS,mode='wrap');el=G1(median_filter(el,101,mode='wrap'),6/DS,mode='wrap')
WM=np.where(o[None,:]>=0,np.clip(1-(o[None,:]-er[:,None])/MOUTH,0,1),np.clip(1-(-o[None,:]-el[:,None])/MOUTH,0,1))
CAP=np.interp(np.abs(o),[4.,6.5],[.3,.06])[None,:]                                                # outside the lanes the road changes at most 6 cm (corners of side streets keep their shape)
Zs=np.where(M,Z+np.clip(np.nan_to_num(Zs-Z),-CAP,CAP),Zs)                                          # a lone road node with too few neighbours stays as it is
WP=np.where(o[None,:]>=0,np.clip(1-(o[None,:]-er[:,None])/8.,0,1),np.clip(1-(-o[None,:]-el[:,None])/8.,0,1))   # a stretched crest or dip covers the full width and eases into side streets over 8 m
Zs=np.where(M,Z+(Zs-Z)*WM+DPf[:,None]*WP,Zs+DPf[:,None]*WP)
D=np.where(M,Zs-Z,np.nan);past=np.full((ns,no),99.);Zn=Z.copy()
for i in range(ns):
    j=np.flatnonzero(M[i])
    if not len(j): D[i]=0;continue
    k=j[np.abs(np.arange(no)[:,None]-j[None,:]).argmin(1)];D[i]=np.where(M[i],D[i],D[i,k]);past[i]=np.abs(np.arange(no)-k)*DO;Zn[i]=Z[i,k]
D=np.nan_to_num(D);print(f'road change: median {np.median(np.abs(D[M]))*100:.1f} cm, 99% within {np.percentile(np.abs(D[M]),99)*100:.1f} cm, largest {np.abs(D[M]).max()*100:.1f} cm')
def bil(A,sv,ov):
    x=sv/DS;y=(ov+OMAX)/DO;i=np.floor(x).astype(int);j=np.clip(np.floor(y).astype(int),0,no-2);a=x-i;b=np.clip(y-j,0,1);i0=i%ns;i1=(i+1)%ns
    return A[i0,j]*(1-a)*(1-b)+A[i1,j]*a*(1-b)+A[i0,j+1]*(1-a)*b+A[i1,j+1]*a*b
# ---- pass 1: the change each vertex gets from the smoothed surface
k=kn5.read(RAW);raw=bytearray(k['raw']);kd=cKDTree(P);BIG=0;cand=[];names={}
MAIN=lambda nm:nm.startswith(('1ROAD','1GRASS','1PAVED')) and 'bridge' not in nm
for n in k['nodes']:
    if n['cls']!=2: continue
    assert n['name'] not in names,'two meshes share a name: '+n['name'];names[n['name']]=n
    V=np.frombuffer(raw,'<f4',n['nv']*11,n['v']).reshape(-1,11)[:,:3].astype(float);e=np.column_stack([V[:,0],-V[:,2]])
    dd,i=kd.query(e,distance_upper_bound=FADE+2)
    m=np.isfinite(dd)
    if not m.any(): continue
    i=i[m];dv=e[m]-P[i];al=(dv*f[i]).sum(1);ov=(dv*r[i]).sum(1);sv=(s[i]+al)%LT;y=V[m,1]
    use=(np.abs(al)<DS*1.5)&(np.abs(ov)<FADE)
    zr=bil(np.nan_to_num(Zn,nan=-999),sv,ov);use&=np.abs(y-zr)<LEVEL                                  # same level as the nearest lap road (not a deck or street above or below)
    wl=np.clip((FADE-np.abs(ov))/(FADE-CORE),0,1);pe=bil(past,sv,ov);we=np.clip(1-(pe-PAST[0])/(PAST[1]-PAST[0]),0,1);vw=np.clip(bil(VW,sv,ov),0,1);wm=bil(WM,sv,ov)
    onr=bil(Wm,sv,ov)>.999;zs=bil(np.nan_to_num(Zs),sv,ov);dlt=np.where(onr,zs-y,bil(D,sv,ov))*wl*we*vw;dlt=np.where(use,dlt,0)
    if np.abs(dlt).max(initial=0)>.5: BIG+=int((np.abs(dlt)>.5).sum());dlt=np.where(np.abs(dlt)>.5,0,dlt)
    free=use&onr&(wl>.999)&(we>.999)&(vw>.999)&(wm>.999)&MAIN(n['name'])
    cand.append((n,np.flatnonzero(m),y,dlt,free,onr&use))
# ---- pass 2: the lanes run smoothly over the triangles. Free road vertices take the heights that keep every line along the lap closest to
# the smoothed surface's own bend (1 m steps), while staying near the smoothed surface itself (weight LD). Everything else stays at pass 1.
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import lsqr
KEY=[];TG=[];FR=[];OWN=[];TRI=[];off=0
for n,idx,y,dlt,free,_ in cand:
    if not MAIN(n['name']): continue
    A=np.frombuffer(raw,'<f4',n['nv']*11,n['v']).reshape(-1,11)[:,:3].astype(float);tg=A[:,1].copy();tg[idx]+=dlt;fr=np.zeros(n['nv'],bool);fr[idx]=free
    KEY.append(np.round(A*1000).astype(np.int64));TG.append(tg);FR.append(fr);OWN.append((n['name'],off));TRI.append(np.frombuffer(raw,'<u2',n['ni'],n['i']).reshape(-1,3).astype(np.int64)+off);off+=n['nv']
KEY=np.concatenate(KEY);TG=np.concatenate(TG);FR=np.concatenate(FR);TRI=np.concatenate(TRI);XY=np.column_stack([KEY[:,0]/1000.,-KEY[:,2]/1000.])
_,gid,inv=np.unique(KEY,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();ng=inv.max()+1
gT=np.zeros(ng);gT[inv]=TG;gF=np.zeros(ng,bool);np.logical_or.at(gF,inv,FR);gXY=np.zeros((ng,2));gXY[inv]=XY
T3=inv[TRI];cen=gXY[T3].mean(1);keep=np.isfinite(kd.query(cen,distance_upper_bound=FADE+2)[0]);T3=T3[keep];cen=cen[keep];tkd=cKDTree(cen)
ok=M&(VW>.999)&(WM>.999);ii,jj=np.nonzero(ok);pts=G[ii,jj];_,cand_t=tkd.query(pts,k=16)
a_=gXY[T3[cand_t,0]];b_=gXY[T3[cand_t,1]];c_=gXY[T3[cand_t,2]];q_=pts[:,None,:]
den=(b_[...,1]-c_[...,1])*(a_[...,0]-c_[...,0])+(c_[...,0]-b_[...,0])*(a_[...,1]-c_[...,1]);den=np.where(np.abs(den)<1e-12,1e-12,den)
w0=((b_[...,1]-c_[...,1])*(q_[...,0]-c_[...,0])+(c_[...,0]-b_[...,0])*(q_[...,1]-c_[...,1]))/den;w1=((c_[...,1]-a_[...,1])*(q_[...,0]-c_[...,0])+(a_[...,0]-c_[...,0])*(q_[...,1]-c_[...,1]))/den;w2=1-w0-w1
inside=(w0>-1e-6)&(w1>-1e-6)&(w2>-1e-6);hh=w0*gT[T3[cand_t,0]]+w1*gT[T3[cand_t,1]]+w2*gT[T3[cand_t,2]];err=np.where(inside,np.abs(hh-Zs[ii,jj][:,None]),9)
best=err.argmin(1);found=err[np.arange(len(best)),best]<.5;tb=cand_t[np.arange(len(best)),best]
SV=np.full((ns,no,3),-1,np.int64);SW=np.zeros((ns,no,3));SV[ii[found],jj[found]]=T3[tb[found]];SW[ii[found],jj[found]]=np.column_stack([w0,w1,w2])[np.arange(len(best)),:,best][found] if False else np.stack([w0[np.arange(len(best)),best],w1[np.arange(len(best)),best],w2[np.arange(len(best)),best]],1)[found]
col=-np.ones(ng,np.int64);fv=np.flatnonzero(gF);col[fv]=np.arange(len(fv));R_=[];C_=[];X_=[];B_=[];nr=0
for di,dj,wt in((2,0,1.),(4,0,.5),(0,2,.6),(2,2,.5),(2,-2,.5)):                                     # 1 m and 2 m along each line, 1 m across, and both diagonals
    i0=np.arange(ns);im=(i0-di)%ns;ip=(i0+di)%ns;dist2=(di*DS)**2+(dj*DO)**2
    for j in range(max(dj,-dj),no-max(dj,-dj)):
        jm,jp=j-dj,j+dj;g=(SV[im,jm,0]>=0)&(SV[i0,j,0]>=0)&(SV[ip,jp,0]>=0)
        if not g.any(): continue
        rows=nr+np.arange(g.sum());nr+=g.sum();tgt=Zs[im[g],jm]-2*Zs[i0[g],j]+Zs[ip[g],jp];rhs=tgt.copy();sc=wt/dist2
        for ix,jx,cf in((im[g],jm,1.),(i0[g],j,-2.),(ip[g],jp,1.)):
            for kk in range(3):
                v=SV[ix,jx,kk];w=SW[ix,jx,kk]*cf;c=col[v];fx=c<0;rhs-=np.where(fx,w*gT[v],0)
                R_.append(rows[~fx]);C_.append(c[~fx]);X_.append(w[~fx]*sc)
        B_.append(rhs*sc)
LD=float(os.environ.get('LS_LD','.01'));nd=len(fv);R_.append(nr+np.arange(nd));C_.append(np.arange(nd));X_.append(np.full(nd,np.sqrt(LD)));B_.append(np.sqrt(LD)*gT[fv])
Amat=coo_matrix((np.concatenate(X_),(np.concatenate(R_),np.concatenate(C_))),shape=(nr+nd,nd)).tocsr();bvec=np.concatenate(B_)
x=lsqr(Amat,bvec-Amat@gT[fv],atol=1e-12,btol=1e-12,iter_lim=20000)[0];x=np.clip(x,-.04,.04);gT[fv]+=x
print(f'lanes over the triangles: {len(fv)} road vertices fitted on {nr} line samples ({found.mean()*100:.1f}% of samples found a triangle); moved from the smoothed surface 99% within {np.percentile(np.abs(x),99)*1000:.1f} mm, largest {np.abs(x).max()*1000:.1f} mm')
# ---- write the heights into the ground file
NE=0;NR=0;out=[];gpos=0
for n,idx,y,dlt,free,onr_ in cand:
    A=np.frombuffer(raw,'<f4',n['nv']*11,n['v']).reshape(-1,11).copy();ynew=A[idx,1]+dlt
    if MAIN(n['name']):
        o0=dict(OWN)[n['name']];ynew=gT[inv[o0+idx]]
    ch=np.abs(ynew-A[idx,1])>1e-5
    if not ch.any(): continue
    out.append((n['name'],idx[ch],ynew[ch].astype('<f4'),(ynew-A[idx,1])[ch]));NE+=int(ch.sum());NR+=int((onr_&ch).sum())
    A[idx[ch],1]=ynew[ch];raw[n['v']:n['v']+44*n['nv']]=A.astype('<f4').tobytes()
allD=np.concatenate([x_[3] for x_ in out]) if out else np.zeros(1)
print(f'vertices moved: {NE} in {len(out)} meshes ({NR} on the lap road); change 99% within {np.percentile(np.abs(allD),99)*100:.1f} cm, largest {np.abs(allD).max()*100:.1f} cm; left alone because over 50 cm: {BIG}')
np.savez('data/lapsmooth.npz',s=s,P=P,o=o,Z=Z,Zs=Zs,D=D,M=M,p=p,q=q,vu=vu,WM=WM,VW=VW,past=past,Zn=Zn,f=f,r=r)
if DRY: raise SystemExit('dry run: nothing written')
# ---- write: back up both files once, then the same change into the repainted copy, checking its meshes match vertex for vertex
os.makedirs('backup/ground_before_lapsmooth',exist_ok=True)
for fn in(RAW,SKIN):
    b='backup/ground_before_lapsmooth/'+fn.split('/')[1]+'_'+os.path.basename(fn)
    if not os.path.exists(b): shutil.copy2(fn,b)
ks=kn5.read(SKIN) if os.path.exists(SKIN) else None;sk=bytearray(ks['raw']) if ks else None;SN={n['name']:n for n in ks['nodes'] if n['cls']==2} if ks else {}
for name,idx,yn,_ in out:
    a=names[name];b=SN.get(name)
    if sk is None or b is None or a['nv']!=b['nv'] or not np.array_equal(np.frombuffer(k['raw'],'<f4',a['nv']*11,a['v']).reshape(-1,11)[:,:3],np.frombuffer(sk,'<f4',b['nv']*11,b['v']).reshape(-1,11)[:,:3]):
        sk=None;break
    B=np.frombuffer(sk,'<f4',b['nv']*11,b['v']).reshape(-1,11).copy();B[idx,1]=yn;sk[b['v']:b['v']+44*b['nv']]=B.astype('<f4').tobytes()
open(RAW,'wb').write(raw)
if sk is not None: open(SKIN,'wb').write(sk);print('written',RAW,SKIN)
else: print('written',RAW,'| the repainted copy is from an older ground file: run  skin.py ground  next')
open(MARK,'w').write(md5(RAW)+'\n')
