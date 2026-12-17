"""Pictures of the racing line's bad spots, as found by 05q_ai.py (BADS=... json).
aimap.py <before.json> <whole.png> [<after.json> <zooms.png>]
whole.png: the whole lap, the line of before.json, every bad spot marked by kind.
zooms.png: one panel per place that was bad before: left the line before (red), right after (green), with walls and solids at car height."""
import sys,json,pickle,math;sys.path.insert(0,'scripts')
from common import *
import kn5
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw
COL={'car within 1 m of a wall':(255,60,60),'game lookup finds the wrong part of the lap':(255,0,255),'runs into a wall':(255,140,0),'opposite carriageway':(0,255,255),
     'crosses itself':(255,255,0),'turn over 120 deg':(255,255,255),'radius under 10 m':(255,200,120),'goes backwards':(200,120,255),'off ROAD/KERB':(120,60,0),'step':(180,180,180),'too fast for the bend':(255,120,180)}
B=json.load(open(sys.argv[1]));QB=np.array(B['points'])
road=pickle.load(open('data/shapes.pkl','rb'))['road'];Z=json.load(open('data/lapcut.json'));road=unary_union([road]+[Polygon(q) for q in Z['medians']+Z['state']])
WL=json.load(open('data/closures.json'))
def ground(d,T,bx,grass=(60,120,60)):
    g=road.intersection(bx)
    for p in getattr(g,'geoms',[g]):
        if p.geom_type!='Polygon': continue
        d.polygon(T(p.exterior.coords),fill=(150,150,150))
        for r in p.interiors: d.polygon(T(r.coords),fill=grass)
def legend(d,x,y,kinds,counts):
    for k in kinds:
        d.rectangle((x,y,x+14,y+14),fill=COL.get(k,(255,255,255)));d.text((x+20,y+1),'%s: %d points'%(k,counts[k]),fill=(255,255,255));y+=20
    return y
kinds=sorted({s['kind'] for s in B['spots']});cnt={k:len({s['i'] for s in B['spots'] if s['kind']==k}) for k in kinds}
# ---- whole lap
x0,y0,x1,y1=LineString(QB).buffer(60).bounds;sc=2400/max(x1-x0,y1-y0);W,H=int((x1-x0)*sc),int((y1-y0)*sc);T=lambda cs:[((x-x0)*sc,(y1-y)*sc) for x,y in cs]
im=Image.new('RGB',(W,H),(60,120,60));d=ImageDraw.Draw(im);ground(d,T,box(x0,y0,x1,y1))
for l in WL: d.line(T(l),fill=(40,80,220),width=3)
d.line(T(list(map(tuple,QB))+[tuple(QB[0])]),fill=(250,250,250),width=3)
for s in B['spots']:
    a=T([(s['x'],s['y'])])[0];r=7;d.ellipse((a[0]-r,a[1]-r,a[0]+r,a[1]+r),outline=COL.get(s['kind'],(255,255,255)),width=3)
# places: spots closer than 60 m together
P=np.array([(s['x'],s['y']) for s in B['spots']]);places=[]
if len(P):
    idx=np.array([s['i'] for s in B['spots']]);o=np.argsort(idx);groups=[[o[0]]]        # along the lap: a new place after a 45 m gap or 100 m of length
    for a in o[1:]:
        if idx[a]-idx[groups[-1][-1]]>30 or idx[a]-idx[groups[-1][0]]>66: groups.append([a])
        else: groups[-1].append(a)
    for g_ in groups:
        q=P[g_];places.append(dict(c=(q.min(0)+q.max(0))/2,R=max(30.,np.ptp(q,axis=0).max()/2+18),kinds=sorted({B['spots'][i]['kind'] for i in g_})))
    places.sort(key=lambda p:int(np.argmin(np.hypot(*(QB-p['c']).T))))
    for k,p in enumerate(places):
        a=T([tuple(p['c'])])[0];d.text((a[0]+12,a[1]-6),'%d'%(k+1),fill=(255,255,0))
