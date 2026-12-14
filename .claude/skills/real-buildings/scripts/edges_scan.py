"""Where the 2018 laser scan and the 2023 photo put each side: edges_scan.py <osm id> [least height]. For every side longer than 2 m: how far the scanned roof edge lies outside (+) or inside (-) the map outline (roof edge = wall + overhang)."""
from rb import *
id=int(sys.argv[1]);g=osm()[id][1];top=canopy();F=jload(f'{DB}/{id}/facts.json');y0=F['ground']['reference'];lim=float(sys.argv[2]) if len(sys.argv)>2 else 2.5
X,Y,H=scan(top,g.buffer(4),0);o={}
for s in sides(g):
    if s['l']<2: continue
    u=(s['b']-s['a'])/s['l'];q=np.column_stack([X,Y])-s['a'];al=q@u;n=q@s['n'];e=[]
    for c in np.arange(.5,s['l']-.4,.5):
        k=(np.abs(al-c)<.3)&(n>-4)&(n<4)
        r=None
        for z in np.arange(-1.5,3.6,.25):                                       # walk outwards from inside the roof until the ground shows
            w=k&(np.abs(n-z)<.3)
            if w.sum() and (H[w]-y0>lim).mean()>=.5: r=z
            elif r is not None and w.sum(): break
        if r is not None: e.append(r+.12)
    if e: o[s['i']]=dict(edge=round(float(np.median(e)),2),spread=round(float(np.percentile(e,80)-np.percentile(e,20)),2));print(f"side {s['i']:2d} {compass(s['n']):2s} {s['l']:5.1f} m: roof edge {np.median(e):+.2f} m from the outline (spread {o[s['i']]['spread']})")
F['scan_edges']=o;jsave(f'{DB}/{id}/facts.json',F)
