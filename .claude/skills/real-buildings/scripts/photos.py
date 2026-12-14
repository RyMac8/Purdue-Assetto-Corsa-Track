"""Mapillary photos that show a given side of a building. photos.py <osm id> [side numbers, comma separated | all] [--get n]
Lists, per side longer than 2 m, the photos that stand in front of it and look at it, best first (newest counts). --get downloads the best n per side with the project's own token script (the token is never printed),
logs id, author and year in data/mapillary/credits.json (CC BY-SA 4.0) and in the building folder, and makes sheet.jpg."""
import argparse,datetime,urllib.request,importlib.util,contextlib,io
from rb import *
from PIL import Image,ImageDraw
A=argparse.ArgumentParser();A.add_argument('id',type=int);A.add_argument('sides',nargs='?',default='all');A.add_argument('--get',type=int,default=0);A.add_argument('--far',type=float,default=70);A.add_argument('--sheet',default='sheet');a=A.parse_args()
t,g=osm()[a.id];c=np.array(g.centroid.coords[0]);D=f'{DB}/{a.id}';os.makedirs(D,exist_ok=True);R=g.bounds;far=a.far
I=jload('data/mapillary/images.json');G=np.array([(i.get('computed_geometry') or i['geometry'])['coordinates'] for i in I]);P=ll([(q[1],q[0]) for q in G]);near=np.flatnonzero((P[:,0]>R[0]-far)&(P[:,0]<R[2]+far)&(P[:,1]>R[1]-far)&(P[:,1]<R[3]+far))
def cand(s):
    m=(s['a']+s['b'])/2;o=[]
    for j in near:
        v=m-P[j];d=float(np.linalg.norm(v));front=float((P[j]-m)@s['n'])
        if d>far or d<3 or front<2: continue
        I_=I[j];h=I_.get('computed_compass_angle') or I_.get('compass_angle') or 0;dh=abs((h-np.degrees(np.arctan2(v[0],v[1]))+180)%360-180);ob=np.degrees(np.arccos(np.clip(front/d,-1,1)))
        if I_.get('is_pano'): dh=0
        if dh>48: continue
        y=datetime.datetime.fromtimestamp(I_['captured_at']/1000).year;o.append((abs(d-max(12,s['l']*.8))*.5+dh*.5+max(0,ob-25)*.9-(y-2015)*1.6,int(j),round(d),round(dh),round(ob),y))
    return sorted(o)
SS=[s for s in sides(g) if s['l']>2] if a.sides=='all' else [s for s in sides(g) if s['i'] in map(int,a.sides.split(','))];pick=[]
for s in SS:
    q=cand(s);print(f"side {s['i']} {s['l']:.1f} m {compass(s['n'])}: {len(q)} photos |",' '.join(f"{I[j]['id']}({y},{d}m,off{dh},angle{ob})" for _,j,d,dh,ob,y in q[:4]))
    u=[]
    for r in q:
        if len(u)>=a.get: break
        if all(np.hypot(*(P[r[1]]-P[w[1]]))>4 for w in u): u.append(r)
    pick+=[(s,r) for r in u]
if a.get:
    sp=importlib.util.spec_from_file_location('m','scripts/06_mapillary.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
    with contextlib.redirect_stdout(io.StringIO()): T=m.token()
    cf='data/mapillary/credits.json';C=jload(cf,{});L=jload(f'{D}/photos.json',{});out=[]
    for s,(_,j,d,dh,ob,y) in pick:
        i=I[j];p=f"data/mapillary/{i['id']}_2048.jpg"
        try:
            q=json.load(urllib.request.urlopen(urllib.request.Request(f"https://graph.mapillary.com/{i['id']}?fields=thumb_2048_url,width,height,camera_parameters,camera_type,computed_rotation,computed_altitude,is_pano",headers={'Authorization':'OAuth '+T}),timeout=60))
            if not os.path.exists(p): open(p,'wb').write(urllib.request.urlopen(q['thumb_2048_url'],timeout=90).read())
        except Exception as e: print('failed',i['id'],type(e).__name__);continue
        by=(i.get('creator') or {}).get('username');C[i['id']]=dict(by=by,year=y,license='CC BY-SA 4.0',url='https://www.mapillary.com/app/?pKey='+i['id'])
        e=L.setdefault(i['id'],dict(file=p,by=by,year=y,month=datetime.datetime.fromtimestamp(i['captured_at']/1000).month,license='CC BY-SA 4.0',pos=P[j].round(2).tolist(),heading=i.get('computed_compass_angle') or i.get('compass_angle'),camera={k:q.get(k) for k in('camera_parameters','camera_type','computed_rotation','computed_altitude','is_pano','width','height')},sides=[]))
        if s['i'] not in e['sides']: e['sides'].append(s['i']);
        out.append((p,f"side {s['i']} {compass(s['n'])} {y} {d} m angle {ob} id {i['id']}"))
    jsave(cf,C);jsave(f'{D}/photos.json',L);seen=[];[seen.append(q) for q in out if q[0] not in [z[0] for z in seen]];W=760;h=560;S=Image.new('RGB',(W*2,h*-(-len(seen)//2)));dr=ImageDraw.Draw(S)
    for k,(p,t_) in enumerate(seen): im=Image.open(p).convert('RGB');im.thumbnail((W,h-20));S.paste(im,(k%2*W,k//2*h+18));dr.text((k%2*W+4,k//2*h+3),t_,fill=(255,255,0))
    S.save(f'{D}/{a.sheet}.jpg',quality=85);print(len(seen),'photos ->',f'{D}/{a.sheet}.jpg')
