"""Can the game race AI on the lap layout? Checks the AI files, the grid and pit boxes, and what the race setup reads.
05q_ai.py [track folder]
LINE=<file> checks another line file instead of lap/ai/fast_lane.ai (only the line checks); BADS=<file.json> saves every bad spot for a map.
Everything is read back from the files on disk: the line from the .ai file, walls, buildings and road from the physics meshes in the .kn5 files."""
from common import *
import sys,struct,json,configparser;sys.path.insert(0,'scripts')
import kn5
from shapely.geometry import LineString,Point
D=sys.argv[1] if len(sys.argv)>1 else 'build/final/west_lafayette';L=f'{D}/lap';bad=[];LINE=os.environ.get('LINE')
def ok(c,msg):
    print(('ok   ' if c else 'FAIL ')+msg)
    if not c: bad.append(msg)
def read(p):
    b=open(p,'rb').read();v,n,lt,sc=struct.unpack_from('<4i',b,0);o=16;a=np.frombuffer(b,np.dtype([('p','<f4',3),('l','<f4'),('i','<i4')]),n,o);o+=20*n
    ne=struct.unpack_from('<i',b,o)[0];o+=4;e=np.frombuffer(b,'<f4',ne*18,o).reshape(ne,18);o+=72*ne;g=struct.unpack_from('<i',b,o)[0];o+=4
    if g==1:
        o+=4*8;nx=struct.unpack_from('<i',b,o)[0];o+=4
        for _ in range(nx): nz=struct.unpack_from('<i',b,o)[0];o+=4;o+=nz*11*4
    return dict(v=v,n=n,a=a,ne=ne,e=e,grid=g,left=len(b)-o)
if LINE:
    f=read(LINE);P=f['a']['p'];FL=LINE;exec(open('scripts/aicheck.py',encoding='utf-8').read());print('LINE CHECK','OK' if not bad else 'FAILED: '+'; '.join(bad));sys.exit(1 if bad else 0)
