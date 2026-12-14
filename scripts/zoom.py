"""Enlarged straightened photo strips with a metre scale: zoom.py out.jpg id[:from-to] ... (cyan = current edges, yellow numbers = metres left/right of the map line)"""
import sys;sys.path.insert(0,'scripts')
from common import *
import importlib
from PIL import Image,ImageDraw
from shapely.geometry import LineString
CB=importlib.import_module('03b_curbs');W={w['id']:w for w in ways()};C=json.load(open('data/curbs.json'));K=8;H=13;rows=[]
for a in sys.argv[2:]:
    i,_,rg=a.partition(':');i=int(i);l=LineString(W[i]['g']);s0,s1=(map(float,rg.split('-')) if rg else (0,l.length))
    for b in np.arange(s0,min(s1,l.length)-4,188):
        e=min(b+188,s1,l.length);n=int((e-b)*K);s=b+(np.arange(n)+.5)/K;off=H-(np.arange(2*H*K)+.5)/K;f=lambda o:np.array([l.interpolate(np.clip(q+o,0,l.length)).coords[0] for q in s]);p=f(0);t=f(1.5)-f(-1.5);t/=np.maximum(np.linalg.norm(t,axis=1),1e-6)[:,None];nn=np.column_stack([-t[:,1],t[:,0]]);c=CB.px((p[None]+nn[None]*off[:,None,None]).reshape(-1,2)).reshape(len(off),n,3).astype(float);c=255*np.clip(c*1.25/255,0,1)**.75;im=Image.fromarray(c.astype('u1'));d=ImageDraw.Draw(im)
        E=np.array(C[str(i)])
        for j in(1,2): d.line([(k,(H-np.interp(s[k],E[:,0],E[:,j]))*K) for k in range(0,n,6)],fill=(0,255,255))
        for m in np.arange(np.ceil(b/10)*10,e,10):
            x=(m-b)*K;d.line((x,0,x,6),fill=(255,255,0));d.text((x+2,0),'%d'%m,fill=(255,255,0))
            for o in range(-12,13,2): d.line((x-2,(H-o)*K,x+2,(H-o)*K),fill=(255,60,60) if o else (255,255,0))
            if round(m)%40==0:
                for o in range(-12,13,4): d.text((x+4,(H-o)*K-5),'%+d'%o,fill=(255,255,0))
        d.text((60,2*H*K-12),'%s %d %s'%(W[i]['name'],i,'oneway' if W[i]['tags'].get('oneway')=='yes' else ''),fill=(0,255,0));rows.append(im)
Rw=[[]]
for r in rows:
    if Rw[-1] and sum(q.width+8 for q in Rw[-1])+r.width>1510: Rw.append([])
    Rw[-1].append(r)
S=Image.new('RGB',(1510,len(Rw)*(2*H*K+6)));y=0
for q in Rw:
    x=0
    for r in q: S.paste(r,(x,y));x+=r.width+8
    y+=2*H*K+6
S.save(sys.argv[1],quality=88);print(S.size)
