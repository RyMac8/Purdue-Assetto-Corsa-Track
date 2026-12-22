"""What differs between two built tracks in lap, streets and barriers?   cmplap.py <old folder> <new folder>"""
import sys,struct;sys.path.insert(0,'scripts')
import numpy as np,kn5
from scipy.spatial import cKDTree
a,b=sys.argv[1:3]
def line(f): r=open(f'{f}/lap/ai/fast_lane.ai','rb').read();n=struct.unpack_from('<i',r,4)[0];return n,np.frombuffer(r,np.dtype([('p','<f4',3),('l','<f4'),('i','<i4')]),n,16)['p'].astype(float)
(n1,P),(n2,Q)=line(a),line(b);d,_=cKDTree(P).query(Q);d2,_=cKDTree(Q).query(P);print('racing line points',n1,n2,'| largest distance between the two %.3f m, middle %.4f m'%(max(d.max(),d2.max()),np.median(d)));i=np.nonzero(d>.05)[0];len(i) and print('  over 5 cm:',len(i),'points, near',np.round(Q[i[0]][[0,2]]),np.round(Q[i[-1]][[0,2]]))
for f in('lap.kn5','west_lafayette.kn5'):
    A,B=(kn5.read(f'{x}/{f}') for x in(a,b));M=[{n['name']:n for n in k['nodes'] if n['cls']==2} for k in(A,B)];c=dict(same=0);only=[sorted(set(M[0])-set(M[1])),sorted(set(M[1])-set(M[0]))];D={}
    for n in set(M[0])&set(M[1]):
        x,y=M[0][n],M[1][n];g=lambda k,m:(k['raw'][m['v']:m['v']+44*m['nv']],k['raw'][m['i']:m['i']+2*m['ni']])
        if g(A,x)==g(B,y): c['same']+=1
        else: D[n]=(x['nv'],y['nv'],x['ni']//3,y['ni']//3)
    print(f,'meshes',len(M[0]),len(M[1]),'| same byte for byte',c['same'],'| changed',len(D),'| only old',len(only[0]),only[0][:6],'| only new',len(only[1]),only[1][:6])
    k={};[k.setdefault(q.rstrip('0123456789_-'),[]).append(q) for q in D];print('  changed kinds:',{q:len(v) for q,v in k.items()});[print('   ',n,v) for n,v in list(D.items())[:12]]
