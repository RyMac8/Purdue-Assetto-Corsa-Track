"""Ranks every building by how much a driver sees of it -> data/buildings/ranking.json.   rank.py [build | next <n> | why <id>]
A view point every 12 m on every public road; for each building within 260 m: how large it stands in view (width x height / distance squared), times the share of sight lines that no other building blocks.
Score = sum over all view points; the lap route counts three times. Level A: shops, landmarks and corner buildings that are seen well; B: stands at a road and is seen; C: the rest."""
from rb import *
from shapely.strtree import STRtree
from shapely.geometry import box
sys.path.insert(0,'scripts')
F=f'{DB}/ranking.json'
def build():
    B=osm();I=pickle.load(open('data/houses.pkl','rb'))['info'];sh=pickle.load(open('data/shapes.pkl','rb'));area=sh['area'];ids=[i for i,(t,g) in B.items() if g.intersects(area) and g.area>12];G=[B[i][1] for i in ids];H=np.array([float(I.get(i,{}).get('h',3.)) for i in ids]);T=STRtree(G);C=np.array([g.centroid.coords[0] for g in G]);lap=LineString(jload('data/lap.json')['points']).buffer(6.)
    W=[w for w in ways() if w['tags'].get('highway') not in('footway','path','cycleway','steps','pedestrian','track')];P=[];K=[];end={}
    for w in W:
        l=LineString(w['g']).intersection(area)
        for q in getattr(l,'geoms',[l]):
            if q.length<1: continue
            for s in np.arange(6,max(q.length,7),12.): p=q.interpolate(s);P.append((p.x,p.y));K.append(3. if lap.contains(p) else .35 if w['tags'].get('highway')=='service' else 1.)
        if w['tags'].get('highway')!='service':
            for n in w['nodes']: end.setdefault(n,set()).add(w['tags'].get('name') or w['id'])
    P=np.array(P);K=np.array(K);S=np.zeros(len(ids));best=np.zeros(len(ids));road=STRtree([LineString(w['g']) for w in W]);RL=[LineString(w['g']) for w in W]
    X=[];nodes={}
    for w in W:
        for n,p in zip(w['nodes'],w['g']): nodes[n]=p
    X=STRtree([Point(nodes[n]) for n,s in end.items() if len(s)>1 and n in nodes])
    for p,k in zip(P,K):
        pt=Point(p);J=T.query(box(p[0]-260,p[1]-260,p[0]+260,p[1]+260));d=np.hypot(*(C[J]-p).T);J=J[d<260]
        if not len(J): continue
        L=[];o=[]
        for j in J:
            u=C[j]-p;l=np.hypot(*u)+1e-6;n=np.array([-u[1],u[0]])/l;r=np.sqrt(G[j].area)*.35
            for a in(-1,0,1): L.append(LineString([p,C[j]+n*a*r]));o.append(j)
        a,b=T.query(L,predicate='intersects');o=np.array(o);bad=np.zeros(len(L),bool);m=b!=o[a]
        # a lower building in front hides only what it covers: it blocks when it reaches above the line from the driver's eye to two thirds of the target's height
        for q,j in zip(a[m],b[m]):
            if bad[q]: continue
            t=o[q];dt=np.hypot(*(C[t]-p));dj=max(G[j].distance(pt),1.)
            if dj<dt and H[j]>1.2+(H[t]*.67-1.2)*dj/dt: bad[q]=True
        free=1-np.bincount(o,bad,len(ids))/3;d=np.maximum(np.array([G[j].distance(pt) for j in J]),6.);v=np.sqrt([G[j].area for j in J])*H[J]/(d*d+60)*free[J];S[J]+=k*v;best[J]=np.maximum(best[J],v)
    import campus as CP
    from stores import STORE
    HE=jload('scripts/heroes.json',{});R=[]
    for j in np.argsort(-S):
        i=ids[j];near=road.query(G[j],predicate='dwithin',distance=45.);dist=min([RL[q].distance(G[j]) for q in near] or [999.]);corner=len(X.query(G[j],predicate='dwithin',distance=28.))>0;known=i in STORE or i in CP.LOOK or (str(i) in HE and (G[j].area>260 or H[j]>7))
        lv='A' if (known and S[j]>np.quantile(S,.55)) or (corner and S[j]>np.quantile(S,.9)) else 'B' if dist<45 and S[j]>np.quantile(S,.25) else 'C'
        R.append(dict(id=i,level=lv,score=round(float(S[j]),2),road=round(float(dist),1),height=float(H[j]),area=round(G[j].area),corner=bool(corner),newer_than_scan=i in getattr(CP,'LEVEL',{})))
    jsave(F,R);import collections;print(len(R),'buildings ranked:',dict(collections.Counter(r['level'] for r in R)),'|',len(P),'view points')
def order():
    """A first, then B, then C, each by score; buildings already done or not wanted are left out"""
    st=jload(f'{DB}/status.json',{});return sorted([r for r in jload(F) if st.get(str(r['id']),{}).get('state','new') in('new','started')],key=lambda r:(r['level'],-r['score']))
if __name__=='__main__':
    a=sys.argv[1] if len(sys.argv)>1 else 'build'
    if a=='build': build()
    elif a=='next': [print(r) for r in order()[:int(sys.argv[2])]]
    elif a=='why': print(next(r|dict(place=n+1) for n,r in enumerate(jload(F)) if r['id']==int(sys.argv[2])))
