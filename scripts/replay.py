"""Read the car's path from a game replay -> array of (time s, east, up, north, speed m/s)"""
import struct,numpy as np
def path(f):
    b=open(f,'rb').read();n=struct.unpack_from('<i',b,0)[0];o=4;dt=struct.unpack_from('<d',b,o)[0]/1000;o+=8
    for _ in range(3): o+=4+struct.unpack_from('<i',b,o)[0]
    nf=struct.unpack_from('<i',b,o+8)[0];p=b.find(b'ks_',o)-4
    for _ in range(5): p+=4+struct.unpack_from('<i',b,p)[0]
    best=None
    for st in range(p,p+40):
        for sz in range(230,330):
            if st+sz*200+12>len(b): continue
            q=np.array([struct.unpack_from('<3f',b,st+sz*k) for k in range(0,min(nf,(len(b)-st)//sz),max(1,nf//400))])
            if np.isfinite(q).all() and (np.abs(q)<3000).all() and q[:,1].min()>5 and q[:,1].max()<80 and q[:,0].std()>5 and q[:,2].std()>5:
                j=np.abs(np.diff(q,axis=0)).max()
                if j<600 and (best is None or j<best[0]): best=(j,st,sz)
    j,st,sz=best;m=min(nf,(len(b)-st)//sz);q=np.array([struct.unpack_from('<3f',b,st+sz*k) for k in range(m)],float);v=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1)/dt]
    return np.column_stack([np.arange(m)*dt,q[:,0],q[:,1],-q[:,2],v]),(st,sz,m,nf)
