"""Photo next to model, from the same spot and direction: compare.py <id> <out.jpg> <view>=<picture> [...]   (views from trace.json; pictures stay in a temporary folder, and so should <out.jpg> when they are from Google)
Third picture of each row: the two blended, to see at once what is shifted. OLD=1 shows the current game buildings instead of the new model; FULL=1 adds trees and props."""
from rb import *
from PIL import Image,ImageDraw
from gl import Scene
import gl
def camera(id,v):
    T=jload(f'{DB}/{id}/trace.json')['views'][v];c=np.array(jload(f'{DB}/{id}/trace_out.json')['views'][v]);return T,c
def files(id,old=False,full=False):
    if old and os.environ.get('OLDFILE'): return [os.environ['OLDFILE']]   # a whole merged track file, e.g. the installed one, for before pictures after the houses were rebuilt
    s=lambda f:f'build/skin/{f}' if os.path.exists(f'build/skin/{f}') else f'build/west_lafayette/{f}';L=[s('west_lafayette.kn5'),s('streets.kn5')]+([s('houses.kn5')] if old else [f'{DB}/{id}/out/one.kn5']);return L+([s('trees.kn5'),s('props.kn5')] if full else [])
def render(S,T,c,sun=(.35,.75,.55)):
    y,p,r=c[3:6];f=np.array([np.sin(y)*np.cos(p),np.sin(p),-np.cos(y)*np.cos(p)]);e=np.array([c[0],c[2],-c[1]]);im=S.shot(e,e+f*20,T['w'],T['h'],fov=float(np.degrees(2*np.arctan(T['w']/2/np.exp(c[6])))),sun=sun,size=60);return im.rotate(-np.degrees(r),resample=Image.BICUBIC)
if __name__=='__main__':
    id,out=int(sys.argv[1]),sys.argv[2];V=[a.split('=',1) for a in sys.argv[3:]];S=Scene(files(id,bool(os.environ.get('OLD')),bool(os.environ.get('FULL'))));R=[]
    for v,f in V:
        T,c=camera(id,v);m=render(S,T,c);p=Image.open(f).convert('RGB').resize(m.size);R.append([p,m,Image.blend(p,m,.5)])
    w,h=R[0][0].size;A=Image.new('RGB',(w*3,h*len(R)))
    for j,r in enumerate(R):
        for i,m in enumerate(r): A.paste(m,(i*w,j*h))
        ImageDraw.Draw(A).text((w+8,j*h+6),f'model, view {V[j][0]}',fill=(255,255,0))
    A.save(out,quality=88)
