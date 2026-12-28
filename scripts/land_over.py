"""Roads that cross over another road on a bridge. The ground is one single surface, so a bridge deck over a road is a piece of its own: the road outline has a gap there (land_mesh.py), the ground below follows the scan, and this file builds deck, girders, walls and rails -> build/land/over.pkl
r['deck'] = [(first, last station)] in roads.pkl. Heights of the deck come from the scan's highest points. Look of the first one (Northwestern Avenue over Sagamore Parkway) seen on street photos of 2025 and 2026: green steel girders, concrete deck edge, two steel rails, one wall each side of the road below."""
import sys,pickle;sys.path.insert(0,"scripts")
from land import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d as GF1,median_filter as MF,binary_dilation as BD
from shapely import contains_xy,prepare
KN=np.array([-1.,-.66,-.33,0.,.33,.66,1.]);RAIL=.42
def heights(r,a,b,reach=45,low=.04):
    """road heights around a deck again from the scan: the height model where it has the road, the highest points where it only has the ground below"""
    i=np.arange(max(a-reach,0),min(b+reach,len(r['P'])));V=[]
    for q in KN:
        p=r['P'][i]+r['n'][i]*(q*(r['h'][i]-.5))[:,None];g,t=at('ground',p),at('top',p);v=np.where((t-g>.22)&(t-g<14),t-low,g);m_=(i>=a)&(i<b)&(t-g>=8.);v[m_]=np.nan;V.append(v)                 # a tree over the bridge hides the deck: no height there
    V=np.array(V);x=np.linspace(-1,1,len(i));kn=np.where((i>=a)&(i<b))[0]                      # cars, barriers, curbs on the bridge during the scan: well above the smooth line of the deck
    X=np.tile(x,(len(KN),1));W=np.column_stack([np.ones(X.size),*[X.ravel()**e for e in(1,2,3,4)],np.repeat(KN,len(i)),np.repeat(KN,len(i))*X.ravel(),np.repeat(KN,len(i))*X.ravel()**2]);y=V.ravel();have_=np.isfinite(y);W0,W,y=W,W[have_],y[have_];c=np.linalg.lstsq(W,y,rcond=None)[0]
    for _ in range(40): w=1/np.sqrt(np.maximum(np.abs(y-W@c),.01));c=np.linalg.lstsq(W*w[:,None],y*w,rcond=None)[0]     # middle line, half of the points above and half below
    for _ in range(4): ok=np.abs(y-W@c)<.12;c=np.linalg.lstsq(W[ok],y[ok],rcond=None)[0]
    fit=(W0@c).reshape(V.shape);car=np.zeros(V.shape,bool);car[:,kn]=~(abs(V-fit)[:,kn]<.2)
    if car.any(): car=BD(car,np.ones((3,5)));V=np.where(car,fit,V);print('   deck of',r['name'],'%.0f%% of the points had something standing on the deck, replaced by its line'%(100*car[:,kn].mean()))
    V=MF(V,(3,5),mode='nearest');m=np.median(V[2:5],0);z=GF1(m,2.6,mode='nearest');d=GF1(MF(V-m,(1,9),mode='nearest'),6.,axis=1,mode='nearest').T;c=np.linalg.lstsq(KN[1:6,None],(d-d[:,[3]]).T[1:6],rcond=None)[0];k=(KN[:,None]@c).T     # tilt only, from the inner lanes: the scan sees the rails at the edges
    w=np.clip(np.minimum(np.arange(len(i))+(10 if a<12 else 0),np.arange(len(i))[::-1])/10.,0,1);w=w*w*(3-2*w);r['z']=r['z'].copy();r['k']=r['k'].copy();r['z'][i]=r['z'][i]*(1-w)+z*w;r['k'][i]=r['k'][i]*(1-w)[:,None]+k*w[:,None]
def start_on_old(r,L=16.):
    """a bridge that begins on the last metres of an old road starts with exactly the old cross-section and turns into its own over L metres"""
    a=r['deck'][0][0];r['old_end']=True;j=np.arange(a-2,a+1);o=KN[None]*(r['h'][j]-.45)[:,None];p=r['P'][j][:,None]+r['n'][j][:,None]*o[:,:,None];d=np.median(at('ground',p.reshape(-1,2)).reshape(len(j),-1)-(r['z'][j][:,None]+r['k'][j]),0);print('   old cross-section taken over, cm',(100*d).round(1))
    f=np.clip((r['s']-r['s'][a])/L,0,1);f=1-f*f*(3-2*f);f[:max(a-40,0)]=0;r['k']=r['k']+f[:,None]*(d-d[3]);r['z']=r['z']+f*d[3]
