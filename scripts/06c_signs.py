"""Step 6c: positions of traffic signs and signals that Mapillary detected in its photos (CC BY-SA 4.0) -> data/mapillary/signs.json. The token is only read, never stored or shown."""
from common import *
import re,glob,urllib.request,urllib.parse,time
from collections import Counter
from shapely.geometry import Point
def token():
    for d in(os.path.expanduser('~/Desktop'),os.path.expanduser('~/OneDrive/Desktop')):
        for f in glob.glob(d+'/*apillary*.txt'):
            m=re.search(r'MLY\|\d+\|[0-9a-fA-F]+',open(f,encoding='utf8',errors='ignore').read())
            if m: return m.group(0)
    raise SystemExit('no Mapillary token file found on the Desktop')
T=token();la0,la1,lo0,lo1=json.load(open('data/area.json'))['latlon'] if os.path.exists('data/area.json') else (40.4170,40.4372,-86.9225,-86.8958);out=json.load(open('data/mapillary/signs.json')) if os.path.exists('data/mapillary/signs.json') else {};n=8
for i in range(n):
    for j in range(n):
        b=f'{lo0+(lo1-lo0)*i/n:.6f},{la0+(la1-la0)*j/n:.6f},{lo0+(lo1-lo0)*(i+1)/n:.6f},{la0+(la1-la0)*(j+1)/n:.6f}'
        for k in('trafficsigns','points'):
            u='https://graph.mapillary.com/map_features?'+urllib.parse.urlencode(dict(fields='id,object_value,object_type,geometry,aligned_direction,first_seen_at,last_seen_at',bbox=b,limit=2000))
            if k=='points': continue
            for a in range(4):
                try: r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'Authorization':'OAuth '+T}),timeout=60));break
                except Exception as e: r=None;err=type(e).__name__+' '+str(getattr(e,'code',''));time.sleep(2)
            if r is None: print('tile failed',i,j,err);continue
            for q in r.get('data',[]): x,y=q['geometry']['coordinates'];p=ll([(y,x)])[0];out[q['id']]=dict(v=q['object_value'],x=round(float(p[0]),2),y=round(float(p[1]),2),dir=q.get('aligned_direction'),seen=q.get('last_seen_at'))
json.dump(out,open('data/mapillary/signs.json','w'));print(len(out),'features')
for a,b in Counter(q['v'] for q in out.values()).most_common(90): print(b,a)
