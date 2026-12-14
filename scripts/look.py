"""Draw preview pictures. Usage: look.py <out.jpg> name[,name...]  (views below)"""
from gl import *
from scipy.spatial import cKDTree
VW=dict(vine_n=((40.4292,-86.9082),(40.4302,-86.9082)),vine_s=((40.4280,-86.9082),(40.4290,-86.9082)),dehart=((40.43267,-86.9049),(40.43266,-86.9038)),hill=((40.4322,-86.8994),(40.4326,-86.9008)),river=((40.4249,-86.90265),(40.4262,-86.9018)),state=((40.4223,-86.9056),(40.4219,-86.9040)),boat=((40.42255,-86.8984),(40.4232,-86.8978)),robinson=((40.4300,-86.9008),(40.4312,-86.9016)),round=((40.4196,-86.9058),(40.4186,-86.9063)),sals=((40.4262,-86.9056),(40.4275,-86.9056)),h131=((40.43275,-86.90395),(40.43250,-86.90410)),h453=((40.42920,-86.90808),(40.42917,-86.90845)),crew=((40.42262,-86.8983),(40.42300,-86.8979)),crew_s=((40.42245,-86.89805),(40.42300,-86.8980)),stateriver=((40.42245,-86.9046),(40.42205,-86.9030)),salis=((40.4296,-86.9056),(40.4306,-86.9056)))
def views(names,files=None,up=1.5,**k):
    d='build/west_lafayette';files=files or ([F]+[B for B in [F.replace('west_lafayette.kn5','buildings.kn5')] if os.path.exists(B)] if os.path.exists(F:='build/final/west_lafayette/west_lafayette.kn5') else [])or [f'{d}/{f}' for f in('west_lafayette.kn5','streets.kn5','houses.kn5','buildings.kn5','trees.kn5','props.kn5') if os.path.exists(f'{d}/{f}')]
    s=Scene(files);H=Surf(np.load('data/surface.npy'));o=[]
    for n in names:
        p=ll(VW[n]);y=H(p);o.append(s.shot([p[0,0],y[0]+up,-p[0,1]],[p[1,0],y[1]+up,-p[1,1]],**k));print(n,'meshes drawn, triangles:',s.stat)
    for i in s.info: print(i)
    return o
if __name__=='__main__':
    o=views(sys.argv[2].split(','));w,h=o[0].size;c=2 if len(o)>1 else 1;S=Image.new('RGB',(w*c,h*-(-len(o)//c)))
    for i,m in enumerate(o): S.paste(m,(i%c*w,i//c*h))
    S.resize((S.width*3//4,S.height*3//4),Image.LANCZOS).save(sys.argv[1],quality=88)