def strip(r,pad=0.):
    """outline of the decks of a road"""
    o=[]
    for a,b in r.get('deck',[]):
        j=slice(a,b+1);n=r['n'][j]*(r['h'][j]+pad)[:,None];o.append(Polygon(np.vstack([r['P'][j]-n,(r['P'][j]+n)[::-1]])).buffer(0))
    return unary_union(o)
def cut(r):
    """the road without its decks, as separate roads (for the ground)"""
    if not r.get('deck'): return [r]
    e=[0]+[v for a,b in r['deck'] for v in(a,b)]+[len(r['P'])-1];N=len(r['P'])
    return [{k:(v[a:b+1] if isinstance(v,(np.ndarray,list)) and len(v)==N else v) for k,v in r.items()} for a,b in zip(e[::2],e[1::2]) if b-a>3]
def zat(r,p):
    """height of the road surface itself at points p, along its own line"""
    p=np.asarray(p,float).reshape(-1,2);_,i=cKDTree(r['P']).query(p);v=p-r['P'][i];s=r['s'][i]+(v*r['t'][i]).sum(1);o=(v*r['n'][i]).sum(1);u=np.clip(o/r['h'][i],-1,1);z=np.interp(s,r['s'],r['z']);K=np.column_stack([np.interp(s,r['s'],r['k'][:,q]) for q in range(7)]);x=np.clip((u+1)*3,0,5.999);j=x.astype(int);f=x-j;c=np.arange(len(p));return z+K[c,j]*(1-f)+K[c,j+1]*f
class Over:
    """the finished surface, but on the decks of road r the deck"""
    def __init__(s,surf): s.f=surf;s.r=None
    def on(s,r): s.r=r if r is not None and r.get('deck') else None;s.g=strip(s.r,1.6) if s.r else None;s.r and prepare(s.g);return s
    def __call__(s,p):
        z=s.f(p)
        if s.r is not None:
            p=np.asarray(p,float).reshape(-1,2);k=contains_xy(s.g,p[:,0],p[:,1])
            if k.any(): z=np.array(z,float);z[k]=zat(s.r,p[k])
        return z
