"""Picture of the pit entry: road (grey), grass islands (green), walls (blue), other solids at car height (dark blue),
racing line (red), pit lane spline (cyan), trees and posts (brown). pitmap.py <out.png> [cx cy R]"""
import sys,os,json,pickle,struct;sys.path.insert(0,'scripts')
from common import *
import kn5,pitlane as PL
from shapely.geometry import box,Polygon
from PIL import Image,ImageDraw
out=sys.argv[1];c0=PL.at(14,-4);cx,cy,R=(float(v) for v in sys.argv[2:5]) if len(sys.argv)>4 else (c0[0],c0[1],32.)
D=os.environ.get('PITMAP_D','build/final/west_lafayette');W=1000;S=W/(2*R);T=lambda cc:[((x-cx+R)*S,(cy+R-y)*S) for x,y in cc];bx=box(cx-R-5,cy-R-5,cx+R+5,cy+R+5)
road=pickle.load(open('data/shapes.pkl','rb'))['road'];Z=json.load(open('data/lapcut.json'))
im=Image.new('RGB',(W,W),(60,120,60));d=ImageDraw.Draw(im)
# the physics ground as built: ROAD grey, KERB red/white, GRASS green, PAVED light
col={'1ROAD':(150,150,150),'1KERB':(200,90,90),'1GRASS':(70,150,70),'1PAVED':(190,190,170)};SOL=[]
for f in('west_lafayette.kn5','lap.kn5','buildings.kn5'):
    k=kn5.read(f'{D}/{f}')
    for nd in k['nodes']:
        if nd['cls']!=2 or not nd['name'][:1].isdigit(): continue
        V=np.frombuffer(k['raw'],'<f4',nd['nv']*11,nd['v']).reshape(-1,11)[:,:3];I=np.frombuffer(k['raw'],'<u2',nd['ni'],nd['i']).reshape(-1,3)
        tri=np.column_stack([V[:,0],-V[:,2],V[:,1]])[I];c=tri[:,:,:2].mean(1);m=(np.abs(c[:,0]-cx)<R+5)&(np.abs(c[:,1]-cy)<R+5)
        kind=nd['name'].split('_')[0]
        for t in tri[m]:
            if kind in col: d.polygon(T(t[:,:2]),fill=col[kind])
            else: SOL.append((t,nd['name']))
ground=None
for t,nm in SOL:
    z=t[:,2]
    if z.max()-z.min()>.3 or 'WALL' in nm: d.polygon(T(t[:,:2]),outline=(20,30,170),fill=(20,30,170))
for l in json.load(open('data/closures.json')): d.line(T(l),fill=(60,110,255),width=2)
def spl(f):
    b=open(f,'rb').read();n=struct.unpack_from('<i',b,4)[0];p=np.frombuffer(b,np.dtype([('p','<f4',3),('l','<f4'),('i','<i4')]),n,16)['p'];return np.column_stack([p[:,0],-p[:,2]])
d.line(T(spl(f'{D}/lap/ai/fast_lane.ai')),fill=(255,40,40),width=3);d.line(T(spl(f'{D}/lap/ai/pit_lane.ai')),fill=(0,230,255),width=3)
for x,y,_,r in list(pickle.load(open('data/trunks.pkl','rb')))+list(pickle.load(open('data/posts.pkl','rb'))):
    if abs(x-cx)<R and abs(y-cy)<R: a=T([(x,y)])[0];rr=max(3,r*S);d.ellipse((a[0]-rr,a[1]-rr,a[0]+rr,a[1]+rr),outline=(120,70,20),width=3)
for t in range(-10,60,5):
    a=T([PL.at(t,8)])[0];d.text(a,'t%d'%t,fill=(255,255,0))
if 'PITMAP_D' not in os.environ and os.path.exists('data/apex.json'):
    for q in json.load(open('data/apex.json')):
        a=T([(q['x'],q['y'])])[0];r_=max(4,.25*S);d.ellipse([a[0]-r_,a[1]-r_,a[0]+r_,a[1]+r_],fill=(255,120,0),outline=(255,255,255),width=2)
d.text((8,8),os.environ.get('PITMAP_T','pit entry')+': grey road, green grass, pink kerb, blue walls and solids, red racing line, cyan pit lane, brown trees/posts, orange apex cone',fill=(255,255,255))
im.save(out);print(out)
