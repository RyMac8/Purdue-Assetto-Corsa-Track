"""Where the yellow centre line is solid (no passing) or dashed, read from the unrolled 0.15 m photo -> dash.pkl {road: solid at every edge station}"""
from land import *
import pickle
from scipy.ndimage import median_filter as MF
E=pickle.load(open(f'{D}/edges.pkl','rb'));o={}
R=pickle.load(open(f'{D}/roads_a.pkl','rb'))['main']
for k in(1,2,3,5,10,15,27,32,33,37,42,46):
    e=E.get(k);L=(e or {}).get('L')
    if not L or 'a' not in L: print(k,'no line');continue
    A=np.load(f'{D}/strips/{k}.npy',mmap_mode='r');n=len(A);s=np.arange(n)*.25;y=np.interp(s,e['s'],L['y']);c=(y+20)/.1;a=np.asarray(A,'f4');Y=(a[...,0]+a[...,1])/2-a[...,2]
    def at_(o): x=np.clip(c+o/.1,0,a.shape[1]-1).round().astype(int);return Y[np.arange(n),x]
    m=np.max([GF1(at_(v),1.2) for v in np.arange(-.45,.46,.1)],0);bg=np.median([at_(v) for v in(-1.4,-1.1,1.1,1.4)],0);v=m-GF1(bg,8)
    w=int(36/.25);P=np.lib.stride_tricks.sliding_window_view(np.pad(v,(w//2,w-w//2-1),mode='edge'),w)[::4];hi=np.percentile(P,88,axis=1);lo=np.percentile(P,38,axis=1);q=lo/np.maximum(hi,4.)
    ph=np.exp(2j*np.pi*np.arange(w)*.25/12.19);z=P-P.mean(1,keepdims=True);rh=abs(z@ph)/np.maximum(np.linalg.norm(z,axis=1)*np.sqrt(w/2),1e-6)     # rhythm of 12.19 m = dashes
    seen=hi>7.;dash=(rh>.38)&(q<.62);sol=(q>.55)&(rh<.38);st=np.where(~seen,np.nan,np.where(dash,0.,np.where(sol,1.,np.nan)));t=s[::4];g=np.isfinite(st);f=np.interp(e['s'],t[g],MF(st[g],41,mode='nearest')) if g.any() else np.ones(len(e['s']));o[k]=f>.5
    print(k,R[k]['name'],R[k]['s'][-1].round(),'read %.0f%%'%(g.mean()*100),'dashed %.0f%%'%((~o[k]).mean()*100),'changes',int(abs(np.diff(o[k].astype(int))).sum()),'| rhythm in dashed %.2f, in solid %.2f'%(np.median(rh[dash]) if dash.any() else 0,np.median(rh[sol]) if sol.any() else 0))
pickle.dump(o,open(f'{D}/dash.pkl','wb'))
