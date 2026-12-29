"""Water surfaces, the edge of the free roam map (wire fence you can see, wall you cannot pass, barricades across cut roads), golf flags and everything solid in the countryside -> build/land/solid.pkl
needs: woods, posts, houses built before (their solid things)"""
from land_kit import *
import collections,shapely
from PIL import ImageDraw
def ripples(n=256):
    r=np.random.default_rng(4);h=sum(GF(r.normal(size=(n,n)),s,mode='wrap')*s*w for s,w in((3,1.),(7,.9),(1.5,.5)));gx=np.roll(h,-1,1)-np.roll(h,1,1);gy=np.roll(h,-1,0)-np.roll(h,1,0);k=.10/max(gx.std(),1e-9);N=np.dstack([-gx*k,gy*k,np.ones_like(h)]);N/=np.linalg.norm(N,axis=2)[...,None];return Image.fromarray(((N*.5+.5)*255).astype('u1'))
class Solid:
    """invisible collision: upright quads, both sides, grouped by 512 m square"""
    def __init__(s): s.d={}
    def quad(s,a,b,z0a,z0b,z1a,z1b):
        k=(int((a[0]+b[0])//1024),int((a[1]+b[1])//1024));L=s.d.setdefault(k,[]);L.append(((a[0],z0a,-a[1]),(b[0],z0b,-b[1]),(b[0],z1b,-b[1]),(a[0],z1a,-a[1])))
    def line(s,c,z,h,low=.6):
        c=np.asarray(c);z=np.asarray(z,float)
        for i in range(len(c)-1):
            if np.linalg.norm(c[i+1]-c[i])>.05 and np.isfinite(z[i:i+2]).all(): s.quad(c[i],c[i+1],z[i]-low,z[i+1]-low,z[i]+h,z[i+1]+h)
    def post(s,x,y,z,r,h,rot=0.):
        c=[(x+r*np.cos(t+rot),y+r*np.sin(t+rot)) for t in np.pi/4+np.arange(5)*np.pi/2];[s.quad(np.array(c[i]),np.array(c[i+1]),z-.4,z-.4,z+h,z+h) for i in range(4)]
    def out(s,ME,name):
        n=0
        for (i,j),L in sorted(s.d.items()):
            for c in range(0,len(L),6000):
                Q=np.array(L[c:c+6000],'f4');V=Q.reshape(-1,3);m=len(Q);nr=np.cross(Q[:,1]-Q[:,0],Q[:,3]-Q[:,0]);nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-9;T=np.arange(m)[:,None,None]*4+np.array([[0,1,2],[0,2,3],[2,1,0],[3,2,0]])[None];ME[part((i+.5)*512)].append((f'1WALL_{name}_{i}_{j}_{c//6000}'.replace('-','m'),'so_none',V,np.repeat(nr,4,0),np.zeros((len(V),2),'f4'),T.reshape(-1,3).astype('u2'),dict(visible=False,shadow=False)));n+=4*m
        return n
def main():
    S=pickle.load(open(f'{D}/shapes.pkl','rb'));rd=pickle.load(open(f'{D}/roads.pkl','rb'));surf(np.zeros((1,2)));O=Out(512.);X=Solid();cnt=collections.Counter();R,have=S['R'],S['have'];A=rd['main']+rd['side'];PO=S['P'];say('loaded')
    O.mat('so_none',O.tex('so_none.dds',Image.new('RGB',(16,16),(90,90,90))));O.mat('la_water',[O.tex('la_water.dds',Image.new('RGBA',(16,16),(62,72,60,228))),O.tex('la_ripples.dds',ripples())],shader='ksPerPixelNM_UVMult',name='water_land',cell=1536.,mk=dict(blend=1,depth=1),mesh=dict(far=4000.,shadow=False,transparent=True),ksAmbient=.3,ksDiffuse=.1,ksSpecular=2.9,ksSpecularEXP=250.)
    for p,lv in S['water']:
        p=p.buffer(.8).simplify(.3).segmentize(60.)
        for g in getattr(p,'geoms',[p]):
            t=[np.array(q.exterior.coords[:3]) for q in shapely.constrained_delaunay_triangles(g).geoms]
            for q in t:
                q=q if cr2(q[1]-q[0],q[2]-q[0])>0 else q[::-1];O.add('la_water',g3(q,np.full(3,lv)),np.tile([0,1.,0],(3,1)),q/9.,[[0,1,2]])
        cnt['water']+=1
    # ---- edge of the map
    U=unary_union([R.buffer(.3),have.buffer(.3)]);U=max(getattr(U,'geoms',[U]),key=lambda q:q.area);U=Polygon(U.exterior);hz=old_height(have);hv=have.buffer(1.);prepare(hv)
    def ground(c): z=surf(c);o=~np.isfinite(z);z[o]=hz(c[o]) if o.any() else 0;return z
    E=U.buffer(-1.5);L=E.exterior;s=np.arange(0,L.length,4.);c=np.array([L.interpolate(v).coords[0] for v in s]);c=np.vstack([c,c[:1]]);z=ground(c);bad=~np.isfinite(z);print('   edge',round(L.length/1e3,1),'km, points without ground',int(bad.sum()));z[bad]=np.interp(np.where(bad)[0],np.where(~bad)[0],z[~bad]);X.line(c,z,5.,3.);pickle.dump(dict(U=U,line=c,z=z),open(f'{D}/edge.pkl','wb'))
    n_=int(np.ceil(1));O.mat('so_post',O.tex('so_post.dds',noise_tex((112,100,84),.12,seed=4)),name='edge_post',mesh=dict(far=260.,shadow=False),ksAmbient=.4,ksDiffuse=.36);O.mat('so_wire',O.tex('so_wire.dds',Image.new('RGB',(16,16),(104,106,106))),name='edge_wire',mesh=dict(far=110.,shadow=False),ksAmbient=.4,ksDiffuse=.3);O.mat('so_block',O.tex('so_block.dds',block_tex()),name='edge_block',ksAmbient=.42,ksDiffuse=.40)
    allr=S['allr'].buffer(1.2);prepare(allr);F=U.buffer(-1.9).exterior;s=np.arange(0,F.length,4.);f=np.array([F.interpolate(v).coords[0] for v in s]);f=np.vstack([f,f[:1]]);zf=surf(f);ok=np.isfinite(zf)&~contains_xy(allr,f[:,0],f[:,1])&~contains_xy(hv,f[:,0],f[:,1]);wt=unary_union([p for p,_ in S['water']]).buffer(1);prepare(wt);ok&=~contains_xy(wt,f[:,0],f[:,1])
    for i in np.where(ok)[0]: tube(O,'so_post',(f[i,0],zf[i]-.2,-f[i,1]),(f[i,0],zf[i]+1.3,-f[i,1]),.06,.055,4,at=f[i]);cnt['fence posts']+=1
    for i in np.where(ok[:-1]&ok[1:])[0]:
        d=f[i+1]-f[i];nv=np.array([d[1],0,d[0]])/np.linalg.norm(d)
        for y in(.35,.65,.95,1.22): ribbon(O,'so_wire',g3(f[i:i+2],zf[i:i+2]+y-.008),g3(f[i:i+2],zf[i:i+2]+y+.008),np.array([0,1.]),N=np.tile(nv,(2,1)),two=True,at=f[i])
    # ---- barricades where a road is cut by the edge
    C=E.exterior;cut=0
    def barricade(l):
        nonlocal cut
        n=max(1,int(np.ceil(l.length/2.)));q=[np.array(l.interpolate((i+.5)/n,normalized=True).coords[0]) for i in range(n)];a,b=np.array(l.coords[0]),np.array(l.coords[-1]);d=(b-a)/max(np.linalg.norm(b-a),1e-6);nv=np.array([d[1],-d[0]])
        for i,p in enumerate(q):
            y=float(ground(np.array([p]))[0])
            if np.isfinite(y): h=l.length/n/2-.03;boxy(O,'so_block',(p[0],y+.42,-p[1]),nv,.24,h,.44,uv=[[i%2*.5,1],[i%2*.5+.5,1],[i%2*.5+.5,0],[i%2*.5,0]],at=p)
        cut+=1
    ro=unary_union([PO[i].buffer(0) for i in range(len(A)) if A[i]['group']!='path']).buffer(0);k=LineString(U.buffer(-3.2).exterior.coords).intersection(ro)
    for l in getattr(k,'geoms',[k]):
        if l.geom_type=='LineString' and l.length>1.2: barricade(l)
    print('   barricades in the countryside',cut)
    # ---- golf: a flag on every green
    O.mat('so_flag',O.tex('so_flag.dds',Image.new('RGB',(16,16),(196,34,36))),name='golf_flag',mesh=dict(far=700.,shadow=False),ksAmbient=.5,ksDiffuse=.4);O.mat('so_pole',O.tex('so_pole.dds',Image.new('RGB',(16,16),(236,232,214))),name='golf_pole',mesh=dict(far=500.,shadow=False),ksAmbient=.5,ksDiffuse=.4)
    for p in [np.array(Polygon(geo(x)).buffer(0).representative_point().coords[0]) for x in osm() if x['type']=='way' and x.get('tags',{}).get('golf')=='green' and len(x['geometry'])>3]+[np.array(e['at'],float) for e in golf().get('green',[])]:
            y=float(surf([p])[0])
            if np.isfinite(y) and R.contains(Point(*p)): b=np.array([p[0],y,-p[1]]);tube(O,'so_pole',b,b+[0,2.2,0],.02,.016,5,at=p);V=np.array([b+[0,2.18,0],b+[0,1.8,0],b+[.52,1.97,.12]]);nn=np.cross(V[1]-V[0],V[2]-V[0]);nn/=np.linalg.norm(nn);O.add('so_flag',np.vstack([V,V]),np.vstack([np.tile(nn,(3,1)),np.tile(-nn,(3,1))]),np.full((6,2),.5),[[0,1,2],[5,4,3]],at=p);cnt['golf flags']+=1
    # ---- solid things
    t=np.load(f'{OUTL}/trunks.npy') if os.path.exists(f'{OUTL}/trunks.npy') else np.zeros((0,4))
    for x,y,z_,r in t: X.post(x,y,z_,max(r,.12),2.5)
    cnt['trunks']=len(t)
    for q in [v for f in('solids','over_solids','detail_solids') if os.path.exists(f'{OUTL}/{f}.pkl') for v in pickle.load(open(f'{OUTL}/{f}.pkl','rb'))]:
        if q[0]=='wall': X.line(q[1],q[2],q[3],.3)
        else: X.post(*q[:3],q[3],q[4])
        cnt['walls' if q[0]=='wall' else 'posts']+=1
    for c_,lo,hi in pickle.load(open(f'{OUTL}/house_solids.pkl','rb')) if os.path.exists(f'{OUTL}/house_solids.pkl') else []: X.line(c_,np.full(len(c_),lo),hi-lo,0);cnt['houses']+=1
    O.save('solid');T,M,ME=pickle.load(open(f'{OUTL}/solid.pkl','rb'));n=X.out(ME,'land');pickle.dump((T,M,ME),open(f'{OUTL}/solid.pkl','wb'));say(dict(cnt),'collision triangles',n)
def block_tex():
    im=Image.new('RGB',(256,128),(206,202,194));d=ImageDraw.Draw(im);d.rectangle((0,0,127,127),fill=(186,40,34));[d.line((x,0,x,127),fill=(90,84,80),width=3) for x in(0,128)];d.rectangle((0,118,255,127),fill=(80,78,74));return im
if __name__=='__main__': main()
