"""Buildings with their own Blender model (skill real-buildings, .claude/skills/real-buildings). Their measured specs stay in data/buildings/, which git ignores.
09_houses.py leaves their old version out but keeps outline, height and solid wall in data/houses.pkl; the models and their own solid parts (steps, ramps, posts) are in buildings.kn5, a small file the game loads next to west_lafayette.kn5,
so a better model only changes that file. 13_layouts.py lists it, 05n_buildings.py checks it."""
import os,json
import numpy as np
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
NAME='buildings.kn5';KN=f'build/west_lafayette/{NAME}';JS='data/buildings/real.json'
R=json.load(open(JS,encoding='utf8')) if os.path.exists(KN) and os.path.exists(JS) else {}
IDS={int(i) for i in R}
# a new building on the ground of torn-down ones: the map's old outlines go, its own footprint takes their place
SHAPE={int(i):r['solid_rings'][0] for i,r in R.items() if r.get('solid_rings')};GONE={int(q) for i,r in R.items() for q in r.get('replaces',[])}-set(SHAPE)
def copy(out):
    """put the buildings file next to the joined track; without models there must be no old one left"""
    import shutil
    if IDS: shutil.copyfile(KN,f'{out}/{NAME}')
    elif os.path.exists(f'{out}/{NAME}'): os.remove(f'{out}/{NAME}')
def has(i): return int(i) in IDS
def mark(B,col,EXT): return {k:(len(b[0]),b[4]) for k,b in B.d.items()},len(col),len(EXT)
def drop(B,q,gone=lambda v:True):
    """take back the visible pieces drawn since mark() q; gone(corners) says which"""
    n=0
    for k,b in list(B.d.items()):
        i,o=q[0].get(k,(0,0));keep=[(v,nn,uv,t) for v,nn,uv,t in zip(b[0][i:],b[1][i:],b[2][i:],b[3][i:])];base=o;c=b[4];b[4]=o;del b[0][i:],b[1][i:],b[2][i:],b[3][i:]
        for v,nn,uv,t in keep:
            if gone(v): n+=1
            else: b[0].append(v);b[1].append(nn);b[2].append(uv);b[3].append(t-base+b[4]);b[4]+=len(v)
            base+=len(v)
        assert base==c
        if not b[0]: del B.d[k]
    return n
def cut(id,g,q,B,col,EXT):
    """after build(): the old walls, roof, awnings and signs go; of its solid parts only those that stand on the outline stay"""
    n=drop(B,q);new=col[q[1]:];del col[q[1]:];del EXT[q[2]:]
    for c,a,b in new:
        p=Polygon(c).buffer(0)
        if p.area and p.intersection(g).area>.6*p.area: col.append((c,a,b))
    return n
def cut_area(B,q,G):
    """after campus_marks: hand-made landmark parts standing on a modelled building go"""
    U=unary_union([g for i,g in G.items() if has(i)]).buffer(1.);return 0 if U.is_empty else drop(B,q,lambda v:U.contains(Point(v[:,0].mean(),-v[:,2].mean())))
