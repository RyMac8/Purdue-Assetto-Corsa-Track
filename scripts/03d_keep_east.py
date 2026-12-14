"""Step 3d, only when the map is enlarged: streets and paving of the part that was already finished keep their measured values exactly; new streets use the new ones.
03d_keep_east.py <folder with the earlier curbs.json, widths.json, pave.npz and their X0>"""
import sys;sys.path.insert(0,'scripts')
from common import *
from shapely.geometry import Polygon,LineString
from shapely import contains_xy
D=sys.argv[1];x0=float(sys.argv[2]) if len(sys.argv)>2 else -1590.;O=Polygon(BND0).buffer(0).union(Polygon(CAMPUS)).buffer(6,join_style='mitre').buffer(-6,join_style='mitre')
for f in('curbs.json','widths.json'):
    a=json.load(open(f'{D}/{f}'));b=json.load(open(f'data/{f}'));k=0
    for w in ways():
        i=str(w['id'])
        if i in a and LineString(w['g']).within(O.buffer(12)): b[i]=a[i];k+=1
    json.dump(b,open(f'data/{f}','w'));print(f,'kept',k,'of',len(b))
o=np.load(f'{D}/pave.npz');n=np.load('data/pave.npz');p=n['p'].copy();c=int((x0-X0)/.5);s=p[:,c:c+o['p'].shape[1]];xx,yy=np.meshgrid(x0+.25+np.arange(s.shape[1])*.5,Y0+.25+np.arange(s.shape[0])*.5);m=contains_xy(O.buffer(60),xx.ravel(),yy.ravel()).reshape(xx.shape);s[m]=o['p'][m];np.savez_compressed('data/pave.npz',p=p,road=n['road']);print('paving kept on',int(m.sum()/4),'m2')