y=legend(d,20,40,kinds,cnt)
d.text((20,14),'Racing line as installed (%s): white. Every bad spot circled by kind; yellow numbers = zoomed places. Blue = lap barriers.'%B['file'].split('west_lafayette/')[-1],fill=(255,255,255))
im.save(sys.argv[2]);print('whole lap picture:',sys.argv[2],'| places',len(places))
if len(sys.argv)<5 or not places: sys.exit()
A=json.load(open(sys.argv[3]));QA=np.array(A['points'])
# solids at car height near the lap, for the zooms
SOL=[]
for f in('west_lafayette.kn5','buildings.kn5','lap.kn5'):
    k=kn5.read('build/final/west_lafayette/'+f)
    for nd in k['nodes']:
        if nd['cls']!=2 or not nd['name'][:1].isdigit() or nd['name'].split('_')[0] in('1ROAD','1KERB','1GRASS','1PAVED'): continue
        V=np.frombuffer(k['raw'],'<f4',nd['nv']*11,nd['v']).reshape(-1,11)[:,:3];I=np.frombuffer(k['raw'],'<u2',nd['ni'],nd['i']).reshape(-1,3);SOL.append(np.column_stack([V[:,0],-V[:,2],V[:,1]])[I])
SOL=np.vstack(SOL);SC=SOL[:,:,:2].mean(1)
import struct
def heights(fn):
    b=open(fn,'rb').read();n=struct.unpack_from('<i',b,4)[0];return np.frombuffer(b,np.dtype([('p','<f4',3),('l','<f4'),('i','<i4')]),n,16)['p'][:,1].astype(float)
YB=heights(B['file']);YA=heights(A['file'])
PW=400;per=3;cols=2*per;rows=(len(places)+per-1)//per;sheet=Image.new('RGB',(PW*cols+(per-1)*12,(PW+26)*rows+30),(30,30,30));ds=ImageDraw.Draw(sheet)
ds.text((10,8),'Each place that was bad: left = installed line before (red, bad points circled), right = rebuilt line (green, any remaining bad points circled). Blue = barriers, dark blue = other solids at car height.',fill=(255,255,255))
for r_,p in enumerate(places):
    cx,cy=p['c'];R=p['R']
    for c_,(Q,Y,S,lc,title) in enumerate(((QB,YB,B['spots'],(255,50,50),'before'),(QA,YA,A['spots'],(40,230,40),'after'))):
        im=Image.new('RGB',(PW,PW),(60,120,60));d=ImageDraw.Draw(im);s=PW/(2*R);T=lambda cs:[((x-cx+R)*s,(cy+R-y)*s) for x,y in cs]
        ground(d,T,box(cx-R,cy-R,cx+R,cy+R))
        near=np.where((np.abs(SC[:,0]-cx)<R+3)&(np.abs(SC[:,1]-cy)<R+3))[0];tq=cKDTree(Q)
        for t in near:
            j=tq.query(SC[t])[1]
            if SOL[t,:,2].max()>Y[j]-.3 and SOL[t,:,2].min()<Y[j]+1.6: d.polygon(T(SOL[t,:,:2]),outline=(20,30,140),fill=(20,30,140))
        for l in WL: d.line(T(l),fill=(60,110,255),width=max(2,int(.6*s)))
        inb=np.where((np.abs(Q[:,0]-cx)<R*1.2)&(np.abs(Q[:,1]-cy)<R*1.2))[0]
        if len(inb):
            for run in np.split(inb,np.where(np.diff(inb)>1)[0]+1):
                if len(run)>1: d.line(T(Q[run]),fill=lc,width=3)
        # a car-sized box every 6 m along the line, to show the room
        for i in inb[::4]:
            f_=Q[(i+1)%len(Q)]-Q[i];f_/=np.linalg.norm(f_);rt=np.array([f_[1],-f_[0]]);c0=Q[i]
            d.polygon(T([c0+f_*2.3+rt,c0+f_*2.3-rt,c0-f_*2.3-rt,c0-f_*2.3+rt]),outline=(230,230,230))
        nb=0
        for sp in S:
            if abs(sp['x']-cx)<R and abs(sp['y']-cy)<R:
                a=T([(sp['x'],sp['y'])])[0];d.ellipse((a[0]-6,a[1]-6,a[0]+6,a[1]+6),outline=COL.get(sp['kind'],(255,255,255)),width=2);nb+=1
        d.rectangle((0,0,PW-1,PW-1),outline=(0,0,0));d.text((6,PW-16),'%d m across'%round(2*R),fill=(255,255,255))
        X_=(r_%per)*(2*PW+12)+c_*PW;Y_=30+(r_//per)*(PW+26);sheet.paste(im,(X_,Y_))
        ds.text((X_+4,Y_+PW+4),'%d %s: %s'%(r_+1,title,('%d bad: '%nb+', '.join(k_.replace('game lookup finds the wrong part of the lap','wrong-pass lookup').replace('car within 1 m of a wall','car under 1 m from a wall') for k_ in p['kinds'])) if nb else 'no bad points'),fill=lc)
sheet.save(sys.argv[4]);print('zoom picture:',sys.argv[4],sheet.size)
