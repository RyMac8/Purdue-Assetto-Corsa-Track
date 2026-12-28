"""Spec -> geometry. Plain numpy, so it runs inside Blender and outside. x east, y north, z = height above the building's reference ground, metres.
Every piece is a face group: V points, T triangles (counter-clockwise seen from outside), uv in metres (u to the right, v up, seen from outside) or 0..1 for pictures, mat, lod, chart.
lod: 0 in every distance version that shows real walls, 1 = near and middle, 2 = near only. The far version is made from the wall outlines themselves (see build_blender.py). The spec format is described in references/spec.md"""
import numpy as np
Z=np.array([0,0,1.])
class Geo:
    def __init__(s,spec): s.sp=spec;s.F=[];s.far=[];s.solid=[];s.posts=[];s._c=0;s.build()
    def key(s): s._c+=1;return f'#{s._c}'
    def add(s,V,T,uv,mat,lod=0,chart=None,fit=False): s.F.append(dict(V=np.asarray(V,float),T=np.asarray(T,int).reshape(-1,3),uv=np.asarray(uv,float),mat=mat,lod=lod,chart=chart or s.key(),fit=fit))
    def poly(s,P,mat,lod=0,out=None,fit=False,chart=None,o=None):
        """flat, convex polygon; out = rough outside direction (turns it round if needed)"""
        P=np.asarray(P,float);n=sum(np.cross(P[i]-P[0],P[(i+1)%len(P)]-P[0]) for i in range(1,len(P)-1));l=np.linalg.norm(n)
        if l<1e-7: return
        n=n/l
        if out is not None and n@np.asarray(out,float)<0: P=P[::-1];n=-n
        if fit: uv=[[0,0],[1,0],[1,1],[0,1]]
        else:
            e=np.roll(P,-1,0)-P;h=np.cross(Z,n) if abs(n[2])<.995 else e[np.linalg.norm(e,axis=1).argmax()];h/=np.linalg.norm(h);v=np.cross(n,h);q=P if o is None else P-np.asarray(o);uv=np.c_[q@h,q@v]
        s.add(P,[[0,i,i+1] for i in range(1,len(P)-1)],uv,mat,lod,chart,fit)
    # ---- walls
    def wall(s,w):
        a,b=np.array(w['a'],float),np.array(w['b'],float);L=np.linalg.norm(b-a);u=(b-a)/L;n=np.array([u[1],-u[0]]);top=w['top'];top=[[0,top[0]],[L,top[1]]] if np.ndim(top[0])==0 else top;tx,ty=np.array(top,float).T;th=lambda x:np.interp(x,tx,ty);y0=w.get('y0',0.);dep=w.get('d',0.)
        pt=lambda x,y,d=0.:np.array([*(a+u*x+n*(d+dep)),y]);W=dict(w=w,pt=pt,L=L,u=u,n=n,th=th,id=w.get('id',s.key()));N3=np.array([*n,0]);O=[o for o in w.get('openings',[])];R=w.get('regions',[]);flush=[r for r in R if not r.get('d')]
        if w.get('only_far'):                                                        # a side the spec builds from single parts: this outline only serves the far version and the outline check
            s.far.append(dict(id=W['id'],P=[pt(0,y0),pt(L,y0)]+[pt(x,h) for x,h in zip(tx[::-1],ty[::-1])],o=pt(0,0),u=np.array([*u,0.]),n=N3,L=float(L),y0=float(y0),y1=float(ty.max())));return W
        X=sorted({0.,L,*[float(x) for x in tx if 0<x<L],*[float(np.clip(x,0,L)) for o in O+flush for x in o['r'][:2]]});X=[x for i,x in enumerate(X) if i==0 or x-X[i-1]>1e-4];cols=[]
        for x0,x1 in zip(X[:-1],X[1:]):
            m=(x0+x1)/2;Y={y0};t=min(th(x0),th(x1))
            for o in O+flush:
                if o['r'][0]<m<o['r'][1]: Y|={float(np.clip(y,y0,t)) for y in o['r'][2:]}
            Y=sorted(Y);Y=[y for i,y in enumerate(Y) if i==0 or y-Y[i-1]>1e-4]
            if t-Y[-1]<1e-4: Y=Y[:-1]
            C=[]
            for i,y in enumerate(Y):
                y1=Y[i+1] if i+1<len(Y) else None;my=(y+(y1 if y1 is not None else t))/2
                if any(o['r'][0]<m<o['r'][1] and o['r'][2]<my<o['r'][3] for o in O): continue
                mt=w['mat']
                for r in flush:
                    if r['r'][0]<m<r['r'][1] and r['r'][2]<my<r['r'][3]: mt=r['mat']
                C.append((y,y1,mt))
            cols.append((x0,x1,C))
        ys=[[] for _ in X]
        for i,(x0,x1,C) in enumerate(cols):
            for y,y1,_ in C:
                for k in(i,i+1): ys[k]+=[y]+([y1] if y1 is not None else [])
        for i,(x0,x1,C) in enumerate(cols):
            for y,y1,mt in C:
                def chain(k,x): e=th(x) if y1 is None else y1;return [y]+sorted({v for v in ys[k] if y+1e-4<v<e-1e-4})+[e]
                l,r=chain(i,x0),chain(i+1,x1);V=[pt(x0,v) for v in l]+[pt(x1,v) for v in r];uv=[[x0,v] for v in l]+[[x1,v] for v in r];T=[];p=q=0;k=len(l)
                while p<len(l)-1 or q<len(r)-1:
                    if q<len(r)-1 and (p==len(l)-1 or r[q+1]<=l[p+1]): T.append([p,k+q,k+q+1]);q+=1
                    else: T.append([p,k+q,p+1]);p+=1
                s.add(V,T,uv,mt,0,f"wall_{W['id']}")
        for r in R:
            if not r.get('d'): continue
            Q=[list(r['r'])]                                                         # a raised band or plinth leaves the openings free
            for o in O:
                e0,e1,e2,e3=o['r'];N=[]
                for q in Q:
                    if q[1]<=e0+1e-3 or q[0]>=e1-1e-3 or q[3]<=e2+1e-3 or q[2]>=e3-1e-3: N.append(q);continue
                    N+=[v for v in([q[0],e0,q[2],q[3]],[e1,q[1],q[2],q[3]],[max(q[0],e0),min(q[1],e1),q[2],e2],[max(q[0],e0),min(q[1],e1),e3,q[3]]) if v[1]-v[0]>1e-3 and v[3]-v[2]>1e-3]
                Q=N
            for q in Q: s.slab(W,q,0.,r['d'],r['mat'],r.get('lod',1),slope=r.get('slope') if len(Q)==1 else None)
        for o in O: s.opening(W,o)
        if w.get('thick'):                                                           # free-standing wall: ends, top and back
            t=w['thick'];bm=w.get('bmat',w['mat'])
            if w.get('back',True): s.poly([pt(L,y0,-t),pt(0,y0,-t),pt(0,th(0),-t),pt(L,th(L),-t)],bm,0,-N3)
            s.poly([pt(0,y0,-t),pt(0,y0),pt(0,th(0)),pt(0,th(0),-t)],bm,0,np.array([*-u,0]));s.poly([pt(L,y0),pt(L,y0,-t),pt(L,th(L),-t),pt(L,th(L))],bm,0,np.array([*u,0]));s.poly([pt(0,th(0)),pt(L,th(L)),pt(L,th(L),-t),pt(0,th(0),-t)],bm,0,Z)
        if w.get('far',True): s.far.append(dict(id=W['id'],P=[pt(0,y0),pt(L,y0)]+[pt(x,h) for x,h in zip(tx[::-1],ty[::-1])],o=pt(0,0),u=np.array([*u,0.]),n=N3,L=float(L),y0=float(y0),y1=float(ty.max())))
        return W
    def slab(s,W,r,d0,d1,mat,lod=1,faces='fltrb',slope=None,side=2):
        """flat box on a wall: r = [s0,s1,y0,y1] from depth d0 to d1 (plus = towards the street)"""
        p=W['pt'];x0,x1,y0,y1=r;yl,yr=(y1,y1) if slope is None else slope;n=np.array([*W['n'],0]);u=np.array([*W['u'],0])
        if 'f' in faces: s.poly([p(x0,y0,d1),p(x1,y0,d1),p(x1,yr,d1),p(x0,yl,d1)],mat,lod,n)
        if 'l' in faces: s.poly([p(x0,y0,d0),p(x0,y0,d1),p(x0,yl,d1),p(x0,yl,d0)],mat,side,-u)
        if 'r' in faces: s.poly([p(x1,y0,d1),p(x1,y0,d0),p(x1,yr,d0),p(x1,yr,d1)],mat,side,u)
        if 't' in faces: s.poly([p(x0,yl,d1),p(x1,yr,d1),p(x1,yr,d0),p(x0,yl,d0)],mat,side,Z)
        if 'b' in faces: s.poly([p(x0,y0,d0),p(x1,y0,d0),p(x1,y0,d1),p(x0,y0,d1)],mat,side,-Z)
    def opening(s,W,o):
        """window, door or plain recess, with real depth: reveal, casing, sill, frame, sashes, bars, glass"""
        p=W['pt'];x0,x1,y0,y1=o['r'];rc=o.get('recess',.10);fr=o.get('frame','white');fw=o.get('fw',.06);n=np.array([*W['n'],0]);u=np.array([*W['u'],0]);rv=o.get('reveal',fr);st=o.get('style','fixed');gl=o.get('glass','glass0')
        if st=='hole':                                                              # open bay (parking deck): only the thickness of the wall on the named sides, the spec builds what is behind it
            q=o.get('sides','lrtb');ys=y1-o.get('arch',0.)
            for k,P,d in(('l',[p(x0,y0,0),p(x0,y0,-rc),p(x0,ys,-rc),p(x0,ys,0)],u),('r',[p(x1,y0,-rc),p(x1,y0,0),p(x1,ys,0),p(x1,ys,-rc)],-u),('t',[p(x0,y1,-rc),p(x1,y1,-rc),p(x1,y1,0),p(x0,y1,0)],-Z),('b',[p(x0,y0,0),p(x1,y0,0),p(x1,y0,-rc),p(x0,y0,-rc)],Z)):
                if k in q: s.poly(P,rv,1,d)
            s.archtop(W,o,rc) if o.get('arch') else None;return
        s.poly([p(x0,y0,0),p(x0,y0,-rc),p(x0,y1,-rc),p(x0,y1,0)],rv,1,u);s.poly([p(x1,y0,-rc),p(x1,y0,0),p(x1,y1,0),p(x1,y1,-rc)],rv,1,-u);s.poly([p(x0,y1,-rc),p(x1,y1,-rc),p(x1,y1,0),p(x0,y1,0)],rv,1,-Z);s.poly([p(x0,y0,0),p(x1,y0,0),p(x1,y0,-rc),p(x0,y0,-rc)],rv,1,Z)
        if o.get('casing'):
            w,m=o['casing'][:2];t=o['casing'][2] if len(o['casing'])>2 else .025
            for r,f in(([x0-w,x0,y0-w,y1+w],'flrtb'),([x1,x1+w,y0-w,y1+w],'flrtb'),([x0,x1,y1,y1+w],'ftb'),([x0,x1,y0-w,y0],'ftb')): s.slab(W,r,0,t,m,1,f)
        if o.get('sill'): h,m=o['sill'][:2];d=o['sill'][2] if len(o['sill'])>2 else .05;e=o['sill'][3] if len(o['sill'])>3 else .05;s.slab(W,[x0-e,x1+e,y0-h,y0],0,d,m,1)
        if o.get('lintel'): h,m=o['lintel'][:2];e=o['lintel'][2] if len(o['lintel'])>2 else .1;s.slab(W,[x0-e,x1+e,y1,y1+h],0,.02,m,1)
        if st=='blank': s.poly([p(x0,y0,-rc),p(x1,y0,-rc),p(x1,y1,-rc),p(x0,y1,-rc)],gl,0,n,fit=bool(o.get('fitpic')));s.archtop(W,o,rc) if o.get('arch') else None;return
        if o.get('lights'):                                                         # several lights side by side with stone or wood posts between; pics = one picture per light
            k=o['lights'];mw=o.get('mw',.25);mm=o.get('mmat','stone');ws=(x1-x0-mw*(k-1))/k;pc=o.get('pics') or [gl]*k
            for i in range(k):
                a=x0+i*(ws+mw);s.sash(W,{**o,'r':[a,a+ws,y0,y1],'glass':pc[i%len(pc)]},rc,fr,fw,st)
                if i: s.slab(W,[a-mw,a,y0,y1],-rc,-.04 if rc>.08 else 0.,mm,1,'flr',side=1)
            if o.get('transom'): s.slab(W,[x0,x1,o['transom'][0]-o['transom'][1]/2,o['transom'][0]+o['transom'][1]/2],-rc,-.03,mm,1,'ftb')
        else: s.sash(W,o,rc,fr,fw,st)
        if o.get('arch'): s.archtop(W,o,rc)
    def archtop(s,W,o,rc):
        """closes the corners above a round, segment or pointed arch: the opening reaches y1 at its crown and springs at y1 - arch"""
        p=W['pt'];x0,x1,y0,y1=o['r'];h=o['arch'];n=np.array([*W['n'],0]);k=o.get('seg',8);c=(x0+x1)/2;a=(x1-x0)/2;R=(a*a+h*h)/(2*h);t=np.linspace(-1,1,k+1);f=lambda x,r=0.:y1-R+np.sqrt(np.maximum((R+r)**2-(x-c)**2,0));X=c+a*np.sin(t*np.pi/2)*1. if h>.8*a else c+a*t
        Y=f(X);Y[[0,-1]]=y1-h;w,m=(o.get('band') or [0,None])[:2];d=.05
        for i in range(k):
            q=[p(X[i],Y[i]),p(X[i+1],Y[i+1]),p(X[i+1],y1),p(X[i],y1)]
            if max(y1-Y[i],y1-Y[i+1])>.01: s.poly(q if min(y1-Y[i],y1-Y[i+1])>.004 else (q[:3] if y1-Y[i]<=.004 else [q[0],q[1],q[3]]),o.get('fill',W['w']['mat']),0,n,chart=f"wall_{W['id']}",o=p(0,0))
            s.poly([p(X[i],Y[i],0),p(X[i+1],Y[i+1],0),p(X[i+1],Y[i+1],-rc),p(X[i],Y[i],-rc)],m or o.get('reveal','white'),1,[0,0,-1])
            if m:
                e=lambda j:np.array([X[j]-c,Y[j]-(y1-R)])*(R+w)/R+[c,y1-R];A,B=e(i),e(i+1);s.poly([p(X[i],Y[i],d),p(X[i+1],Y[i+1],d),p(*B,d),p(*A,d)],m,1,n);s.poly([p(*A,0),p(*A,d),p(*B,d),p(*B,0)],m,2,[0,0,1])
    def sash(s,W,o,rc,fr,fw,st):
        p=W['pt'];x0,x1,y0,y1=o['r'];n=np.array([*W['n'],0]);gl=o.get('glass','glass0')
        g=-rc;ff=g+.045                                                            # glass depth, frame front
        bars=[[x0,x0+fw,y0,y1],[x1-fw,x1,y0,y1],[x0+fw,x1-fw,y1-fw,y1],[x0+fw,x1-fw,y0,y0+(o.get('bottom') or fw)]];gx0,gx1,gy0,gy1=x0+fw,x1-fw,y0+(o.get('bottom') or fw),y1-fw
        for r,f in zip(bars,('fr','fl','fb','ft')): s.slab(W,r,g,ff,fr,1,f)
        m=o.get('bar',fw*.8);cx,cy=(gx0+gx1)/2,(gy0+gy1)/2+o.get('rail',0.)
        if st in('slider','double'): s.slab(W,[cx-m/2,cx+m/2,gy0,gy1],g,ff-.01,fr,1,'flr')
        if st=='hung': s.slab(W,[gx0,gx1,cy-m/2,cy+m/2],g,ff-.005,fr,1,'ftb')
        if o.get('grid'):
            nx,ny=o['grid'];t=o.get('muntin',.022)
            for i in range(1,nx): x=gx0+(gx1-gx0)*i/nx;s.slab(W,[x-t/2,x+t/2,gy0,gy1],g,g+.02,fr,1,'f')
            for j in range(1,ny): y=gy0+(gy1-gy0)*j/ny;s.slab(W,[gx0,gx1,y-t/2,y+t/2],g,g+.021,fr,1,'f')
        if st=='door' and o.get('handle',True): h=o.get('hand',1);x=gx1-.02 if h>0 else gx0-.03;s.slab(W,[x,x+.05,y0+.95,y0+1.15],ff,ff+.05,o.get('metal','metal'),2)
        s.poly([p(gx0,gy0,g),p(gx1,gy0,g),p(gx1,gy1,g),p(gx0,gy1,g)],gl,0,n,fit=True)
        for d in o.get('decals',[]): a,b,c,e=d['r'];s.poly([p(a,c,g+.006),p(b,c,g+.006),p(b,e,g+.006),p(a,e,g+.006)],d['mat'],1,n,fit=True)
    # ---- other pieces
    def box(s,e):
        a=np.radians(e.get('az',90.));u=np.array([np.sin(a),np.cos(a),0.]);v=np.array([-u[1],u[0],0.]);c=np.array([*e['p'],0.]);l,w=np.array(e['size'])/2.;y0,y1=e['y'];m=e['mat'];m=m if isinstance(m,dict) else dict(all=m);g=lambda k:m.get(k,m['all']);q=lambda i,j,h:c+u*l*i+v*w*j+Z*h;L=e.get('lod',1);f=e.get('fit',())
        s.poly([q(-1,-1,y0),q(1,-1,y0),q(1,-1,y1),q(-1,-1,y1)],g('front'),L,-v,'front' in f);s.poly([q(1,1,y0),q(-1,1,y0),q(-1,1,y1),q(1,1,y1)],g('back'),L,v,'back' in f)
        s.poly([q(1,-1,y0),q(1,1,y0),q(1,1,y1),q(1,-1,y1)],g('right'),L,u,'right' in f);s.poly([q(-1,1,y0),q(-1,-1,y0),q(-1,-1,y1),q(-1,1,y1)],g('left'),L,-u,'left' in f)
        s.poly([q(-1,-1,y1),q(1,-1,y1),q(1,1,y1),q(-1,1,y1)],g('top'),L,Z);s.poly([q(-1,1,y0),q(1,1,y0),q(1,-1,y0),q(-1,-1,y0)],g('bottom'),L,-Z) if e.get('under',True) else None
        if e.get('solid'): s.solid.append(([q(i,j,0)[:2].tolist() for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],y0,y1))
    def prism(s,e):
        """upright block over a convex or simple ring of corners, e.g. a terrace wall or a chimney"""
        R=np.array(e['ring'],float);A=(R[:,0]*np.roll(R[:,1],-1)-np.roll(R[:,0],-1)*R[:,1]).sum();R=R if A>0 else R[::-1];y0,y1=e['y'];L=e.get('lod',0);hs=np.broadcast_to(np.array(e.get('top',y1),float),len(R));hs=hs if A>0 else hs[::-1]
        for i in range(len(R)):
            a,b=R[i],R[(i+1)%len(R)];l=np.linalg.norm(b-a)
            if l>1e-3: u=(b-a)/l;s.poly([[*a,y0],[*b,y0],[*b,hs[(i+1)%len(R)]],[*a,hs[i]]],e['mat'],L,[u[1],-u[0],0],o=[*a,0])
        s.poly([[*p,h] for p,h in zip(R,hs)],e.get('cap',e['mat']),L,Z)
        if e.get('solid'): s.solid.append((R.tolist(),y0,float(hs.max())))
    def tube(s,e):
        P=np.array(e['path'],float);r=e['r'];n=e.get('n',6);L=e.get('lod',2);k=e.get('phase',0.5);R=[]
        for i in range(len(P)):
            d=P[min(i+1,len(P)-1)]-P[max(i-1,0)];d/=np.linalg.norm(d);h=np.cross(Z,d) if abs(d[2])<.95 else np.array([1.,0,0]);h/=np.linalg.norm(h);v=np.cross(d,h);R.append([P[i]+r*(h*np.cos(t)+v*np.sin(t)) for t in(np.arange(n)+k)*2*np.pi/n])
        R=np.array(R);c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
        for i in range(len(P)-1):
            ch=s.key()
            for j in range(n): q=(j+1)%n;V=[R[i,j],R[i,q],R[i+1,q],R[i+1,j]];w=2*r*np.sin(np.pi/n);s.add(V,[[0,1,2],[0,2,3]],[[j*w,c[i]],[(j+1)*w,c[i]],[(j+1)*w,c[i+1]],[j*w,c[i+1]]],e['mat'],L,ch)
        if e.get('caps'): s.poly(R[-1],e['mat'],L,P[-1]-P[-2]);s.poly(R[0],e['mat'],L,P[0]-P[1])
        if e.get('solid'): s.posts.append((float(P[0][0]),float(P[0][1]),float(P[:,2].min()),float(r)))
    def lathe(s,e):
        c=np.array(e['p'],float);n=e.get('n',12);t=np.arange(n)*2*np.pi/n;D=np.c_[np.cos(t),np.sin(t)];L=e.get('lod',1)
        for (r0,h0),(r1,h1) in zip(e['prof'][:-1],e['prof'][1:]):
            ch=s.key();l=np.hypot(r1-r0,h1-h0)
            for j in range(n):
                q=(j+1)%n;V=[];uv=[];w=2*max(r0,r1)*np.sin(np.pi/n)
                for r,h,i,uu,vv in((r0,h0,j,j,0),(r0,h0,q,j+1,0),(r1,h1,q,j+1,l),(r1,h1,j,j,l)): V.append([*(c+D[i]*r),h]);uv.append([uu*w,vv])
                s.add(V,[[0,1,2]] if r1<1e-6 else [[0,2,3]] if r0<1e-6 else [[0,1,2],[0,2,3]],uv,e['mat'],L,ch)
    def plate(s,e):
        """sign of any outline: top and bottom edge given at the same distances along it, picture stretched over its bounding box"""
        o=np.array([*e['p'],0.]);u=np.array([*e['q'],0.])-o;u/=np.linalg.norm(u);n=np.array([u[1],-u[0],0.]);t,b=np.array(e['top'],float),np.array(e['bottom'],float);d=e.get('depth',.1);x0,x1,y0,y1=t[:,0].min(),t[:,0].max(),b[:,1].min(),t[:,1].max();k=len(t)
        for sg,off,m in((1,d/2,e['mat']),(-1,-d/2,e.get('back',e['mat']))):
            P=np.r_[[o+u*x+Z*y+n*off for x,y in b],[o+u*x+Z*y+n*off for x,y in t]];q=np.r_[b,t];uv=np.c_[(q[:,0]-x0)/(x1-x0),(q[:,1]-y0)/(y1-y0)];T=[w for i in range(k-1) for w in((i,i+1,k+i+1),(i,k+i+1,k+i))]
            if sg<0: uv[:,0]=1-uv[:,0];T=[w[::-1] for w in T]
            s.F.append(dict(V=P,T=np.array(T),uv=uv,mat=m,lod=e.get('lod',1),chart=s.key(),fit=True,size=[x1-x0,y1-y0]))
        for i in range(k-1):
            for c,up in((t,1),(b,-1)): a,f=c[i],c[i+1];g=lambda q,w:o+u*q[0]+Z*q[1]+n*w*d/2;s.poly([g(a,1),g(f,1),g(f,-1),g(a,-1)],e.get('edge','metal'),2,Z*up)
        for i,w in((0,-1),(k-1,1)): s.poly([o+u*c[0]+Z*c[1]+n*v*d/2 for c,v in((b[i],1),(b[i],-1),(t[i],-1),(t[i],1))],e.get('edge','metal'),2,u*w)
    def lights(s,e):
        """string of small bulbs on a thin cable"""
        P=np.array(e['path'],float);c=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];at=lambda t:np.array([np.interp(t,c,P[:,k]) for k in range(3)]);N=int(c[-1]/e.get('step',.4));sag=e.get('sag',.04);pts=[]
        for i in range(N+1): q=at(i*c[-1]/N);q[2]-=sag*np.sin(np.pi*((i%6)/6));pts.append(q);b=.022;s.box(dict(p=q[:2],size=[2*b,2*b],y=[q[2]-.085,q[2]-.015],mat=e['bulb'],lod=2,under=False))
        s.tube(dict(path=pts,r=.008,n=3,mat=e['mat'],lod=2))
    def roof(s,e):
        pts=e['pts'];g=lambda k:np.array(pts[k] if isinstance(k,str) else k,float);t=e.get('thick',0.)
        for f in e['faces']: s.poly([g(k)+Z*t for k in f],e['mat'],0,Z)
        if e.get('eave'):
            E=[g(k) for k in e['eave']];h=e.get('fascia',.2);W=e.get('inner');n=len(E);A=sum(E[i][0]*E[(i+1)%n][1]-E[(i+1)%n][0]*E[i][1] for i in range(n))
            for i in range(n):
                a,b=E[i],E[(i+1)%n];d=(b-a)[:2];d/=np.linalg.norm(d);o=np.array([d[1],-d[0],0])*(1 if A>0 else -1);s.poly([a-Z*h,b-Z*h,b+Z*t,a+Z*t],e.get('fmat','white'),0,o)
                if W:
                    c,q=np.array(W[(i+1)%n],float),np.array(W[i],float);s.poly([a-Z*h,b-Z*h,[*c[:2],b[2]-h]],e.get('smat',e.get('fmat','white')),1,-Z);s.poly([a-Z*h,[*c[:2],b[2]-h],[*q[:2],a[2]-h]],e.get('smat',e.get('fmat','white')),1,-Z)
    def build(s):
        for w in s.sp.get('walls',[]): s.wall(w)
        for r in s.sp.get('roofs',[]): s.roof(r)
        for e in s.sp.get('extras',[]):
            k=e['k']
            if k=='poly': s.poly(e['p'],e['mat'],e.get('lod',1),e.get('out'),e.get('fit',False))
            else: getattr(s,k)(e)
        s.walls={w.get('id'):w for w in s.sp.get('walls',[])}
    def tris(s,l): return sum(len(f['T']) for f in s.F if f['lod']<=l)
