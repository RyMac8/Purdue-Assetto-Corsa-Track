"""Roads that cross over another road on a bridge. The ground is one single surface, so a bridge deck over a road is a piece of its own: the road outline has a gap there (land_mesh.py), the ground below follows the scan, and this file builds deck, girders, walls and rails -> build/land/over.pkl
r['deck'] = [(first, last station)] in roads.pkl. Heights of the deck come from the scan's highest points. Look of the first one (Northwestern Avenue over Sagamore Parkway) seen on street photos of 2025 and 2026: green steel girders, concrete deck edge, two steel rails, one wall each side of the road below."""
import sys,pickle;sys.path.insert(0,"scripts")
from land import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d as GF1,median_filter as MF
from shapely import contains_xy,prepare
KN=np.array([-1.,-.66,-.33,0.,.33,.66,1.]);RAIL=.42
def heights(r,a,b,reach=45):
    """road heights around a deck again from the scan: the height model where it has the road, the highest points where it only has the ground below"""
    i=np.arange(max(a-reach,0),min(b+reach,len(r['P'])));V=[]
    for q in KN:
        p=r['P'][i]+r['n'][i]*(q*(r['h'][i]-.5))[:,None];g,t=at('ground',p),at('top',p);V.append(np.where((t-g>.22)&(t-g<14),t-.04,g))
    V=np.array(V);V=MF(V,(3,5),mode='nearest');m=np.median(V[2:5],0);z=GF1(m,2.6,mode='nearest');d=GF1(MF(V-m,(1,9),mode='nearest'),6.,axis=1,mode='nearest').T;c=np.linalg.lstsq(KN[1:6,None],(d-d[:,[3]]).T[1:6],rcond=None)[0];k=(KN[:,None]@c).T     # tilt only, from the inner lanes: the scan sees the rails at the edges
    w=np.clip(np.minimum(np.arange(len(i)),np.arange(len(i))[::-1])/10.,0,1);w=w*w*(3-2*w);r['z']=r['z'].copy();r['k']=r['k'].copy();r['z'][i]=r['z'][i]*(1-w)+z*w;r['k'][i]=r['k'][i]*(1-w)[:,None]+k*w[:,None]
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
    for i,r in enumerate(A):
        for a,b in r.get('deck',[]):
            s=np.arange(r['s'][a]-.4,r['s'][b]+.41,1.);s[-1]=r['s'][b]+.4;I=lambda v:np.interp(s,r['s'],v);P=np.column_stack([I(r['P'][:,0]),I(r['P'][:,1])]);n=np.column_stack([I(r['n'][:,0]),I(r['n'][:,1])]);n/=np.linalg.norm(n,axis=1)[:,None];h=I(r['h'])+.02;off=lambda o:P+n*np.asarray(o)[...,None]*np.ones((len(P),1));Zc=zat(r,P);dip=.004*np.clip(1-np.minimum(s-s[0],s[-1]-s)/1.4,0,1)
            q=np.linspace(-1,1,9);V=[off(h*v) for v in q];Z=[zat(r,v)-dip for v in V]
            for c0 in range(0,len(s)-1,24):                                             # driving surface, short pieces so they fall into the right square
                j=slice(c0,min(c0+25,len(s)))
                for v0,v1,z0,z1,u0,u1 in zip(V[:-1],V[1:],Z[:-1],Z[1:],q[:-1],q[1:]): hh=float(h.mean());ribbon(O,'road_conc',g3(v0[j],z0[j]),g3(v1[j],z1[j]),s[j]/48.,(u0*hh+hh-1.2)/3.66,(u1*hh+hh-1.2)/3.66)
            for sg in(-1,1):
                N=np.column_stack([n[:,0]*sg,np.zeros(len(s)),-n[:,1]*sg]);e=off(sg*h);e1=off(sg*(h+RAIL));ze=zat(r,e);u=s/3.
                ribbon(O,'ov_conc',g3(e,ze-.05),g3(e+n*sg*.03,ze+.22),u,0,.1,N=-N);ribbon(O,'ov_conc',g3(e+n*sg*.03,ze+.22),g3(e1,ze+.22),u,0,.15);ribbon(O,'ov_conc',g3(e1,ze+.22),g3(e1,ze-.42),u,0,.25,N=N);ribbon(O,'ov_dark',g3(off(sg*(h-.55)),ze-.42),g3(e1,ze-.42),u,0,.4,N=(0,-1.,0))
                for y,w in((.52,.05),(.86,.06)):                                        # two rails on short posts
                    c=e+n*sg*.16
                    for k in range(0,len(s)-1,2): k1=min(k+2,len(s)-1);tube(O,'ov_rail',(c[k,0],ze[k]+y,-c[k,1]),(c[k1,0],ze[k1]+y,-c[k1,1]),w,w,6,at=c[k])
                for k in range(1,len(s),2): c=e[k]+n[k]*sg*.27;tube(O,'ov_rail',(c[0],ze[k]+.2,-c[1]),(c[0],ze[k]+.95,-c[1]),.07,.06,4,at=c)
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
            bear=lambda c:zat(r,c)-.42-G_-.10
            for k,sg in((0,1),(-1,-1)):                                                   # end walls
                t=np.array([-n[k][1],n[k][0]]);c=P[k]+t*sg*.35;wall(c-n[k]*(h[k]+.3),c+n[k]*(h[k]+.3),lambda c:zat(r,c)-.43,.6)
            g=strip(r,-.4);cl=[]
            for i2,x in enumerate(A):
                if i2==i or x['group'] not in('main','minor') or not LineString(x['P']).intersects(g): continue
                for sg in(-1,1):                                                          # a wall each side of the road below, along it
                    l=LineString(x['P']+x['n']*(sg*(x['h']+3.1))[:,None]).intersection(g);l=max(getattr(l,'geoms',[l]),key=lambda q:q.length)
                    if l.length>5: c=np.array(l.coords);wall(c[0],c[-1],bear,1.1);print('   wall beside',x['name'],'length %.1f m'%l.length)
                m=contains_xy(g,*x['P'].T);zz=zat(r,x['P'][m])-.42-G_-surf(x['P'][m]);cl.append(float(zz.min()))
            print('   deck of',r['name'],'%.0f m long, highest %.2f, room below %.2f m'%(s[-1]-s[0],Zc.max(),min(cl) if cl else 99))
    pickle.dump(sol,open(f'{OUTL}/over_solids.pkl','wb'));O.save('over')
if __name__=='__main__': main()
