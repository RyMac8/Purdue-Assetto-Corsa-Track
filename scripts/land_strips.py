"""the 0.15 m photo unrolled along every main road: rows = 0.25 m along, columns = 0.1 m across (-20 .. 20 m, left to right) -> data/expand/land/strips/<road>.npy; needs get_photo.py near"""
from land import *
import pickle
SO=f"{D}/strips";DS,DO,HALF=.25,.1,20.
def one(a):
    k,P,N,s=a;q=np.arange(0,s[-1],DS);c=np.column_stack([np.interp(q,s,P[:,i]) for i in(0,1)]);n=np.column_stack([np.interp(q,s,N[:,i]) for i in(0,1)]);n/=np.linalg.norm(n,axis=1)[:,None];o=np.arange(-HALF+DO/2,HALF,DO);out=np.zeros((len(q),len(o),3),'u1')
    for i in range(0,len(q),1600):
        p=(c[i:i+1600,None]+n[i:i+1600,None]*o[None,:,None]).reshape(-1,2);b=p.min(0)//300,p.max(0)//300;v=np.zeros((len(p),3),'f4');sq=np.floor(p/300.).astype(int)
        for u in np.unique(sq,axis=0):
            f=f'{PH}/near_{u[0]}_{u[1]}.jpg'
            if not os.path.exists(f): continue
            m=(sq==u).all(1);bx=json.load(open(f+'.json'))['b'];im=np.asarray(Image.open(f).convert('RGB'));h,w=im.shape[:2];z=merc(p[m]);y,x=(bx[3]-z[:,1])/(bx[3]-bx[1])*h-.5,(z[:,0]-bx[0])/(bx[2]-bx[0])*w-.5;v[m]=np.column_stack([MC(im[...,e],[y,x],order=1,mode='constant',output='f4') for e in range(3)])
        out[i:i+1600]=v.reshape(-1,len(o),3).round().astype('u1')
    np.save(f'{SO}/{k}.npy',out);return k,len(q),float((out.sum(2)==0).mean())
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as PP
    os.makedirs(SO,exist_ok=True);R=pickle.load(open(f'{D}/roads_a.pkl','rb'))['main']
    with PP(4) as ex:
        for k,n,z in ex.map(one,[(k,r['P'],r['n'],r['s']) for k,r in enumerate(R)]): print(k,R[k]['name'],n*DS,'m, empty %.3f'%z)
