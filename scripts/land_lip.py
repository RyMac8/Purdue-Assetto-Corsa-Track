"""Last touch on the packed bigger map: where a main road leaves the old town, the old road flattens out over its last metres. Here both sides of such a join are blended into one even curve (free roam copy of the town and the new land; the lap's own files are not opened).
land_lip.py <folder with town and bypass .kn5>"""
import sys;sys.path.insert(0,'scripts')
from land import *
import pickle,kn5,land_check as LC,land_over as OV
from scipy.spatial import cKDTree
from scipy.interpolate import RegularGridInterpolator as RG
JOINS=((33,9.),);CAP=.07;CAP2=.25                                                                 # main road number, metres blended on each side; never more than 7 cm
def main(O):
    R=pickle.load(open(f'{D}/roads.pkl','rb'));T=[g for f in('town','bypass') for g in LC.tris([f'{O}/{f}.kn5'])[0] if 'deck' not in g[1]];A=np.vstack([t for t,_ in T]);J=[]
    for k,L in JOINS:
        r=R['main'][k];i=np.where(~contains_xy(R['have'],*r['P'].T))[0];s0=r['s'][i[0]] if i[0]>0 else r['s'][i[-1]]
        s=np.arange(s0-L-4,s0+L+4.01,.25);P,n=[np.column_stack([np.interp(s,r['s'],r[q][:,c]) for c in(0,1)]) for q in('P','n')];h=np.interp(s,r['s'],r['h']);u=np.linspace(-.96,.96,17);Z=np.array([LC.drop(A,P+n*(h*v)[:,None])[0] for v in u]);a,b=np.searchsorted(s,[s0-L,s0+L]);x=(s[a:b+1]-s[a])/(s[b]-s[a]);l=s[b]-s[a];E=np.zeros_like(Z)
        for j,z in enumerate(Z):
            m0=np.polyfit(s[a-12:a+1],z[a-12:a+1],1)[0]*l;m1=np.polyfit(s[b:b+13],z[b:b+13],1)[0]*l;E[j,a:b+1]=(2*x**3-3*x**2+1)*z[a]+(x**3-2*x**2+x)*m0+(3*x**2-2*x**3)*z[b]+(x**3-x**2)*m1-z[a:b+1]
        E=GF(E,(1.,0),mode='nearest').clip(-CAP,CAP);print('   join of',r['name'],'at',r['P'][i[0]].round(),'moves by at most %.1f cm'%(100*abs(E).max()));J.append((r,s,RG((u,s),E,bounds_error=False,fill_value=0.)))
    HP=json.load(open(f'{D}/hand.json')) if os.path.exists(f'{D}/hand.json') else {};caps=[]                    # a new bridge that starts on the last metres of the old road: the old surface and its end curb go just under the deck
    for k in HP.get('oldend',{}): r=R['main'][int(k)];a=r['deck'][0][0];caps.append((r,OV.strip({**r,'deck':[(a,a+4)]},.6),r['P'][a+2]))
    json.dump([[float(np.interp(s.mean(),r['s'],r['P'][:,q])) for q in(0,1)] for r,s,_ in J]+[[float(v) for v in c] for _,_,c in caps],open(f'{D}/lips.json','w'))
    json.dump([[float(v) for v in c] for _,_,c in caps],open(f'{D}/caps.json','w'))
    for f in('town','bypass'):
        k=kn5.read(f'{O}/{f}.kn5');raw=np.frombuffer(k['raw'],'u1').copy();ns=[q for q in k['nodes'] if q['cls']==2 and q['nv']];off=np.concatenate([q['v']+44*np.arange(q['nv']) for q in ns]);x,y,z=(raw[off[:,None]+np.arange(4*a,4*a+4)].copy().view('<f4').ravel() for a in(0,1,2));o=np.zeros(len(x));p=np.column_stack([x,-z]).astype(float)
        for r,s,F in J:
            c=np.array([np.interp(s.mean(),r['s'],r['P'][:,q]) for q in(0,1)]);m=np.where(np.hypot(*(p-c).T)<40)[0];_,i=cKDTree(r['P']).query(p[m]);v=p[m]-r['P'][i];ss=r['s'][i]+(v*r['t'][i]).sum(1);w=(v*r['n'][i]).sum(1)/r['h'][i];d=(abs(w)-1)*r['h'][i];o[m]=F(np.column_stack([np.clip(w,-.96,.96),ss]))*(1-np.clip(d/4.,0,1)**2*(3-2*np.clip(d/4.,0,1)))
        if f=='town':
            for r,g,_ in caps: m=np.where(contains_xy(g,p[:,0],p[:,1])&(abs(y-r['z'][r['deck'][0][0]])<1.))[0];d=np.clip(y[m]-(OV.zat(r,p[m])-.015),0,CAP2);o[m]=-d;print('   old end under the deck of',r['name'],'corners',len(m),'lowered by at most %.1f cm'%(100*d.max() if len(m) else 0),'still above the deck: %d'%((y[m]-d>OV.zat(r,p[m])+.002).sum()))
        new=(y+o).astype('<f4');raw[off[:,None]+np.arange(4,8)]=new.view('u1').reshape(-1,4);k=None;open(f'{O}/{f}.kn5','wb').write(raw.tobytes());print('  ',f,'corners moved',int((abs(o)>5e-4).sum()))
if __name__=='__main__': main(sys.argv[1])
