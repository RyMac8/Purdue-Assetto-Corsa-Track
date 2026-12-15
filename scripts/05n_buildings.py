"""Step 5n: checks the file with the modelled buildings (buildings.kn5) against the track beside it.   05n_buildings.py <track folder>"""
from common import *
import sys,pickle;sys.path.insert(0,'scripts');import kn5
def OSMG(i):
    sys.path.insert(0,'.claude/skills/real-buildings/scripts');from rb import osm;return osm()[i][1]
from shapely.geometry import Polygon,Point
from shapely import contains_xy,prepare
F=sys.argv[1];f=f'{F}/buildings.kn5';bad=0
def say(ok,t):
    global bad
    bad+=not ok;print('ok  ' if ok else 'BAD ',t)
H=pickle.load(open('data/houses.pkl','rb'));want=set(H.get('real',[]))
if not os.path.exists(f): say(not want,f'no buildings.kn5, buildings left out of the houses file: {len(want)}');sys.exit(bool(bad))
k=kn5.read(f);raw=k['raw'];M=[n for n in k['nodes'] if n['cls']==2];vis=[n for n in M if n['rend']];sol=[n for n in M if not n['rend']];ids={int(n['name'].split('_')[1]) for n in vis}
print(os.path.getsize(f)>>20,'MB |',len(ids),'buildings | meshes',len(vis),'| solid',len(sol),'| pictures',len(k['tex']))
say(k['left']==0,f"whole file readable, unread bytes {k['left']}")
say(ids==want,f'every building is in exactly one of the two files: modelled {len(ids)}, left out of the houses {len(want)}, only in one of the lists {sorted(ids^want)}')
D={}
for n in M: D[n['name']]=(np.frombuffer(raw,'<f4',n['nv']*11,n['v']).reshape(-1,11).astype(float),np.frombuffer(raw,'<u2',n['ni'],n['i']).reshape(-1,3).astype(int))
say(all(np.isfinite(v).all() and len(v)<65000 and t.max()<len(v) for v,t in D.values()) and all(n['mat']<len(k['mats']) for n in M),'numbers, sizes and materials valid')
bend=max(abs(np.linalg.norm(v[:,a:a+3],axis=1)-1).max() for q,(v,t) in D.items() if q[0]!='1' for a in(3,8));say(bend<.01,f'normals and tangents have length 1, worst off by {bend:.4f}')
other=[q for q in os.listdir(F) if q.endswith('.kn5') and q!='buildings.kn5'];names=[n['name'] for n in M];dup=set()
for q in other: dup|=set(names)&{n['name'] for n in kn5.read(f'{F}/{q}')['nodes']}
say(not dup and len(set(names))==len(names),f'no mesh name used twice, also not in {", ".join(other)}')
ini=[q for q in os.listdir(F) if q.startswith('models_')];say(len(ini)>0 and all(open(f'{F}/{q}').read().count('FILE=buildings.kn5')==1 for q in ini),f'every layout loads it once: {", ".join(sorted(ini))}')
road=pickle.load(open('data/shapes.pkl','rb'))['road'];core=road.buffer(-.3);prepare(core);hit=[]
for n in sol:
    v,t=D[n['name']];c=v[t][:,:,[0,2]];w=np.linspace(0,1,9)
    for a,b in((0,1),(1,2),(0,2)):
        p=(c[:,a,None]*(1-w)[:,None]+c[:,b,None]*w[:,None]).reshape(-1,2)
        if contains_xy(core,p[:,0],-p[:,1]).any(): hit.append(n['name']);break
say(not hit,f'solid parts standing in a street: {len(hit)} {hit[:5]}')
inn=[]
for n in sol:
    v,t=D[n['name']];q=v[t][:,:,:3];g=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);inn.append(bool(((g*v[t[:,0],3:6]).sum(1)<=0).any()))
say(not any(inn),'solid parts face outwards')
FT={i:(H['feet'][i] if i in H['feet'] else OSMG(i)) for i in ids}   # landmarks drawn by campus_marks (Mackey dome) have no house footprint: use the map outline
miss=[i for i in ids if not any(Polygon(c).buffer(0).intersection(FT[i]).area>.5*FT[i].area for c,_,_ in H['walls'] if len(c)>3)];say(not miss,f'outline of every modelled building is solid in the track file, missing: {miss}')
L={}
for n in vis: L.setdefault(n['name'].split('_')[1],[]).append(n)
g=[i for i,q in L.items() if sorted({(n['lin'],n['lout']) for n in q})[0][0]!=0 or any(a[1]!=b[0] for a,b in zip(sorted({(n['lin'],n['lout']) for n in q})[:-1],sorted({(n['lin'],n['lout']) for n in q})[1:])) or sorted({(n['lin'],n['lout']) for n in q})[-1][1]!=0]
say(not g,f'distance versions follow each other without a gap or overlap, wrong: {g}');print('BUILDINGS FILE OK' if not bad else f'BUILDINGS FILE: {bad} PROBLEMS');sys.exit(bool(bad))
