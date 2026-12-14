"""Straightened aerial strips along a street, brightened, with a metre scale: for reading curb and lane lines by eye. prof.py out.jpg wayid[:from:to] ..."""
from common import *
import sys;sys.path.insert(0,'scripts')
import ground as GR
from PIL import Image,ImageDraw
from shapely.geometry import LineString
def strip(wid,a=0,b=None,h=13.,k=16):
    w=next(w for w in ways() if w['id']==wid);l=LineString(w['g']);b=b or l.length;s=np.arange(a,b,1/k);t=np.arange(h,-h,-1/k);p=np.array([l.interpolate(q).coords[0] for q in s]);q=np.array([l.interpolate(min(q+1.5,l.length)).coords[0] for q in s])-np.array([l.interpolate(max(q-1.5,0)).coords[0] for q in s]);q/=np.linalg.norm(q,axis=1)[:,None];n=np.column_stack([-q[:,1],q[:,0]]);P=p[None]+n[None]*t[:,None,None];m=merc(P.reshape(-1,2));M=GR.M;im=GR.ort[np.clip(((M['y1']-m[:,1])/M['px']).astype(int),0,GR.ort.shape[0]-1),np.clip(((m[:,0]-M['x0'])/M['px']).astype(int),0,GR.ort.shape[1]-1)].reshape(len(t),len(s),3)[...,:3].astype(float)
    loc=np.clip(im.mean((0,2)),20,255)[None,:,None];im=np.clip(im/loc*110,0,255);return w,a,im.astype('uint8'),h,k
if __name__=='__main__':
    R=[]
    for q in sys.argv[2:]:
        z=[float(v) for v in q.split(':')];w,a,im,h,k=strip(int(z[0]),*(z[1:] or [0,None]));im=im[:,:1800];I=Image.fromarray(np.pad(im,((0,0),(0,1800-im.shape[1]),(0,0))));d=ImageDraw.Draw(I)
        for m in range(-12,13,2): y=(h-m)*k;d.line((0,y,1800 if m==0 else 14,y),fill=(255,255,0));d.text((16,y-6),str(m),(255,255,0))
        for m in range(0,113,10): d.text((m*k,4),f'{a+m:.0f} m',(0,255,255))
        d.text((300,20),f"{w['name']} {w['id']} lanes {w['tags'].get('lanes')} {'one way' if w['tags'].get('oneway')=='yes' else ''}",(0,255,0));R.append(I)
    S=Image.new('RGB',(1800,sum(i.size[1] for i in R)));y=0
    for i in R: S.paste(i,(0,y));y+=i.size[1]
    S.save(sys.argv[1],quality=85);print(S.size)
