"""Fit the free points of a roof (ridge ends, hips) to the 2018 scan: roof_fit.py <id> <json>, json = {"fixed":{name:[e,n,h]}, "free":{name:[e,n,h] first guess}, "tris":[[a,b,c],...]}  heights above the reference ground. Prints the fitted points and how far the scan is from the roof."""
from rb import *
from scipy.optimize import minimize
id,q=int(sys.argv[1]),json.loads(sys.argv[2] if sys.argv[2][0]=='{' else open(sys.argv[2]).read());t,g=osm()[id];y0=jload(f'{DB}/{id}/facts.json')['ground']['reference'];x,y,h=scan(canopy(),g,.4);h=h-y0;P=np.c_[x,y];fr=list(q['free'])
def surf_(pts):
    z=np.full(len(P),np.nan)
    for a,b,c in q['tris']:
        A,B,C=[np.array(pts[k],float) for k in(a,b,c)];M=np.c_[(B-A)[:2],(C-A)[:2]]
        if abs(np.linalg.det(M))<1e-6: continue
        w=np.linalg.solve(M,(P-A[:2]).T).T;k=(w>=-1e-6).all(1)&(w.sum(1)<=1+1e-6);z[k]=(A[2]+w@np.array([B[2]-A[2],C[2]-A[2]]))[k]
    return z
def pts(v): return {**q['fixed'],**{n:v[3*i:3*i+3] for i,n in enumerate(fr)}}
def cost(v): z=surf_(pts(v));k=np.isfinite(z);return np.minimum(np.abs(z-h)[k],.6).sum()+.6*(~k).sum()
v=np.array([q['free'][n] for n in fr],float).ravel()
for _ in range(4): v=minimize(cost,v+np.random.default_rng(_).normal(0,.15,len(v)),method='Nelder-Mead',options=dict(maxiter=6000,xatol=.002,fatol=.01)).x
z=surf_(pts(v));d=(h-z)[np.isfinite(z)];print({n:np.round(v[3*i:3*i+3],2).tolist() for i,n in enumerate(fr)});print('scan minus roof: median %.2f, half within %.2f, 90%% within %.2f m, cells %d'%(np.median(d),np.median(np.abs(d)),np.quantile(np.abs(d),.9),len(d)))
