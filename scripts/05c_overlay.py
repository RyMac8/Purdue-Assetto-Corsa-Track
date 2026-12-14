"""Draw the built road edge over the aerial photo. Usage: 05c_overlay.py e0 e1 n0 n1 out.png"""
from common import *
import sys;sys.path.insert(0,'scripts');import kn5
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
e0,e1,n0,n1=map(float,sys.argv[1:5]);S=min(1400/(e1-e0),1400/(n1-n0));W,H=int((e1-e0)*S),int((n1-n0)*S)
M=json.load(open('data/ortho/strips/meta.json'));O=np.vstack([np.asarray(Image.open(f'data/ortho/strips/{i}.jpg')) for i in range(M['n'])])
x,y=np.meshgrid(e0+(np.arange(W)+.5)/S,n1-(np.arange(H)+.5)/S);m=merc(np.column_stack([x.ravel(),y.ravel()]));im=Image.fromarray(O[np.clip(((M['y1']-m[:,1])/M['px']).astype(int),0,O.shape[0]-1),np.clip(((m[:,0]-M['x0'])/M['px']).astype(int),0,O.shape[1]-1)].reshape(H,W,3));d=ImageDraw.Draw(im)
k=kn5.read('build/west_lafayette/west_lafayette.kn5');raw=k['raw'];cnt={}
for n in k['nodes']:
    if n['cls']==2 and n['name'].startswith('1ROAD'):
        v=np.frombuffer(raw,'<f4',n['nv']*11,n['v']).reshape(-1,11)[:,:3];t=np.frombuffer(raw,'<u2',n['ni'],n['i']).reshape(-1,3).astype(int);b='bridge' in n['name']
        for q in t:
            for a,c in((0,1),(1,2),(2,0)):
                A,B=v[q[a]],v[q[c]];key=(b,*sorted([tuple(np.round(A[[0,2]],2)),tuple(np.round(B[[0,2]],2))]));cnt[key]=cnt.get(key,0)+1
for (b,A,B),c in cnt.items():
    if c==1: d.line([((A[0]-e0)*S,(n1+A[1])*S),((B[0]-e0)*S,(n1+B[1])*S)],fill=(0,220,255) if b else (255,40,40),width=3)
im.save(sys.argv[5])
