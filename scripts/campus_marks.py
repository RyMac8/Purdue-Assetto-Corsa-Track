"""Campus landmarks: Bell Tower, Engineering Fountain, Mackey Arena, Ross-Ade Stadium. Positions and heights from the laser scan, shapes from street photos (looked at) and the CC0 aerial photo; the upper part of the Bell Tower is partly a guess."""
import numpy as np
from common import *
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
from shapely import contains_xy,prepare
TOWER=(-897.,-24.);FOUNT=(-872.7,127.3);MACKEY=(-1076.,646.,74144839);STAD=614516704;PRESS=1193765873
def marks(face,FR,gz,col,E,top,photo):
    W={x['id']:x for x in E if x['type']=='way'};poly=lambda i:Polygon(ll([(p['lat'],p['lon']) for p in W[i]['geometry']])).buffer(0)
    def ring(c,hw,y0,y1,m,skip=False):
        """square block, hw = half width"""
        P=[(c[0]+a*hw,c[1]+b*hw) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
        for i in range(4): a,b=P[i],P[(i+1)%4];n=[(0,-1),(1,0),(0,1),(-1,0)][i];face(m,[[a[0],y0,-a[1]],[b[0],y0,-b[1]],[b[0],y1,-b[1]],[a[0],y1,-a[1]]],[n[0],0,-n[1]])
        if not skip: face(m,[[q[0],y1,-q[1]] for q in P],[0,1,0]);face(m,[[q[0],y0,-q[1]] for q in P],[0,-1,0])
    S=[((-1,0),(1,0),(0,-1)),((0,-1),(0,1),(1,0)),((1,0),(-1,0),(0,1)),((0,1),(0,-1),(-1,0))]
    def disc(m,c,n,r,o,k=24,r0=0.):
        u=np.array([-n[1],n[0]]);p=[[c[0]+n[0]*o+u[0]*r*np.cos(a),c[2]+r*np.sin(a),-(c[1]+n[1]*o+u[1]*r*np.cos(a))] for a in np.linspace(0,2*np.pi,k,endpoint=False)];face(m,p,[n[0],0,-n[1]])
    # ---- Bell Tower: limestone base with arches, brick shaft with light bands, clock stage, open belfry, steep roof; 47.5 m
    c=np.array(TOWER);y=float(gz([c])[0]);ring(c,3.5,y-.4,y+1.2,'st_lime');ring(c,3.2,y+1.2,y+8.6,'st_lime');ring(c,3.45,y+8.6,y+9.3,'st_lime')
    for a,b,n in S:
        a,b,n=[np.array(v,float) for v in(a,b,n)];u=b-a;u/=np.linalg.norm(u);o=c+n*3.2
        FR.arch(o-u*5,u,n,5.,2.5,y+1.2,y+7.2,.04,'st_black')
        for q in(-2.55,2.55): FR.box('st_lime',o+u*(q-.45),o+u*(q+.45),n,0,.18,y+1.2,y+8.6,skip='b')
    ring(c,2.75,y+9.3,y+31.,'brk_red',True)
    for h in(14.2,19.6,25.): ring(c,2.82,y+h,y+h+.45,'st_lime')
    for a,b,n in S:
        a,b,n=[np.array(v,float) for v in(a,b,n)];u=b-a;u/=np.linalg.norm(u);o=c+n*2.75
        for q in(-2.35,2.35): FR.box('brk_red',o+u*(q-.4),o+u*(q+.4),n,0,.16,y+9.3,y+31.,skip='b')
        for h in(11.,16.3,21.7,27.): FR.box('st_black',o-u*.16,o+u*.16,n,0,.03,y+h,y+h+1.9)
    ring(c,3.05,y+31.,y+31.7,'st_lime');ring(c,2.65,y+31.7,y+36.,'st_offwhite');ring(c,2.95,y+36.,y+36.5,'st_lime')
    for a,b,n in S:
        a,b,n=[np.array(v,float) for v in(a,b,n)];u=b-a;u/=np.linalg.norm(u);p=(*c,y+33.85)
        disc('st_black',p,n,1.62,2.68);disc('st_offwhite',p,n,1.48,2.70)
        for k in range(12):
            an=np.radians(30*k);d=np.array([np.sin(an),np.cos(an)]);q=c+n*2.715
            P=[(d*r+np.array([d[1],-d[0]])*w) for r,w in((1.18,-.04),(1.18,.04),(1.40,.04),(1.40,-.04))];face('st_black',[[q[0]+u[0]*v[0],p[2]+v[1],-(q[1]+u[1]*v[0])] for v in P],[n[0],0,-n[1]])
        for an,r,w in((np.radians(305),.85,.07),(np.radians(60),1.25,.05)):
            d=np.array([np.sin(an),np.cos(an)]);q=c+n*2.73;P=[(d*t+np.array([d[1],-d[0]])*s) for t,s in((-.15,-w),(-.15,w),(r,w*.6),(r,-w*.6))];face('st_black',[[q[0]+u[0]*v[0],p[2]+v[1],-(q[1]+u[1]*v[0])] for v in P],[n[0],0,-n[1]])
        o=c+n*2.35
        for q in(-2.,0,2.): FR.box('st_offwhite',o+u*(q-.32),o+u*(q+.32),n,-.5,.2,y+36.5,y+41.3,skip='b')
        e=c+n*2.6;face('st_offwhite',[[e[0]-u[0]*2.75,y+41.9,-(e[1]-u[1]*2.75)],[e[0]+u[0]*2.75,y+41.9,-(e[1]+u[1]*2.75)],[e[0],y+44.4,-e[1]]],[n[0],0,-n[1]])
    ring(c,1.5,y+36.5,y+41.3,'st_black',True);ring(c,2.75,y+41.3,y+41.9,'st_lime')
    for a,b,n in S:
        a,b,n=[np.array(v,float) for v in(a,b,n)];u=b-a;u/=np.linalg.norm(u);q=c+n*2.6;face('st_lime',[[q[0]-u[0]*2.6,y+41.9,-(q[1]-u[1]*2.6)],[q[0]+u[0]*2.6,y+41.9,-(q[1]+u[1]*2.6)],[c[0],y+47.5,-c[1]]],[n[0],.6,-n[1]])
    col.append((np.array([(c[0]+a*3.5,c[1]+b*3.5) for a,b in((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))]),y-.4,y+4.))
    # ---- Engineering Fountain: four concrete fins that sweep up to 11.6 m, basin with a low broken ring wall
    c=np.array(FOUNT);y=float(gz([c])[0]);R=np.array([1.25,1.7,2.3,3.1,4.1,5.4,6.9,8.6]);Hf=np.array([11.6,11.2,8.6,6.2,4.4,3.1,2.1,1.3])
    for an in np.radians([42,138,222,318]):
        d=np.array([np.cos(an),np.sin(an)]);t=np.array([-d[1],d[0]]);q=lambda r,s,h:[c[0]+d[0]*r+t[0]*s,y+h,-(c[1]+d[1]*r+t[1]*s)];w=.42
        for i in range(len(R)-1):
            for s in(-1,1): face('st_lightgrey',[q(R[i],s*w,-.2),q(R[i+1],s*w,-.2),q(R[i+1],s*w,Hf[i+1]),q(R[i],s*w,Hf[i])],[t[0]*s,0,-t[1]*s])
            face('st_offwhite',[q(R[i],-w,Hf[i]),q(R[i],w,Hf[i]),q(R[i+1],w,Hf[i+1]),q(R[i+1],-w,Hf[i+1])],[d[0]*.3,1,-d[1]*.3])
        for r,h,s in((R[0],Hf[0],-1),(R[-1],Hf[-1],1)): face('st_lightgrey',[q(r,-w,-.2),q(r,w,-.2),q(r,w,h),q(r,-w,h)],[d[0]*s,0,-d[1]*s])
        Q=[c+d*1.2+t*w,c+d*8.6+t*w,c+d*8.6-t*w,c+d*1.2-t*w];col.append((np.array([*Q,Q[0]]),y-.2,y+1.8))
    n=48;A=np.linspace(0,2*np.pi,n+1);P=lambda r,a,h:[c[0]+r*np.cos(a),y+h,-(c[1]+r*np.sin(a))]
    for i in range(n):
        a,b=A[i],A[i+1];face('st_taupe',[P(9.,a,.10),P(9.,b,.10),[c[0],y+.10,-c[1]]],[0,1,0])
        if i%6==5: continue
        m=[np.cos((a+b)/2),0,-np.sin((a+b)/2)]
        face('st_offwhite',[P(9.8,a,-.2),P(9.8,b,-.2),P(9.8,b,.6),P(9.8,a,.6)],m);face('st_offwhite',[P(9.2,a,-.2),P(9.2,b,-.2),P(9.2,b,.6),P(9.2,a,.6)],[-v for v in m]);face('st_offwhite',[P(9.2,a,.6),P(9.2,b,.6),P(9.8,b,.6),P(9.8,a,.6)],[0,1,0])
    face('st_white',[P(.3,0,.1),P(.3,2,.1),P(.12,2,9.),P(.12,0,9.)],[1,0,0]);face('st_white',[P(.3,4,.1),P(.3,6,.1),P(.12,6,9.),P(.12,4,9.)],[-1,0,0]);col.append((np.array([(c[0]+9.8*np.cos(a),c[1]+9.8*np.sin(a)) for a in np.linspace(0,2*np.pi,17)]),y-.2,y+.6))
    # ---- Mackey Arena: brick drum with light columns, wide tan rim, ribbed dome as the scan measured it
    mx,my,_=MACKEY;c=np.array([mx,my]);y=float(np.percentile(gz([c+46*np.array([np.cos(a),np.sin(a)]) for a in np.linspace(0,6.28,24)]),20));n=72;A=np.linspace(0,2*np.pi,n+1);P=lambda r,a,h:[c[0]+r*np.cos(a),y+h,-(c[1]+r*np.sin(a))];M=lambda i:(lambda a:[np.cos(a),0,-np.sin(a)])((A[i]+A[i+1])/2)
    pr=[(47.6,12.2),(47.6,13.6),(44,14.9),(40,16.1),(36,17.6),(31.5,19.4),(27,21.0),(22,22.4),(16,23.6),(9,24.4),(0.01,24.8)]
    for i in range(n):
        a,b=A[i],A[i+1];face('brk_brown',[P(45.2,a,-.5),P(45.2,b,-.5),P(45.2,b,12.4),P(45.2,a,12.4)],M(i));face('st_lime',[P(45.25,a,4.3),P(45.25,b,4.3),P(45.25,b,5.),P(45.25,a,5.)],M(i));face('st_tan2',[P(45.2,a,12.2),P(45.2,b,12.2),P(47.6,b,12.2),P(47.6,a,12.2)],[0,-1,0])
        for (r0,h0),(r1,h1) in zip(pr[:-1],pr[1:]): face('st_tan2' if h0>13 else 'st_beige',[P(r0,a,h0),P(r0,b,h0),P(r1,b,h1),P(r1,a,h1)] if r1>.1 else [P(r0,a,h0),P(r0,b,h0),P(0,a,h1)],[M(i)[0]*.6,1 if h0>13 else 0,M(i)[2]*.6])
        if i%3==0:
            d=np.array([np.cos(a),np.sin(a)]);t=np.array([-d[1],d[0]]);q=c+d*45.2;FR.box('st_lime',q-t*.55,q+t*.55,d,0,.55,y+4.9,y+12.3,skip='b')
            for (r0,h0),(r1,h1) in zip(pr[1:-1],pr[2:]):                                    # ribs on the dome
                z=lambda r,s,h:[c[0]+d[0]*r+t[0]*s,y+h,-(c[1]+d[1]*r+t[1]*s)];face('st_beige',[z(r0,-.14,h0+.12),z(r0,.14,h0+.12),z(r1,.14,h1+.12),z(r1,-.14,h1+.12)],[d[0]*.4,1,-d[1]*.4])
        if i%3==1:
            d=np.array([np.cos((a+A[i+1])/2),np.sin((a+A[i+1])/2)]);t=np.array([-d[1],d[0]]);q=c+d*45.2;FR.pane(q-t*1.6,t,d,0,3.2,y+8.4,y+11.4,.05,FR.TX.cell(3,0))
    col.append((np.array([P(45.4,a,0)[::2] for a in A[::3]])*[1,-1],y-.5,y+5.))
    # lower ring of concourses round it
    g=poly(MACKEY[2]);d0=Point(*c).buffer(45.);lo=g.difference(d0)
    # ---- Ross-Ade Stadium: the scanned shape of the stands under the aerial photo
    g=poly(STAD);prepare(g);b=g.bounds;st=2.5;xs=np.arange(b[0],b[2]+st,st);ys=np.arange(b[1],b[3]+st,st);pb=poly(PRESS).buffer(1.5);XX,YY=np.meshgrid(xs,ys);Z=np.full(XX.shape,np.nan);gr=gz(np.column_stack([XX.ravel(),YY.ravel()])).reshape(XX.shape)
    for j in range(len(ys)):
        for i in range(len(xs)):
            a,b_=int((xs[i]-X0)*2),int((ys[j]-Y0)*2);s=top[max(b_-2,0):b_+3,max(a-2,0):a+3];s=s[np.isfinite(s)] if s.size else s;Z[j,i]=np.median(s) if len(s)>2 else np.nan
    from scipy.ndimage import median_filter
    Z=np.where(np.isfinite(Z)&(Z>gr+.35),Z,gr);Z=np.where(Z-gr>26,gr,Z);Z=median_filter(Z,3);Z=np.where((YY<716)&(Z-gr<7),gr,Z);ins=contains_xy(g,XX,YY)&~contains_xy(pb,XX,YY);n=0;tx0,ty0,ts=-1400.,660.,260.
    uv=lambda p:[(p[0]-tx0)/ts,1-(p[1]-ty0)/ts]
    for j in range(len(ys)-1):
        for i in range(len(xs)-1):
            if not(ins[j,i] and ins[j+1,i] and ins[j,i+1] and ins[j+1,i+1]): continue
            q=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)];h=[Z[a] for a in q];hi=max(Z[a]-gr[a] for a in q)
            if hi<.3 or max(h)-min(h)>9: continue
            p=[(xs[a[1]],ys[a[0]]) for a in q];V=[[u[0],v+.06,-u[1]] for u,v in zip(p,h)];face('stadium',V[:3],[0,1,0],uv=[uv(u) for u in p[:3]],at=np.array([p[0][0],0,-p[0][1]]));face('stadium',[V[0],V[2],V[3]],[0,1,0],uv=[uv(p[0]),uv(p[2]),uv(p[3])],at=np.array([p[0][0],0,-p[0][1]]));n+=1
            for a,b_ in((0,1),(1,2),(2,3),(3,0)):                                                  # back walls where the stand ends high above the ground
                ja,ia=q[a];jb,ib=q[b_];o=(np.array(p[a])+np.array(p[b_]))/2-np.array([xs[i]+st/2,ys[j]+st/2]);J,I=j+int(np.sign(round(o[1],3))),i+int(np.sign(round(o[0],3)))
                if 0<=J<len(ys)-1 and 0<=I<len(xs)-1 and max(Z[J:J+2,I:I+2].max()-gr[J:J+2,I:I+2].max(),0)>.3 and abs(Z[J:J+2,I:I+2].mean()-np.mean(h))<7 and ins[J:J+2,I:I+2].all(): continue
                if min(h[a]-gr[q[a]],h[b_]-gr[q[b_]])>.8: o/=np.linalg.norm(o);face('brk_brown',[[p[a][0],gr[q[a]]-.3,-p[a][1]],[p[b_][0],gr[q[b_]]-.3,-p[b_][1]],[p[b_][0],h[b_]+.06,-p[b_][1]],[p[a][0],h[a]+.06,-p[a][1]]],[o[0],0,-o[1]])
    H=unary_union([Polygon([(xs[i],ys[j]),(xs[i+1],ys[j]),(xs[i+1],ys[j+1]),(xs[i],ys[j+1])]) for j in range(len(ys)-1) for i in range(len(xs)-1) if ins[j,i] and ins[j+1,i+1] and ins[j,i+1] and ins[j+1,i] and min(Z[j,i]-gr[j,i],Z[j+1,i+1]-gr[j+1,i+1])>1.]).buffer(.8).buffer(-.8).simplify(1.)
    for p in getattr(H,'geoms',[H]):
        if p.area>60: e=np.array(p.exterior.coords);z=gz(e);col.append((e,float(z.min())-.3,float(z.max())+3.5))
    return dict(stadium_cells=n)
