"""Where did a drive go? Lists streets, speed, time on grass and slow spots. Usage: drive.py data/driveN"""
from common import *
import sys,pickle;sys.path.insert(0,'scripts')
from replay import path
from shapely.geometry import LineString,Point
from shapely import contains_xy,prepare
from shapely.strtree import STRtree
f=sys.argv[1];q,info=path(f+'.replay');np.save(f+'.npy',q);print(info,'seconds',q[-1,0].round(),'top km/h',(np.percentile(q[:,4],99.9)*3.6).round())
road=pickle.load(open('data/shapes.pkl','rb'))['road'];prepare(road);W=ways();L=[LineString(w['g']) for w in W];T=STRtree(L);s=q[::10];ins=contains_xy(road,s[:,1],s[:,3]);dt=s[1,0]-s[0,0];nm=[W[T.nearest(Point(r[1],r[3]))]['name'] for r in s];i=0
while i<len(s):
    j=i
    while j<len(s) and nm[j]==nm[i]: j+=1
    z=s[i:j];o=~ins[i:j]
    if j-i>5: print('%-24s t %5.0f-%-5.0f (%d,%d)->(%d,%d) %3.0f-%3.0f km/h  off the road %2.0f%% stopped %.0fs'%(nm[i],z[0,0],z[-1,0],*z[0,[1,3]],*z[-1,[1,3]],z[:,4].min()*3.6,z[:,4].max()*3.6,100*o.mean(),(z[:,4]<.5).sum()*dt),('off at '+' '.join('(%d,%d)'%tuple(p) for p in z[o][::max(1,o.sum()//4)][:5,[1,3]])) if o.any() else '')
    i=j
