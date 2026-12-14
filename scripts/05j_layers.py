"""Step 5j: is there a second drivable surface just under the first? A wheel or the car's body that is pushed through the top one in a crash then rests on the lower one and the car is stuck 'in' the road.
Draws the collision surfaces from above and from below and compares the heights.   05j_layers.py <track folder> [cell m]"""
import sys,os,numpy as np,moderngl;sys.path.insert(0,'scripts')
import kn5
from common import *
D=sys.argv[1];c=float(sys.argv[2]) if len(sys.argv)>2 else .2;f=f'{D}/west_lafayette.kn5';raw=open(f,'rb').read();k=kn5.read(f);X=moderngl.create_standalone_context()
P=X.program(vertex_shader='#version 330\nin vec3 p;uniform vec4 w;out float h;flat out float q;uniform float id;void main(){gl_Position=vec4((p.x-w.x)/w.z*2-1,(-p.z-w.y)/w.z*2-1,-p.y/400.,1);h=p.y;q=id;}',fragment_shader='#version 330\nin float h;flat in float q;out vec4 o;void main(){o=vec4(h,q,0,1);}')
M=[];nm=[]
for n in k['nodes']:
    if n['cls']!=2 or not n['name'][0]=='1' or n['name'].startswith('1WALL'): continue
    s=n['name'][1:].split('_')[0];t=1. if s=='ROAD' else 2. if s.startswith('PAVED') else 3.;t+=10 if 'bridge' in n['name'] else 0;v=X.buffer(raw[n['v']:n['v']+44*n['nv']]);i=X.buffer(raw[n['i']:n['i']+2*n['ni']]);M.append((X.vertex_array(P,[(v,'3f 32x','p')],i,index_element_size=2),t));nm.append(n['name'])
W=200.;N=int(W/c);R=[X.framebuffer([X.texture((N,N),4,dtype='f4')],X.depth_renderbuffer((N,N))) for _ in(0,1)];X.enable(moderngl.DEPTH_TEST);X.disable(moderngl.CULL_FACE);H=[];area=0
def draw(fb,fn,clr,x,y):
    fb.use();X.depth_func=fn;fb.clear(0,0,0,0,depth=clr);P['w'].value=(x,y,W,0)
    for va,t in M: P['id'].value=t;va.render()
    return np.frombuffer(fb.read(components=4,dtype='f4'),'f4').reshape(N,N,4)
for x in np.arange(X0-20,X1+20,W):
    for y in np.arange(Y0-20,Y1+20,W):
        a=draw(R[0],'<',1.,x,y).copy();b=draw(R[1],'>',0.,x,y).copy();ok=(a[...,3]>0);d=a[...,0]-b[...,0];area+=(ok.sum()*c*c)
        g=ok&(d>.004);r,q=np.nonzero(g)
        if len(r): H.append(np.column_stack([x+(q+.5)*c,y+(r+.5)*c,d[r,q],a[r,q,1],b[r,q,1],a[r,q,0]]))
H=np.vstack(H) if H else np.zeros((0,6));np.save('data/layers.npy',H);print('surface looked at: %.0f m2'%area);lab={1:'road',2:'paved',3:'grass',11:'bridge road',12:'bridge paved',13:'bridge grass'}
for t in sorted(set(zip(H[:,3],H[:,4]))):
    h=H[(H[:,3]==t[0])&(H[:,4]==t[1])];e=[(h[:,2]>q0)&(h[:,2]<=q1) for q0,q1 in((.004,.03),(.03,.3),(.3,1.5),(1.5,99))];print('%-12s over %-12s'%(lab.get(int(t[0])),lab.get(int(t[1]))),'m2 with gap <3cm %.0f | 3-30cm %.0f | 0.3-1.5m %.0f | more %.0f'%tuple(q.sum()*c*c for q in e))
