"""Mapillary photos that look AT a place (CC BY-SA 4.0, reference only, nothing copied into textures). 06d_refs.py <sheet> name:x:y[:n] ...   x,y = metres on the track map"""
import json,sys,os,math,urllib.request,datetime,importlib.util
sys.path.insert(0,'scripts')
from common import *
from PIL import Image,ImageDraw
sp=importlib.util.spec_from_file_location('m','scripts/06_mapillary.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);T=m.token()
I=json.load(open('data/mapillary/images.json'));cf='data/mapillary/credits.json';C=json.load(open(cf)) if os.path.exists(cf) else {};out=[]
g=np.array([(i.get('computed_geometry') or i['geometry'])['coordinates'] for i in I]);P=ll([(b,a) for a,b in g]);H=np.array([i.get('computed_compass_angle') or i.get('compass_angle') or 0 for i in I],float);Y=np.array([datetime.datetime.fromtimestamp(i['captured_at']/1000).year for i in I])
for a in sys.argv[2:]:
    q=a.split(':');x,y=float(q[1]),float(q[2]);n=int(q[3]) if len(q)>3 else 1;d=np.hypot(P[:,0]-x,P[:,1]-y);b=np.degrees(np.arctan2(x-P[:,0],y-P[:,1]));dh=np.abs((H-b+180)%360-180);s=np.abs(d-30)*.6+dh*.8-(Y-2015)*1.5+(d<9)*40;used=[]
    for j in np.argsort(s):
        if len(used)>=n or d[j]>90: break
        if any(np.hypot(*(P[j]-P[u]))<9 and abs((H[j]-H[u]+180)%360-180)<30 for u in used): continue
        i=I[j];p=f"data/mapillary/{i['id']}.jpg"
        try:
            if not os.path.exists(p):
                u=json.load(urllib.request.urlopen(urllib.request.Request(f"https://graph.mapillary.com/{i['id']}?fields=thumb_1024_url",headers={'Authorization':'OAuth '+T}),timeout=60))['thumb_1024_url'];open(p,'wb').write(urllib.request.urlopen(u,timeout=90).read())
        except Exception as e: print('failed',type(e).__name__);continue
        used.append(j);C[i['id']]=dict(by=(i.get('creator') or {}).get('username'),year=int(Y[j]),license='CC BY-SA 4.0',url='https://www.mapillary.com/app/?pKey='+i['id']);out.append((p,f'{q[0]}  {Y[j]}  {d[j]:.0f} m, {dh[j]:.0f} deg off'))
json.dump(C,open(cf,'w'),indent=1);W=560;k=len(out);S=Image.new('RGB',(W*3,420*-(-k//3)));D=ImageDraw.Draw(S);h=0
for k,(p,t) in enumerate(out): im=Image.open(p).convert('RGB');im=im.resize((W,int(im.height*W/im.width)));im=im.crop((0,max(0,(im.height-420)//2),W,max(0,(im.height-420)//2)+420));S.paste(im,(k%3*W,k//3*420));D.rectangle((k%3*W,k//3*420,k%3*W+300,k//3*420+14),fill=(0,0,0));D.text((k%3*W+4,k//3*420+1),t,fill=(255,255,0))
S.save(f'data/mapillary/{sys.argv[1]}.jpg',quality=82);print(len(out),'photos')
