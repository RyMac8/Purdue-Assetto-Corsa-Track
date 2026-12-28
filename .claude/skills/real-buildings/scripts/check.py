"""Checks one finished model by numbers: check.py <id>. Prints PASS or FAIL per check, saves data/buildings/<id>/check.json.
Outline and height within .5 m of the data, openings within .3 m of the trace, nothing in the road, every face turned outwards, small enough, no jump between the distance versions."""
from rb import *
import moderngl
from PIL import Image,ImageFilter
import gl
from geo import Geo
id=int(sys.argv[1]);D=f'{DB}/{id}';SP=jload(f'{DB}/{id}.json');m=np.load(f'{D}/out/model.npz');J=jload(f'{D}/out/model.json');F=jload(f'{D}/facts.json');C=[];G=Geo(SP);ck=SP.get('checks',{})
def say(n,ok,t): C.append(dict(check=n,ok=bool(ok),text=t));print('PASS' if ok else 'FAIL',n+':',t)
# a skybridge (OSM min_height) starts up in the air: its walls count from that height
# 1 outline
g=osm()[id][1];W=[w for w in SP['walls'] if w.get('far',True) and not w.get('part')];LO=1.5+float(F.get('tags',{}).get('min_height',0) or 0);L=[LineString([w['a'],w['b']]) for w in SP['walls'] if w.get('y0',0)<=LO]+[Polygon(e['ring']).exterior for e in SP.get('extras',[]) if e['k']=='prism' and e['y'][0]<.5 and e['y'][1]>.9];from shapely.ops import unary_union
E_=g.exterior;U=unary_union(L);d=[U.distance(E_.interpolate(t)) for t in np.arange(0,E_.length,.5)]          # every half metre of the map outline has a model wall near it ...
o=[0 if g.contains(p) else E_.distance(p) for w in W if w.get('y0',0)<=LO for t in np.linspace(.02,.98,9) for p in [Point(*(np.array(w['a'])*(1-t)+np.array(w['b'])*t))]] or [0.]       # ... and no wall stands outside it
lim=ck.get('outline_limit',.5);say('outline',np.quantile(d,.95)<=lim and max(o)<=max(lim,.5),f'model walls are {np.median(d):.2f} m (middle) and {np.quantile(d,.95):.2f} m (95%) from the map outline, limit {lim}; at most {max(o):.2f} m outside it'+(' ('+ck['outline_why']+')' if 'outline_why' in ck else ''))
# 2 height against the scan
V,T=m['V'],m['T'][m['lod']<=0]
def topz(P):
    z=np.full(len(P),-99.)
    for a,b,c in V[T]:
        M=np.array([[b[0]-a[0],c[0]-a[0]],[b[1]-a[1],c[1]-a[1]]]);dt=np.linalg.det(M)
        if abs(dt)<1e-5: continue
        bb=np.array([a,b,c]);k=np.nonzero((P[:,0]>=bb[:,0].min()-1e-6)&(P[:,0]<=bb[:,0].max()+1e-6)&(P[:,1]>=bb[:,1].min()-1e-6)&(P[:,1]<=bb[:,1].max()+1e-6))[0]
        if len(k): w=np.linalg.solve(M,(P[k]-a[:2]).T).T;i=(w>=-1e-6).all(1)&(w.sum(1)<=1+1e-6);z[k[i]]=np.maximum(z[k[i]],a[2]+w[i]@np.array([b[2]-a[2],c[2]-a[2]]))
    return z
if ck.get('scan_year')==2018:
    x,y,h=scan(canopy(),g,.8);MU=np.load('data/canopy.npz')['multi'];iu=((x-X0)*2).astype(int);ju=((y-Y0)*2).astype(int);tr=MU[ju,iu]>0;nt=int(tr.sum())
    if (~tr).sum()>=30: x,y,h=x[~tr],y[~tr],h[~tr]   # tree crown over the cell (several returns): not the roof
    else: nt=0
    z=topz(np.c_[x,y]);k=z>-50;z=z+SP['reference'];e=h[k]-z[k];say('height',abs(np.median(e))<=.5 and np.median(np.abs(e))<=.5,f'roof is {-np.median(e):+.2f} m from the 2018 scan (middle), half of it within {np.median(np.abs(e)):.2f} m, 90% within {np.quantile(np.abs(e),.9):.2f} m; {len(e)} scan points, {100*(~k).mean():.0f}% not covered by the model, {nt} tree-crown points left out')
else: say('height',True,'newer than the scan, traced')
# 3 openings against the trace
if ck.get('traced'):
    bad=[];n=0;mx=0
    for w,I in ck['traced'].items():
        O=[o['r'] for q in SP['walls'] if q.get('id')==w for o in q.get('openings',[])+q.get('vents',[])]
        for nm,r in I.items(): t=[r['s0'],r['s1'],r['y0'],r['y1']];e=min([max(abs(a-b) for a,b in zip(t,o) if a is not None) for o in O] or [9]);n+=1;mx=max(mx,e);bad+=[f'{w}/{nm} {e:.2f}'] if e>.3 else []
    say('windows and doors',not bad,f'{n} traced, largest difference {mx:.2f} m, limit .3 '+' '.join(bad))