FL=f'{L}/ai/fast_lane.ai'
files=sorted(os.path.relpath(os.path.join(r,f),L).replace('\\','/') for r,_,fs in os.walk(L) for f in fs)
ok(set(files)>={'ai/fast_lane.ai','ai/pit_lane.ai','data/ideal_line.ai','data/ai_hints.ini'},'AI files present: '+', '.join(f for f in files if 'ai' in f))
ok(not [f for f in files if f.startswith('ai/') and f not in('ai/fast_lane.ai','ai/pit_lane.ai')],'no other or partial lines in lap/ai: '+str([f for f in files if f.startswith('ai/')]))
ok(not os.path.exists(f'{D}/ai') or not os.listdir(f'{D}/ai'),'no line in the track folder outside the layouts')
ok(not os.listdir(f'{D}/freeroam/ai') if os.path.isdir(f'{D}/freeroam/ai') else True,'free roam has no AI line (as before)')
f=read(f'{L}/ai/fast_lane.ai');P=f['a']['p'];st=np.linalg.norm(np.roll(P,-1,0)-P,axis=1)
ok(f['v']==7 and f['ne']==f['n'] and f['left']==0 and f['grid']==1,'fast_lane.ai: version 7, %d points, extra data for every point, lookup grid, nothing left over'%f['n'])
ok(np.array_equal(f['a']['i'],np.arange(f['n'])) and np.all(np.diff(f['a']['l'])>0),'fast_lane.ai: points numbered in order, distance always growing')
ok(st.max()<2.5 and st[-1]<2.5,'one closed loop: steps %.2f to %.2f m, last point to first %.2f m'%(st.min(),st.max(),st[-1]))
xy=P[:,[0,2]];ok(LineString(np.vstack([xy,xy[:1]])).is_simple,'the line does not cross itself')
ok(open(f'{L}/ai/fast_lane.ai','rb').read()==open(f'{L}/data/ideal_line.ai','rb').read(),'ideal_line.ai is the same line as fast_lane.ai')
e=f['e'];ok(np.isfinite(e).all() and e[:,0].min()>5 and e[:,0].max()<70,'speeds %.0f to %.0f km/h'%(e[:,0].min()*3.6,e[:,0].max()*3.6))
p=read(f'{L}/ai/pit_lane.ai');pp=p['a']['p'];ps=np.linalg.norm(np.diff(pp,axis=0),axis=1)
ok(p['v']==7 and p['ne']==p['n'] and p['left']==0 and p['grid']==0,'pit_lane.ai: version 7, %d points, open (no lookup grid), %.0f m'%(p['n'],ps.sum()))
from scipy.spatial import cKDTree
T=cKDTree(P);d0,d1=T.query(pp[0])[0],T.query(pp[-1])[0];ok(d0<.5 and d1<.5,'pit lane starts and ends on the racing line (%.2f / %.2f m off)'%(d0,d1))
c=configparser.ConfigParser();c.read(f'{L}/data/ai_hints.ini');hs=[(float(c[s]['START']),float(c[s]['END']),float(c[s]['VALUE'])) for s in c.sections()]
ok(all(0<=a<=1 and 0<=b<=1 and .8<=v<=1.1 for a,b,v in hs),'ai_hints.ini: %d hints, %s'%(len(hs),[round(v,2) for *_,v in hs]))
k=kn5.read(f'{D}/lap.kn5');N={n['name']:n for n in k['nodes'] if n['name'].startswith('AC_')}
ns=sorted(x for x in N if x.startswith('AC_START_'));np_=sorted(x for x in N if x.startswith('AC_PIT_'))
ok(len(ns)>=10 and set(ns)=={f'AC_START_{i}' for i in range(len(ns))},'grid spots: %d, numbered from 0'%len(ns))
ok(len(np_)>=10 and set(np_)=={f'AC_PIT_{i}' for i in range(len(np_))},'pit boxes: %d, numbered from 0'%len(np_))
ok('AC_HOTLAP_START_0' in N,'hotlap start present')
ok(all(f'AC_TIME_{i}_{s}' in N for i in range(3) for s in 'LR'),'timing lines 0, 1, 2 present')
u=json.load(open(f'{D}/ui/lap/ui_track.json'));ok(int(u['pitboxes'])==len(np_),'ui_track.json pitboxes = %s = pit boxes in the layout'%u['pitboxes'])
q=[(N[x]['m'][12],-N[x]['m'][14]) for x in ns+np_];dd=[np.hypot(a[0]-b[0],a[1]-b[1]) for i,a in enumerate(q) for b in q[i+1:]];ok(min(dd)>5.,'every spawn point at least 5 m from the next: closest %.1f m'%min(dd))
W=[LineString(l) for l in json.load(open('data/closures.json'))];from shapely.ops import unary_union;WU=unary_union(W)
wd={x:WU.distance(Point(N[x]['m'][12],-N[x]['m'][14]))-.3 for x in ns+np_};ok(min(wd.values())>1.9,'spawn points at least 1.9 m from a wall face: closest %.1f m (%s)'%(min(wd.values()),min(wd,key=wd.get)))
fw=[(N[x]['m'][8],-N[x]['m'][10]) for x in ns+np_];tg=[]
for x,(fx,fz) in zip(ns+np_,fw):
    a=np.array([N[x]['m'][12],N[x]['m'][13],N[x]['m'][14]]);j=T.query(a)[1];dl=P[(j+1)%len(P)]-P[j];dl=np.array([dl[0],-dl[2]]);tg.append(float(np.dot(dl/np.linalg.norm(dl),[fx,fz])))
ok(min(tg)>.95,'grid spots and boxes face the way the lap runs (worst %.3f)'%min(tg))
# ======================================================================= the line as written, against the track as written
exec(open('scripts/aicheck.py',encoding='utf-8').read())
print('AI CHECK','OK' if not bad else 'FAILED: '+'; '.join(bad))
sys.exit(1 if bad else 0)
