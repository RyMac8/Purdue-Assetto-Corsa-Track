"""From points read off the screen to metres. Works on data/buildings/<id>/trace.json:
 views : name -> {src, year, w, h, and either (lat, lon, heading, tilt, fov) as in a Street View address (tilt 90 = level, fov = vertical) or (photo id from photos.json); pin: true keeps the camera where it is; focal_free: .5 lets the zoom be solved too (Street View's fov number does not always match the screen picture: check with points of known position); loose: 4 lets it move 4 x further, for visitors' panoramas whose place and compass are rough}
 points: name -> {xyz:[east, north, height above the reference ground or null], s:[sigma_xy, sigma_h] or [sigma_x, sigma_y, sigma_h] (how far it may move, m), obs:{view:[px, py]}}        px from the left, py from the top; py or px may be null when only one is clear
 lines : [[p, q], ...] points that stand exactly above each other (same east/north)      level: [[p, q], ...] points at the same height
 azimuth + square: {along:[[p,q],...], across:[[p,q],...]}: a house with right angles. azimuth = compass direction of its long axis; the points of an 'along' pair lie on one line in that direction, 'across' at right angles to it
 slant : [[p, q, degrees], ...] both points on one straight wall that is not at right angles to the rest; degrees = compass direction the wall faces
 walls : name -> [p_left, p_right]  (seen from outside)
 read  : wall -> view -> {label: [x0, y0, x1, y1] or [px, py]}         things to measure
trace.py solve <id>   cameras and points together (least squares); prints the error of every point; writes trace_out.json
trace.py read <id>    every item in 'read' -> metres along the wall and height above the building's reference ground, and how well two views agree"""
from rb import *
from scipy.optimize import least_squares
def cam_prior(v,D,gz):
    if 'lat' in v:
        p=ll([(v['lat'],v['lon'])])[0];f=v['h']/2/np.tan(np.radians(v['fov']/2));return np.r_[p,float(gz([p])[0])+v.get('up',2.5),np.radians(v['heading']),np.radians(v['tilt']-90),0.,np.log(f)],[2.0,2.0,.5,np.radians(1.5),np.radians(1.2),np.radians(1.5),v.get('focal_free',.004)]
    P=jload(f'{D}/photos.json')[v['photo']];p=np.array(P['pos']);c=P['camera'];f=(c['camera_parameters'] or [.75])[0]*max(v['w'],v['h']);return np.r_[p,float(gz([p])[0])+1.5,np.radians(P['heading']),np.radians(v.get('pitch',0)),0.,np.log(f)],[4.,4.,.6,np.radians(6),np.radians(6),np.radians(3),.10]
def axes(c):
    """camera axes in the world: right, up, forward (x east, y north, z up)"""
    y,p,r=c[3:6];f=np.array([np.sin(y)*np.cos(p),np.cos(y)*np.cos(p),np.sin(p)]);R=np.array([np.cos(y),-np.sin(y),0.]);U=np.cross(R,f);return R*np.cos(r)+U*np.sin(r),U*np.cos(r)-R*np.sin(r),f
def proj(c,X,v):
    R,U,F=axes(c);d=np.asarray(X)-c[:3];z=max(d@F,.1);f=np.exp(c[6]);x,y=d@R/z,d@U/z;k=v.get('k',[0,0]);r=x*x+y*y;s=1+k[0]*r+k[1]*r*r;return np.array([v['w']/2+f*x*s,v['h']/2-f*y*s])
def ray(c,px,v):
    R,U,F=axes(c);f=np.exp(c[6]);x0,y0=(px[0]-v['w']/2)/f,(v['h']/2-px[1])/f;x,y=x0,y0;k=v.get('k',[0,0])
    for _ in range(8): r=x*x+y*y;s=1+k[0]*r+k[1]*r*r;x,y=x0/s,y0/s
    d=R*x+U*y+F;return d/np.linalg.norm(d)
def hit(c,px,v,a,b):
    """where the line of sight meets the upright wall through a and b: metres from a, height"""
    d=ray(c,px,v);u=(b-a)[:2];l=np.linalg.norm(u);u=u/l;n=np.array([u[1],-u[0]]);t=((a[:2]-c[:2])@n)/(d[:2]@n);q=c[:3]+d*t;return float((q[:2]-a[:2])@u),float(q[2]),float(abs(d[:2]@n)/np.linalg.norm(d[:2])),float(t)
def load(id):
    D=f'{DB}/{id}';T=jload(f'{D}/trace.json')
    for v in T['views'].values():
        if 'photo' in v: v['k']=list((jload(f'{D}/photos.json')[v['photo']]['camera']['camera_parameters'] or [0,0,0])[1:3])
    return D,T
