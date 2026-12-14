"""Fetch chosen Mapillary photos for reference (CC BY-SA 4.0). Usage: 06b_mapillary_get.py <sheet name> lat,lon[,heading] ...
Picks the newest photo nearest each point (roughly facing heading if given). Photographer is recorded in data/mapillary/credits.json."""
import json,sys,os,math,urllib.request,datetime,importlib.util
from PIL import Image,ImageDraw
sp=importlib.util.spec_from_file_location('m','scripts/06_mapillary.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);T=m.token()
I=json.load(open('data/mapillary/images.json'));cf='data/mapillary/credits.json';C=json.load(open(cf)) if os.path.exists(cf) else {};out=[]
for a in sys.argv[2:]:
    q=list(map(float,a.split(',')));best=None
    for i in I:
        g=(i.get('computed_geometry') or i['geometry'])['coordinates'];d=math.hypot((g[1]-q[0])*111050,(g[0]-q[1])*84700);h=i.get('computed_compass_angle',i.get('compass_angle',0)) or 0
        dh=abs((h-q[2]+180)%360-180) if len(q)>2 else 0;yr=datetime.datetime.fromtimestamp(i['captured_at']/1000).year
        s=d+dh*.35-(yr-2015)*2
        if d<60 and (best is None or s<best[0]): best=(s,i,d,h,yr)
    if not best: print('none near',a);continue
    _,i,d,h,yr=best;p=f"data/mapillary/{i['id']}.jpg"
    if not os.path.exists(p):
        u=json.load(urllib.request.urlopen(urllib.request.Request(f"https://graph.mapillary.com/{i['id']}?fields=thumb_1024_url",headers={'Authorization':'OAuth '+T}),timeout=60))['thumb_1024_url'];open(p,'wb').write(urllib.request.urlopen(u,timeout=90).read())
    C[i['id']]=dict(by=(i.get('creator') or {}).get('username'),year=yr,license='CC BY-SA 4.0',url='https://www.mapillary.com/app/?pKey='+i['id']);out.append((p,f'{a}  {yr}  {d:.0f} m away  facing {h:.0f}'))
json.dump(C,open(cf,'w'),indent=1);W=640;n=len(out);cols=3;rows=-(-n//cols);S=Image.new('RGB',(W*cols,490*rows));D=ImageDraw.Draw(S)
for k,(p,t) in enumerate(out): im=Image.open(p).convert('RGB');im.thumbnail((W,480));S.paste(im,(k%cols*W,k//cols*490));D.text((k%cols*W+6,k//cols*490+4),t,fill=(255,255,0))
S.save(f'data/mapillary/{sys.argv[1]}.jpg',quality=85);print(n,'photos,',sum(os.path.getsize(p) for p,_ in out)//1024,'KB; photographers:',{v['by'] for v in C.values()})
