"""Step 3: measure street width and true centre from the 2023 aerial photo.
Samples the photo across each street every 2 m, takes the median (hides parked cars and tree shadows), finds both pavement edges.
Falls back to a class default when the result is weak. Writes data/widths.json and a check picture."""
from common import *
from PIL import Image
from shapely.geometry import LineString,Polygon
Image.MAX_IMAGE_PIXELS=None
M=json.load(open('data/ortho/strips/meta.json'));O=np.vstack([np.asarray(Image.open(f'data/ortho/strips/{i}.jpg')) for i in range(M['n'])]).astype('float32')
def px(p):
    m=merc(p);c=((m[:,0]-M['x0'])/M['px']).astype(int);r=((M['y1']-m[:,1])/M['px']).astype(int)
    return O[np.clip(r,0,O.shape[0]-1),np.clip(c,0,O.shape[1]-1)]
t=np.arange(-12,12.01,.15);area=Polygon(BND).buffer(40);out={};log=[];pic=[]
for w in ways():
    l=LineString(w['g'])
    if w['tags'].get('bridge')=='yes' or not l.intersects(area) or l.length<45: continue
    d=np.arange(14,l.length-14,2.)                    # stay clear of intersections
    if len(d)<8: continue
    a=np.array([l.interpolate(q).coords[0] for q in d]);b=np.array([l.interpolate(q+.5).coords[0] for q in d]);f=b-a;f/=np.linalg.norm(f,axis=1)[:,None];n=np.column_stack([-f[:,1],f[:,0]])
    q=(a[:,None]+n[:,None]*t[None,:,None]).reshape(-1,2);c=px(q).reshape(len(d),len(t),3)
    prof=np.median(c,0);ref=np.median(prof[abs(t)<1.5],0)
    br=prof.mean(1);ch=prof[:,0]-prof[:,2]           # brightness; red minus blue (dry grass is tan, asphalt is grey)
    s=np.abs(br-ref.mean())*.6+np.abs(ch-(ref[0]-ref[2]))*1.6
    s=np.convolve(np.pad(s,2,'edge'),np.ones(5)/5,'valid');g=np.gradient(s,t)
    def side(sg):
        m=(t*sg>2.)&(t*sg<9.5);i=np.where(m)[0];v=g[i]*sg;j=[q for q in range(1,len(v)-1) if v[q]>=v[q-1] and v[q]>=v[q+1] and v[q]>max(.45*v.max(),6)]
        if sg<0: j=j[::-1]                           # nearest strong edge is the curb; farther ones are sidewalks
        k=i[j[0]] if j else i[np.argmax(v)];return t[k],v[list(i).index(k)]
    L,gl=side(1);R_,gr=side(-1);wd=L-R_;two=w['tags'].get('oneway')!='yes'
    good=min(gl,gr)>6 and (5.5<=wd<=14 if two else 3.8<=wd<=15) and abs(L+R_)/2<3
    log.append((w['name'],w['id'],round(l.length),round(wd,1),round((L+R_)/2,1),round(float(min(gl,gr)),1),good))
    if good: out[w['id']]=dict(w=round(float(wd),2),off=round(float((L+R_)/2),2))
    if w['name'] in('Dehart Street','Vine Street','North Salisbury Street','Brown Street','North River Road'):
        im=np.repeat(np.repeat(c[:110],4,0),4,1).astype('uint8').copy()
        for e in(L,R_): k=int((e-t[0])/.15*4);im[:,max(k-1,0):k+1]=(255,0,0) if good else (0,0,255)
        pic.append(im)
out.update({5331058:dict(w=11.5,off=-.7)})         # set by eye: upper Vine, sidewalks confuse the edge finder
json.dump(out,open('data/widths.json','w'))
for r in sorted(log): print(*r)
print('measured',len(out),'of',len(log))
P2=[p for p in pic if p.shape[0]>=300][:8];rows=[np.hstack([np.pad(p[:360],((0,360-min(360,p.shape[0])),(0,10),(0,0))) for p in P2[i:i+4]]) for i in(0,4) if len(P2)>i]
w_=max(r.shape[1] for r in rows);Image.fromarray(np.vstack([np.pad(r,((0,10),(0,w_-r.shape[1]),(0,0))) for r in rows])).resize((1800,int(1800*sum(r.shape[0]+10 for r in rows)/w_))).save('data/widths_check.png')
