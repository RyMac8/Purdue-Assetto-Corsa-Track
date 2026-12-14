"""Straight-down pictures of the built track next to the real photo: top.py out.jpg east,north,half ..."""
import sys;sys.path.insert(0,'scripts')
from gl import *
import ground as GR
d='build/west_lafayette';fs=[f'{d}/{f}' for f in('west_lafayette.kn5','streets.kn5','houses.kn5','buildings.kn5','props.kn5') if os.path.exists(f'{d}/{f}') and f.split('.')[0] not in os.environ.get('SKIP','').split(',')]
s=Scene(fs);o=[]
for a in sys.argv[2:]:
    e,n,h=map(float,a.split(','));im=s.shot([e,400,-n+.01],[e,10,-n],W=700,H=700,fov=2*np.degrees(np.arctan(h/388)),size=h*1.5,ss=2);p,_,_=GR.photo(e-h,n-h,700,2*h);q=Image.new('RGB',(1404,700));q.paste(im,(0,0));q.paste(Image.fromarray(np.clip(p*1.2,0,255).astype('u1')),(704,0));o.append(q)
S=Image.new('RGB',(1404,704*len(o)))
for i,q in enumerate(o): S.paste(q,(0,704*i))
S.save(sys.argv[1],quality=88)