def main():
    from land_kit import Out,surf,ribbon,tube,g3,noise_tex,OUTL,pickle as _p
    rd=pickle.load(open(f'{D}/roads.pkl','rb'));A=rd['main']+rd['side'];surf(np.zeros((1,2)));O=Out(384.);sol=[];up=np.array([0,1.,0])
    O.mat('road_conc',O.tex('ov_road.dds',noise_tex((176,170,158),.05,seed=3)),name='1ROAD_deck',mesh=dict(far=4500.),ksAmbient=.385,ksDiffuse=.355);kw=dict(mesh=dict(far=2200.),ksAmbient=.40,ksDiffuse=.36)
    O.mat('ov_green',O.tex('ov_green.dds',noise_tex((158,206,178),.02,seed=4)),name='bridge',**kw);O.mat('ov_conc',O.tex('ov_conc.dds',noise_tex((222,214,198),.03,seed=5)),name='bridge',**kw);O.mat('ov_dark',O.tex('ov_dark.dds',noise_tex((92,94,88),.03,seed=6)),name='bridge',**kw);O.mat('ov_rail',O.tex('ov_rail.dds',noise_tex((168,174,178),.05,seed=7)),name='bridge',mesh=dict(far=700.),ksAmbient=.42,ksDiffuse=.4,ksSpecular=.25,ksSpecularEXP=30.)
    import json
    HP=json.load(open(f'{D}/hand.json')) if os.path.exists(f'{D}/hand.json') else {};WALK=HP.get('deckwalk',{});PARA=HP.get('parapet',{})
    for i,r in enumerate(A):
        for a,b in r.get('deck',[]):
            s=np.arange(r['s'][a]-.4,r['s'][b]+.41,1.);s[-1]=r['s'][b]+.4;I=lambda v:np.interp(s,r['s'],v);P=np.column_stack([I(r['P'][:,0]),I(r['P'][:,1])]);n=np.column_stack([I(r['n'][:,0]),I(r['n'][:,1])]);n/=np.linalg.norm(n,axis=1)[:,None];h=I(r['h'])+.02;off=lambda o:P+n*np.asarray(o)[...,None]*np.ones((len(P),1));Zc=zat(r,P);dip=.004*np.clip(1-np.minimum(s-s[0],s[-1]-s)/1.4,0,1)
            q=np.linspace(-1,1,9);V=[off(h*v) for v in q];Z=[zat(r,v)-dip for v in V]
            for c0 in range(0,len(s)-1,24):                                             # driving surface, short pieces so they fall into the right square
                j=slice(c0,min(c0+25,len(s)))
                for v0,v1,z0,z1,u0,u1 in zip(V[:-1],V[1:],Z[:-1],Z[1:],q[:-1],q[1:]): hh=float(h.mean());ribbon(O,'road_conc',g3(v0[j],z0[j]),g3(v1[j],z1[j]),s[j]/48.,(u0*hh+hh-1.2)/3.66,(u1*hh+hh-1.2)/3.66)
            for o0,o1 in WALK.get(str(i),[]):                                                 # raised sidewalk on the deck, with a slightly sloped curb a wheel can climb
                rise=.15*np.clip(np.minimum(s-s[0],s[-1]-s)/6.,0,1);A0,A1=off(max(o0,-float(h.min())+.02)),off(o1);B=off(o1+(.07 if o1<0 else -.07));za,zb_,zc=zat(r,A0),zat(r,A1),zat(r,B)
                for c0 in range(0,len(s)-1,24): j=slice(c0,min(c0+25,len(s)));ribbon(O,'road_conc',g3(A0[j],(za+rise)[j]),g3(A1[j],(zb_+rise)[j]),s[j]/48.,.05,.32);ribbon(O,'road_conc',g3(A1[j],(zb_+rise)[j]),g3(B[j],(zc-.005)[j]),s[j]/48.,.32,.34)
            for sg in(-1,1):
                hp,(r1,r2)=PARA.get(str(i),(.22,(.52,.86)));N=np.column_stack([n[:,0]*sg,np.zeros(len(s)),-n[:,1]*sg]);e=off(sg*h);e1=off(sg*(h+RAIL));ze=zat(r,e);u=s/3.
                ribbon(O,'ov_conc',g3(e,ze-.05),g3(e+n*sg*.03,ze+hp),u,0,.1,N=-N);ribbon(O,'ov_conc',g3(e+n*sg*.03,ze+hp),g3(e1,ze+hp),u,0,.15);ribbon(O,'ov_conc',g3(e1,ze+hp),g3(e1,ze-.42),u,0,.25,N=N);ribbon(O,'ov_dark',g3(off(sg*(h-.55)),ze-.42),g3(e1,ze-.42),u,0,.4,N=(0,-1.,0))
                for y,w in((r1,.05),(r2,.06)):                                        # two rails on short posts
                    c=e+n*sg*.16
                    for k in range(0,len(s)-1,2): k1=min(k+2,len(s)-1);tube(O,'ov_rail',(c[k,0],ze[k]+y,-c[k,1]),(c[k1,0],ze[k1]+y,-c[k1,1]),w,w,6,at=c[k])
                for k in range(1,len(s),2): c=e[k]+n[k]*sg*.27;tube(O,'ov_rail',(c[0],ze[k]+hp-.02,-c[1]),(c[0],ze[k]+r2+.09,-c[1]),.07,.06,4,at=c)
                sol.append(('wall',e,ze,1.05))
            low=zat(r,P)-.42;G_=1.15                                                      # girders: two outer ones in full, two inner ones, flange below
            for f in(-1,-.36,.36,1):
                c=off(f*(h-.62));y=low
                for sg in(-1,1): N=np.column_stack([n[:,0]*sg,np.zeros(len(s)),-n[:,1]*sg]);ribbon(O,'ov_green',g3(c+n*sg*.02,y),g3(c+n*sg*.02,y-G_),s/3.,0,.4,N=N)
                ribbon(O,'ov_green',g3(c-n*.22,y-G_),g3(c+n*.22,y-G_),s/3.,0,.15,N=(0,-1.,0));ribbon(O,'ov_green',g3(c-n*.22,y-G_+.03),g3(c+n*.22,y-G_+.03),s/3.,0,.15)
                for k in range(3,len(s)-1,7):                                           # stiffeners on the web
                    if abs(f)==1: d=n[k]*np.sign(f);tube(O,'ov_green',(c[k,0]+d[0]*.1,y[k],-c[k,1]-d[1]*.1),(c[k,0]+d[0]*.1,y[k]-G_,-c[k,1]-d[1]*.1),.05,.05,4,at=c[k])
            ribbon(O,'ov_dark',g3(off(-(h-.5)),low+.005),g3(off(h-.5),low+.005),s/3.,0,3.,N=(0,-1.,0))
            def wall(c0,c1,ztop,th,m='ov_conc'):
                """upright concrete slab between two points, from ztop down into the ground"""
                d=(c1-c0)/np.linalg.norm(c1-c0);v=np.array([d[1],-d[0]]);m_=max(2,int(np.linalg.norm(c1-c0)/2)+1);c=c0+(c1-c0)*np.linspace(0,1,m_)[:,None];zt=ztop(c);zb=np.nan_to_num(surf(c),nan=float(zt.min())-6)-1.;u=np.linspace(0,1,m_)*np.linalg.norm(c1-c0)/3.
                for sg in(-1,1): ribbon(O,m,g3(c+v*sg*th/2,zt),g3(c+v*sg*th/2,zb),u,0,2.,N=(v[0]*sg,0,-v[1]*sg));sol.append(('wall',c+v*sg*th/2,zb,float((zt-zb).max())))
                ribbon(O,m,g3(c-v*th/2,zt),g3(c+v*th/2,zt),u,0,.3)
                for e_,sg in((0,-1),(-1,1)): ribbon(O,m,g3(np.array([c[e_]-v*th/2,c[e_]+v*th/2]),[zt[e_]]*2),g3(np.array([c[e_]-v*th/2,c[e_]+v*th/2]),[zb[e_]]*2),np.array([0,.3]),0,2.,N=(d[0]*sg,0,-d[1]*sg))
            bear=lambda c:zat(r,c)-.42-G_-.10;piers=[]
            for k,sg in(((0,1),(-1,-1)) if str(i) not in HP.get('oldend',{}) else ((-1,-1),)):                                                   # end walls
                t=np.array([-n[k][1],n[k][0]]);c=P[k]+t*sg*.35;wall(c-n[k]*(h[k]+.3),c+n[k]*(h[k]+.3),lambda c:zat(r,c)-.43,.6)
            g=strip(r,-.4);cl=[];mid=str(i) in HP.get('midpier',[])    # two directions side by side: one pier between them, sloped ground at the ends
            for i2,x in enumerate(A):
                if i2==i or x['group'] not in('main','minor') or not LineString(x['P']).intersects(g): continue
                for sg in(-1,1):                                                          # a wall each side of the road below, along it
                    l=LineString(x['P']+x['n']*(sg*(x['h']+3.1))[:,None]).intersection(g);l=max(getattr(l,'geoms',[l]),key=lambda q:q.length)
                    twin=unary_union([LineString(y['P']).buffer(float(np.median(y['h']))) for y in A if y is not x and y['one'] and x['one'] and y['group']=='main' and LineString(y['P']).intersects(g)])
                    if mid and twin.intersection(l).length>.4*l.length:                               # the other direction runs right beside it: one narrow pier on the line between them
                        l=LineString(x['P']+x['n']*(sg*x['h'])[:,None]).intersection(g);l=max(getattr(l,'geoms',[l]),key=lambda q:q.length)
                        if not piers and l.length>5: c=np.array(l.coords);piers.append(l);wall(c[0],c[-1],bear,.7);print('   pier beside',x['name'],'length %.1f m'%l.length)
                        continue
                    if mid: continue
                    if l.length>5: c=np.array(l.coords);wall(c[0],c[-1],bear,1.1);print('   wall beside',x['name'],'length %.1f m'%l.length)
                m=contains_xy(g,*x['P'].T);zz=zat(r,x['P'][m])-.42-G_-surf(x['P'][m]);len(zz)>1 and cl.append(float(zz.min()));zz.min()<4 and len(zz)>1 and print('   LOW',x['name'],x['group'],x['ids'][0],'%.2f'%zz.min(),x['P'][m][zz.argmin()].round(1),'points',len(zz))
            print('   deck of',r['name'],'%.0f m long, highest %.2f, room below %.2f m'%(s[-1]-s[0],Zc.max(),min(cl) if cl else 99))
    # concrete barrier between two directions, where it stands read off the photo (hand.json)
    from land_roads import at_line
    ra=pickle.load(open(f'{D}/roads_a.pkl','rb'))['main']
    for k,q in HP.get('barrier',{}).items():
        q=np.array(q,float);s=np.arange(q[0,0],q[-1,0],2.);o=GF1(np.interp(s,q[:,0],q[:,1]),3,mode='nearest');P=at_line(ra[int(k)],s,o);t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];n=np.column_stack([t[:,1],-t[:,0]]);z=np.nanmin([surf(P+n*v) for v in(-.35,0,.35)],0)-.02;assert np.isfinite(z).all()
        for a in range(0,len(s)-1,20):
            j=slice(a,min(a+21,len(s)))
            for sg in(-1,1):
                N=lambda ny:np.column_stack([n[j,0]*sg,np.full(len(s[j]),ny),-n[j,1]*sg]);e=lambda w,h:g3(P[j]+n[j]*sg*w,z[j]+h)
                for (w0,h0),(w1,h1),ny in(((.32,-.1),(.32,.10),0.),((.32,.10),(.16,.38),.6),((.16,.38),(.09,.88),.15)): ribbon(O,'ov_conc',e(w0,h0),e(w1,h1),s[j]/3.,h0,h1,N=N(ny))
            ribbon(O,'ov_conc',g3(P[j]-n[j]*.09,z[j]+.88),g3(P[j]+n[j]*.09,z[j]+.88),s[j]/3.,0,.1)
        sol.append(('wall',P,z,.88));print('   concrete barrier %.0f m'%(s[-1]-s[0]))
    # narrow median between two directions: concrete with yellow curbs instead of grass
    SH=pickle.load(open(f'{D}/shapes.pkl','rb'));allr=SH['allr'];prepare(allr);O.mat('ov_yellow',O.tex('ov_yellow.dds',noise_tex((206,164,58),.09,seed=8)),name='bridge',mesh=dict(far=700.),ksAmbient=.40,ksDiffuse=.36);dn=0
    for a_,b_,s0,s1 in HP.get('median',[]):
        r,o=A[int(a_)],A[int(b_)];m=(r['s']>=s0)&(r['s']<=s1);e1=(r['P']-r['n']*r['h'][:,None])[m];c2=LineString(o['P']-o['n']*o['h'][:,None]);nn=r['n'][m];ss=r['s'][m]
        dst=np.array([c2.project(Point(*p)) for p in e1]);e2=np.array([c2.interpolate(d).coords[0] for d in dst]);w=((e1-e2)*nn).sum(1);c=(e1+e2)/2
        ok=(w>.45)&(w<3.6)&~contains_xy(allr,c[:,0],c[:,1]);bar=[LineString(at_line(ra[int(k)],np.array(q)[:,0],np.array(q)[:,1])).buffer(1.2) for k,q in HP.get('barrier',{}).items()];bar=unary_union(bar);ok&=~contains_xy(bar,c[:,0],c[:,1])
        for i0,i1 in np.where(np.diff(np.r_[0,ok.astype(int),0]))[0].reshape(-1,2):
            if i1-i0<4: continue
            for j0 in range(i0,i1-1,20):
                j=slice(j0,min(j0+21,i1));L_,R_=e2[j]+nn[j]*.05,e1[j]-nn[j]*.05;zl,zr=surf(L_-nn[j]*.12),surf(R_+nn[j]*.12);bad=~np.isfinite(zl)|~np.isfinite(zr)
                if bad.any(): continue
                H_=.13;il,ir=L_+nn[j]*.10,R_-nn[j]*.10
                ribbon(O,'ov_yellow',g3(L_,zl-.03),g3(il,zl+H_),ss[j]/3.,0,.1);ribbon(O,'ov_conc',g3(il,zl+H_),g3(ir,zr+H_),ss[j]/3.,0,.5);ribbon(O,'ov_yellow',g3(ir,zr+H_),g3(R_,zr-.03),ss[j]/3.,0,.1)
            dn+=ss[i1-1]-ss[i0]
    print('   concrete median %.0f m'%dn)
    pickle.dump(sol,open(f'{OUTL}/over_solids.pkl','wb'));O.save('over')
if __name__=='__main__': main()
