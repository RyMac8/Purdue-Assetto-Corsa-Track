"""Pictures from the ground: see.py out.jpg e,n,up,look_e,look_n,look_up ...  (metres; up = above the ground)"""
import sys;sys.path.insert(0,'scripts')
from gl import *
d='build/west_lafayette';fs=[f'{d}/{f}' for f in('west_lafayette.kn5','streets.kn5','houses.kn5','buildings.kn5','trees.kn5','props.kn5') if os.path.exists(f'{d}/{f}') and f.split('.')[0] not in os.environ.get('SKIP','').split(',')]
F='build/final/west_lafayette/west_lafayette.kn5';fs=[F]+[f'build/final/west_lafayette/{q}.kn5' for q in ['buildings']*os.path.exists('build/final/west_lafayette/buildings.kn5')+os.environ.get('LAYOUT','').split(',') if q] if os.environ.get('FINAL') else fs
s=Scene(fs);H=Surf(np.load('data/surface.npy'));o=[]
for a in sys.argv[2:]:
    e,n,u,e2,n2,u2=map(float,a.split(','));y=[float(np.nan_to_num(H(np.array([[p,q]]))[0],nan=10.)) for p,q in((e,n),(e2,n2))];o.append(s.shot([e,y[0]+u,-n],[e2,y[1]+u2,-n2],fov=float(os.environ.get('FOV',60))))
w,h=o[0].size;c=2 if len(o)>1 else 1;S=Image.new('RGB',(w*c,h*-(-len(o)//c)))
for i,m in enumerate(o): S.paste(m,(i%c*w,i//c*h))
S.resize((S.width*3//4,S.height*3//4),Image.LANCZOS).save(sys.argv[1],quality=88)