WATER=(-1801.4,689.5)                                                      # Purdue water tower, Tower Drive
def west(face,FR,gz,col,top):
    """campus west: the white water tower on its ring of legs, measured from the laser scan, looks from 2021 street photos"""
    c=np.array(WATER);i=lambda x,y:(int((y-Y0)/.5),int((x-X0)/.5));a,b=i(c[0]-18,c[1]-18);q=top[a:a+72,b:b+72];y=float(np.nanmin(gz([c+16*np.array([np.cos(t),np.sin(t)]) for t in np.linspace(0,6.28,16)])));hi=q-(y if np.nanmedian(q)<150 else y+Z0);m=hi>12
    if m.sum()<200: print('water tower not found in the scan');return 0
    r,cc=np.nonzero(m);c=np.array([X0+(b+cc.mean()+.5)*.5,Y0+(a+r.mean()+.5)*.5]);R=float(np.sqrt(m.sum()*.25/np.pi));H=float(np.nanpercentile(hi[m],98));n=40;A=np.linspace(0,2*np.pi,n+1);d=R*.92;bot=H-R*1.02
    P=lambda r_,t,h:[c[0]+r_*np.cos(t),y+h,-(c[1]+r_*np.sin(t))]
    pr=[(R*.22,bot-R*.10),(R*.62,bot),(R*.88,bot+R*.16),(R,bot+R*.40),(R,bot+R*.56),(R*.93,bot+R*.74),(R*.74,bot+R*.90),(R*.42,bot+R*1.0),(.01,H)]
    for j in range(n):
        u,v=A[j],A[j+1];mm=(u+v)/2
        for (r0,h0),(r1,h1) in zip(pr[:-1],pr[1:]):
            k=np.array([h1-h0,-(r1-r0)]);k=k/np.linalg.norm(k);nn=[np.cos(mm)*k[0],k[1],-np.sin(mm)*k[0]];face('st_white',[P(r0,u,h0),P(r0,v,h0),P(r1,v,h1),P(r1,u,h1)] if r1>.1 else [P(r0,u,h0),P(r0,v,h0),P(0,u,h1)],nn)
        face('st_black',[P(R*1.004,u,bot+R*.40),P(R*1.004,v,bot+R*.40),P(R*1.004,v,bot+R*.435),P(R*1.004,u,bot+R*.435)],[np.cos(mm),0,-np.sin(mm)])                 # black line round the tank
    for j in range(16):
        u,v=2*np.pi*j/16,2*np.pi*(j+1)/16;mm=(u+v)/2;face('st_cream',[P(R*.22,u,-.4),P(R*.22,v,-.4),P(R*.22,v,bot),P(R*.22,u,bot)],[np.cos(mm),0,-np.sin(mm)])          # middle column
    for j in range(8):
        t=2*np.pi*(j+.5)/8;o=c+d*np.array([np.cos(t),np.sin(t)])
        for k in range(8):
            u,v=2*np.pi*k/8,2*np.pi*(k+1)/8;mm=(u+v)/2;f=lambda w,h:[o[0]+.55*np.cos(w),y+h,-(o[1]+.55*np.sin(w))];face('st_white',[f(u,-.5),f(v,-.5),f(v,bot+R*.30),f(u,bot+R*.30)],[np.cos(mm),0,-np.sin(mm)])
        col.append((np.array([[o[0]+.6*np.cos(w),o[1]+.6*np.sin(w)] for w in np.linspace(0,2*np.pi,9)]),y-.4,y+4.))
    for s_ in(0,np.pi):                                                          # a black block P on two sides
        e=np.array([np.cos(s_-1.2),np.sin(s_-1.2)]);t=np.array([-e[1],e[0]]);w=R*.028
        for x0_,x1_,y0_,y1_ in((-4,-1.5,-6,6),(-4,4,3.5,6),(1.5,4,-1,6),(-4,4,-1,1.2)):
            for k in range(4):
                g=lambda s,h:(lambda a_:P(R*1.01,np.arctan2(e[1],e[0])+a_,bot+R*.48+h*w))(s*w/R);xa,xb=x0_+(x1_-x0_)*k/4,x0_+(x1_-x0_)*(k+1)/4;face('st_black',[g(xa,y0_),g(xb,y0_),g(xb,y1_),g(xa,y1_)],[e[0],0,-e[1]])
    col.append((np.array([[c[0]+R*.23*np.cos(w),c[1]+R*.23*np.sin(w)] for w in np.linspace(0,2*np.pi,13)]),y-.4,y+4.));return dict(center=c.round(1).tolist(),radius=round(R,1),height=round(H,1))