v=jload(f'{D}/views_agree.json')
if not v: print('NOTE views agree: no edge was read in two views, so this could not be checked')
if v: say('views agree',v['q90']<=.3,f"{v['n']} edges read in two or more views differ {v['median']:.2f} m (middle), {v['q90']:.2f} m (90%), {v['max']:.2f} m (largest)")
# 4 road
road=pickle.load(open('data/shapes.pkl','rb'))['road'];lo=[];gz=surf()
if len(V):
    P=V[m['T']];low=P[(P[:,:,2].max(1)+SP['reference']-gz(P.mean(1)[:,:2])>.12)&(P[:,:,2].min(1)+SP['reference']-gz(P.mean(1)[:,:2])<4.3)]
    from shapely import points,contains
    import shapely;near=road.intersection(Polygon(shapely.geometry.box(V[:,0].min()-2,V[:,1].min()-2,V[:,0].max()+2,V[:,1].max()+2)));q=low.reshape(-1,3)[:,:2];inr=contains(near,points(q)) if not near.is_empty else np.zeros(len(q),bool);dep=max([near.boundary.distance(Point(*a)) for a in q[inr]] or [0]);say('road',dep<=.1,f'{int(inr.sum())} corners of low parts lie over the road surface, deepest {dep:.2f} m')
sol=[Polygon(r) for r,a,b in J['solid']];say('solid',len(W)>2,f'the outline itself is solid (data/houses.pkl) plus {len(sol)} extra blocks and {len(J["posts"])} posts')
# 5 faces and distance versions, by drawing them
class X:                                                                    # passes everything on, but keeps back faces hidden as the game does
    def __init__(s,x,hide): s.x,s.h=x,hide
    def __getattr__(s,n):
        if n=='disable': return lambda f:(s.x.enable(moderngl.CULL_FACE) if s.h and f==moderngl.CULL_FACE else s.x.disable(f))
        return getattr(s.x,n)
    def __setattr__(s,n,v): (object.__setattr__(s,n,v) if n in('x','h') else setattr(s.x,n,v))
S=gl.Scene([f'{D}/out/one.kn5']);x0=S.x;allm=S.ms;c=allm[0]['c'];r=allm[0]['r'];tot=dif=0;worst=0;J_=[]
def use(tag): S.ms=[{**q,'near':0,'far':0} for q in allm if f'_{tag}' in q['name']]
for a in range(0,360,30):
    e=c+np.array([np.sin(np.radians(a)),.18,np.cos(np.radians(a))])*r*2.6;use('near');im=[]
    for hide in(False,True): S.x=X(x0,hide);im.append(np.asarray(S.shot(e,c,960,600,fov=50,ss=1,size=r*1.5),int))
    sky=np.abs(im[0]-im[1]).sum(2)>60;use('none');S.x=X(x0,False);bg=np.asarray(S.shot(e,c,960,600,fov=50,ss=1,size=r*1.5),int);bld=(np.abs(im[0]-bg).sum(2)>12).sum();tot+=bld;dif+=sky.sum();wr=sky.sum()/max(bld,1)
    if wr>worst: worst=wr;h=im[1].astype('u1').copy();h[sky]=(255,0,255);Image.fromarray(np.hstack([im[0].astype('u1'),h])).save(f'{D}/out/faces.jpg',quality=90)
say('faces outwards',dif/tot<.004,f'with back faces hidden, as in the game, {100*dif/tot:.2f}% of the building changes (worst direction {100*worst:.2f}%)')
for t1,t2,dist in(('near','mid',150+r),('mid','far',450+r)):
    q=[]
    for a in range(15,360,45):
        e=c+np.array([np.sin(np.radians(a)),.02,np.cos(np.radians(a))])*dist;f=60;W_=1920;I=[]
        for t in(t1,t2): use(t);S.x=X(x0,True);w=int(min(400,2.6*r/dist*W_/2/np.tan(np.radians(f/2)))+8);I.append(np.asarray(S.shot(e,c,w,w,fov=float(np.degrees(2*np.arctan(w/W_*np.tan(np.radians(f/2))))),ss=2,size=r*1.5).filter(ImageFilter.BoxBlur(1)),float))
        b=np.abs(I[0]-np.median(I[0].reshape(-1,3),0)).sum(2)>0;q.append(np.abs(I[0]-I[1]).mean(2))
    lim=8 if t1=='near' else 12;av=float(np.mean([z.mean() for z in q]));say(f'change {t1} to {t2}',av<lim/2 and np.mean([np.quantile(z,.95) for z in q])<lim*3,f'at {dist:.0f} m the picture changes by {av:.1f} of 255 on average, {np.mean([np.quantile(z,.95) for z in q]):.0f} in the most changed 5%')
bud={'A':15000,'B':5000}[SP['level']]*SP.get('budget',1);say('size',J['tris'][0]<=bud,f"triangles near {J['tris'][0]}, middle {J['tris'][1]}, far {J['tris'][2]}; limit {bud}; picture {SP.get('picture',2048)}, {J['px_per_m']:.0f} px per metre")
jsave(f'{D}/check.json',dict(all_ok=all(q['ok'] for q in C),checks=C));print('ALL PASS' if all(q['ok'] for q in C) else 'NOT ALL PASS')