def lm(F,z,jac,n=200):
    """same task as least_squares(loss='soft_l1'), but with normal equations: many times faster when there are over 700 unknowns"""
    from types import SimpleNamespace
    cost=lambda r:float((2*(np.sqrt(1+r*r)-1)).sum())/2;mu=1e-3;r=F(z);c=cost(r);k=0
    while k<n:
        k+=1;J=jac(z);w=1/np.sqrt(1+r*r);A=(J*w[:,None]).T@J;g=J.T@(w*r);d=np.diag(A).copy();ok=False
        for _ in range(12):
            st=np.linalg.solve(A+np.diag(mu*d+1e-12),-g);r2=F(z+st);c2=cost(r2)
            if c2<c: ok=True;break
            mu*=5
        if not ok: break
        dc=c-c2;z=z+st;r=r2;c=c2;mu=max(mu/8,1e-9)
        if dc<1e-9*c+1e-10 or np.abs(st).max()<1e-7: break
    J=jac(z);w=(1+r*r)**-.75;print(f'solved with normal equations: {k} rounds, cost {c:.3f}');return SimpleNamespace(x=z,jac=J*w[:,None])
def solve(id):
    D,T=load(id);gz=surf();V=T['views'];P=T['points'];vn=list(V);pn=list(P);pr=[cam_prior(V[n],D,gz) for n in vn];C0=np.array([p[0] for p in pr]);SC=np.array([p[1] for p in pr])*np.array([[V[n].get('loose',1.)]*6+[1.] for n in vn]);y0=jload(f'{D}/facts.json')['ground']['reference']
    SC=np.where([[V[n].get('pin',False)]*7 for n in vn],1e-4,SC);X0_=np.array([[*P[n]['xyz'][:2],y0+(P[n]['xyz'][2] if P[n]['xyz'][2] is not None else 3.)] for n in pn],float);SP=np.array([[P[n].get('s',[.5,.5])[0],P[n].get('s',[.5,.5])[-2]]+[P[n].get('s',[.5,.5])[-1] if P[n]['xyz'][2] is not None else 30.] for n in pn]);o=[(vn.index(a),i,q) for i,n in enumerate(pn) for a,q in P[n].get('obs',{}).items()];nc=len(vn)*7
    for a in V:                                                          # views taken from the same spot share their position
        pass
    same=[(i,j) for i in range(len(vn)) for j in range(i) if 'lat' in V[vn[i]] and 'lat' in V[vn[j]] and (V[vn[i]]['lat'],V[vn[i]]['lon'])==(V[vn[j]]['lat'],V[vn[j]]['lon'])];L=[(pn.index(a),pn.index(b)) for a,b in T.get('lines',[])];E=[(pn.index(a),pn.index(b)) for a,b in T.get('level',[])];N=T.get('noise_px',1.5)
    az=np.radians(T.get('azimuth',0.));ax=dict(across=np.array([np.sin(az),np.cos(az)]),along=np.array([np.cos(az),-np.sin(az)]));Q=[(pn.index(a),pn.index(b),ax['along' if w=='along' else 'across']) for w in('along','across') for a,b in T.get('square',{}).get(w,[])]+[(pn.index(a),pn.index(b),np.array([np.sin(np.radians(q)),np.cos(np.radians(q))])) for a,b,q in T.get('slant',[])]
    def F(z):
        C=C0+z[:nc].reshape(-1,7)*SC;X=X0_+z[nc:].reshape(-1,3)*SP;r=[]
        for c,i,q in o:
            w=proj(C[c],X[i],V[vn[c]]);r+=[(w[k]-q[k])/N if q[k] is not None else 0. for k in(0,1)]
        for i,j in same: r+=list((C[i,:6]-C[j,:6]-np.where(np.arange(6)>2,C0[i,:6]-C0[j,:6],0))/np.array([.02,.02,.02,.003,.003,.003]))
        for a,b in L: r+=list((X[a,:2]-X[b,:2])/.02)
        for a,b in E: r+=[(X[a,2]-X[b,2])/.04]
        for a,b,k in Q: d=X[b,:2]-X[a,:2];r+=[float(d@k)/.03]
        return np.r_[r,z]
    from scipy.optimize._numdiff import approx_derivative,group_columns   # most entries are zero: columns that share no row are worked out together
    z0=np.zeros(nc+3*len(pn));g=np.random.default_rng(0);S_=sum(np.abs(approx_derivative(F,z0+g.normal(0,.05,len(z0)),method='2-point')) for _ in(0,1))>0;gr=group_columns(S_);jac=lambda z:approx_derivative(F,z,method='2-point',sparsity=(S_,gr)).toarray()
    s=least_squares(F,z0,jac,loss='soft_l1',x_scale='jac',max_nfev=400) if len(z0)<700 or os.environ.get('SVD') else lm(F,z0,jac);C=C0+s.x[:nc].reshape(-1,7)*SC;X=X0_+s.x[nc:].reshape(-1,3)*SP;J=np.linalg.pinv(s.jac.T@s.jac);sd=np.sqrt(np.diag(J))[nc:].reshape(-1,3)*SP
    for n,c,c0 in zip(vn,C,C0): print(f"view {n:8s} moved {np.linalg.norm(c[:2]-c0[:2]):.2f} m, height {c[2]-y0:+.2f}, heading {np.degrees(c[3]-c0[3]):+.2f}, tilt {np.degrees(c[4]-c0[4]):+.2f}, roll {np.degrees(c[5]):+.2f}, focal x{np.exp(c[6]-c0[6]):.3f}")
    e=[]
    for c,i,q in o: w=proj(C[c],X[i],V[vn[c]]);d=[w[k]-q[k] if q[k] is not None else 0. for k in(0,1)];e.append(np.hypot(*d));print(f"  {pn[i]:12s} {vn[c]:8s} off {d[0]:+6.1f} {d[1]:+6.1f} px") if np.hypot(*d)>2*N else None
    print(f"{len(o)} sightings, median error {np.median(e):.2f} px, largest {max(e):.1f} px")
    for n,x,d,x0 in zip(pn,X,sd,X0_): print(f"  {n:12s} {x[0]:9.2f} {x[1]:9.2f}  h {x[2]-y0:6.2f}  +-{np.hypot(*d[:2]):.2f}/{d[2]:.2f} m   moved {np.hypot(*(x-x0)[:2]):.2f}")
    jsave(f'{D}/trace_out.json',dict(reference=y0,views={n:c.tolist() for n,c in zip(vn,C)},points={n:x.round(3).tolist() for n,x in zip(pn,X)},sigma={n:d.round(3).tolist() for n,d in zip(pn,sd)},median_px=float(np.median(e))))
