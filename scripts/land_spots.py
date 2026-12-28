"""camera spots on the countryside roads for eye.py: land_spots.py "name part:share[:metres right[:turn[:up[:pitch]]]]" ...   name part as in roads.pkl, share 0..1 along the road"""
import sys;sys.path.insert(0,'scripts')
from land import *
import pickle
R=pickle.load(open(f'{D}/roads.pkl','rb'));o=[]
for a in sys.argv[1:]:
    f=a.split(':');L=sorted([r for r in R['main'] if f[0].lower() in r['name'].lower()],key=lambda r:-r['s'][-1]);n=0
    if '#' in f[1]: f[1],n=f[1].split('#');n=int(n)
    r=L[n];i=int(float(f[1])*(len(r['P'])-1));off=float(f[2]) if len(f)>2 and f[2] else (1.8 if not r['one'] else 0.);tu=float(f[3]) if len(f)>3 and f[3] else 0.;p=r['P'][i];t=r['t'][i]*(-1 if abs(tu)>90 else 1);nn=np.array([t[1],-t[0]]);p=p+nn*off;h=np.degrees(np.arctan2(t[0],t[1]))+(tu if abs(tu)<=90 else np.sign(tu)*(abs(tu)-180));o.append(','.join(['%.1f'%p[0],'%.1f'%p[1],'%.1f'%h]+f[4:]))
print(' '.join(o))