def read(id):
    D,T=load(id);O=jload(f'{D}/trace_out.json');y0=O['reference'];R={};by={}
    for w,W in T['read'].items():
        a,b=[np.array(O['points'][p]) for p in T['walls'][w][:2]]
        if len(T['walls'][w])>2: d=(b-a)[:2]/np.linalg.norm((b-a)[:2]);f=np.array([-d[1],d[0],0])*T['walls'][w][2];a,b=a+f,b+f          # third entry: metres this plane is set back behind the wall (a recessed door)
        print(f'wall {w}: {np.linalg.norm((b-a)[:2]):.2f} m')
        for vn,I in W.items():
            for n,q in I.items():
                hid=[dict(l='s0',r='s1',b='y0',t='y1')[z] for z in q[4]] if len(q)==5 else [];q=q[:4]                    # fifth entry, letters l r b t: this edge is covered in this photo, do not measure it here
                h=[hit(np.array(O['views'][vn]),p,T['views'][vn],a,b) for p in ([q[:2],q[2:]] if len(q)==4 else [q])];s=sorted(z[0] for z in h);y=sorted(z[1]-y0 for z in h);r=dict(s0=round(s[0],2),s1=round(s[-1],2),y0=round(y[0],2),y1=round(y[-1],2),view=vn,cm_per_px=round(h[0][3]/np.exp(O['views'][vn][6])/max(h[0][2],.05)*100,1),hid=hid);by.setdefault((w,n),[]).append(r)
        for (w_,n),L in by.items():
            if w_!=w: continue
            L.sort(key=lambda r:r['cm_per_px']);r=dict(L[0]);D4=('s0','s1','y0','y1');r.update({k:next((q[k] for q in L if k not in q['hid']),r[k]) for k in r.pop('hid')});t='' if len(L)<2 else ' | other view off '+', '.join(' '.join('hidden' if k in q['hid'] else f'{q[k]-r[k]:+.2f}' for k in D4) for q in L[1:])
            R.setdefault(w,{})[n]=r;print(f"  {n:14s} along {r['s0']:6.2f} - {r['s1']:6.2f}   up {r['y0']:6.2f} - {r['y1']:6.2f}   [{r['view']}, {r['cm_per_px']} cm/px]{t}")
    x=[]
    for L in by.values():
        for k in('s0','s1','y0','y1'): e=[q[k] for q in L if k not in q['hid']];x+=[abs(v-e[0]) for v in e[1:]]
    nh=sum(len(q['hid']) for L in by.values() for q in L);print(f'{nh} edges marked as covered in a photo and left out there') if nh else None
    if x: jsave(f'{D}/views_agree.json',dict(n=len(x),median=float(np.median(x)),q90=float(np.quantile(x,.9)),max=float(max(x))));print(f'{len(x)} edges seen twice: half within {np.median(x):.2f} m, 90% within {np.quantile(x,.9):.2f} m')
    if not x and os.path.exists(f'{D}/views_agree.json'): os.remove(f'{D}/views_agree.json')   # nothing seen twice any more: an old result would be wrong
    jsave(f'{D}/measured.json',R)
if __name__=='__main__': dict(solve=solve,read=read)[sys.argv[1]](int(sys.argv[2]))
