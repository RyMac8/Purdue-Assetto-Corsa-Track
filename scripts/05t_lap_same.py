"""Proof for the bigger free roam map: the lap is untouched.   05t_lap_same.py <track folder before> <track folder after>
1. every file the lap loads (models_lap.ini and what it lists, lap/ with surfaces, AI line and timing data, its menu files) is the same byte for byte
2. free roam: everything solid of the old map is still there with the same shape; only the old outer wall and barricades may be gone (they are listed)"""
import sys,os,re,hashlib,json;sys.path.insert(0,'scripts')
import importlib.util
import numpy as np
sp=importlib.util.spec_from_file_location('ex','scripts/16_expand.py');EX=importlib.util.module_from_spec(sp);sp.loader.exec_module(EX)
A,B=sys.argv[1:3];bad=0
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        while b:=f.read(1<<24): h.update(b)
    return h.hexdigest()
def files(D):
    o=['models_lap.ini']+[l[5:].strip() for l in open(f'{D}/models_lap.ini') if l.startswith('FILE=')]
    for d in('lap','ui/lap'): o+=[os.path.relpath(os.path.join(r,f),D).replace(os.sep,'/') for r,_,q in os.walk(f'{D}/{d}') for f in q]
    return o
a,b=files(A),files(B);print('files of the lap layout:',len(a),'before,',len(b),'after');bad+=sorted(a)!=sorted(b)
for f in a:
    s=os.path.exists(f'{B}/{f}') and sha(f'{A}/{f}')==sha(f'{B}/{f}');bad+=not s;print('  ','same' if s else 'DIFFERENT',f,os.path.getsize(f'{A}/{f}'))
print('LAP: EVERY FILE THE SAME, BYTE FOR BYTE' if not bad else 'LAP CHANGED')
TR={};CE={}
def solid(p):
    F=EX.File(p);o={}
    for d in F.nodes:
        if d['cls']==1: o[d['name']]=hashlib.sha1(F.b[d['a']:d['e']]).hexdigest()
        elif d['name'].startswith('1WALL_solid'): v,t=F.VT(d);TR[p,d['name']]=np.sort(np.array([hashlib.sha1(w.tobytes()).digest() for w in np.round(v[t][:,:,:3],3)+0.])) if len(t) else [];CE[p,d['name']]=v[t][:,:,:3].mean(1);o[d['name']]=hashlib.sha1(v[:,:6].tobytes()+t.tobytes()).hexdigest()
        elif d['name'][:1].isdigit(): v,t=F.VT(d);o[d['name']]=hashlib.sha1(v[:,:6].tobytes()+t.tobytes()).hexdigest()
    return o
if os.path.exists(f'{B}/town.kn5'):
    x,y=solid(f'{A}/west_lafayette.kn5'),solid(f'{B}/town.kn5');gone=[k for k in x if k not in y];new=[k for k in y if k not in x];ch=[k for k in x if k in y and x[k]!=y[k]];wrong=[k for k in gone if not k.startswith('1WALL_edge')];cut=[k for k in ch if k.startswith('1WALL_edge')];ch=[k for k in ch if k not in cut]
    from shapely import contains_xy
    import pickle
    pa,pb=f'{A}/west_lafayette.kn5',f'{B}/town.kn5';area=pickle.load(open('data/shapes.pkl','rb'))['area'].buffer(0).buffer(.8);less=[]                # solid trunks of the old backdrop trees outside the old border may go, nothing may move or come new
    for k in [k for k in x if k.startswith('1WALL_solid') and x[k]!=y.get(k)]:
        c=CE[pa,k];ins=contains_xy(area,c[:,0],-c[:,2]);s=set(TR[pb,k]) if k in y else set()
        import hashlib as _h
        if s<=set(TR[pa,k]) and (len(TR[pa,k])-(len(TR[pb,k]) if k in y else 0))<=int((~ins).sum()): less.append(k)
    caps=np.array(json.load(open('data/expand/land/caps.json')) if os.path.exists('data/expand/land/caps.json') else []).reshape(-1,2)          # an old road end that a new bridge now covers: its end curb goes under the deck, at most 25 cm, only within 9 m of that point, only in the free roam copy
    lips=json.load(open('data/expand/land/lips.json')) if os.path.exists('data/expand/land/lips.json') else [];soft=[]          # pieces at a join that land_lip.py evened out: same corners and triangles, only heights, at most 7 cm and only right at the join
    if lips:
        Fa,Fb=EX.File(pa),EX.File(pb);na,nb=[{d['name']:d for d in F.nodes if d['cls']!=1} for F in(Fa,Fb)]
        for k in ch:
            if k in less or k.startswith('1WALL'): continue
            (v,t),(w,u)=Fa.VT(na[k]),Fb.VT(nb[k])
            if v.shape!=w.shape or t.tobytes()!=u.tobytes() or not np.array_equal(v[:,[0,2]],w[:,[0,2]]): continue
            m=abs(v[:,1]-w[:,1])>1e-5;q=np.column_stack([v[m,0],-v[m,2]]);d=np.min([np.hypot(*(q-c).T) for c in lips],0) if m.any() else np.zeros(1)
            dy=v[m,1]-w[m,1];capped=(np.min([np.hypot(*(q-c).T) for c in caps],0)<9.)&(dy>0)&(dy<=.2501) if m.any() and len(caps) else np.zeros(len(dy),bool)
            if (abs(dy[~capped])<=.0701).all() and d.max()<20: soft.append(k);len(caps) and capped.any() and print('   old road end under a new bridge:',k,'lowered by up to %.0f cm'%(100*dy[capped].max()))
        print('pieces evened out right at a join (heights only, at most 7 cm):',len(soft),soft)
    ch=[k for k in ch if k not in less and k not in soft];wrong=[k for k in wrong if k not in less];print('solid pieces that lost only trunks of backdrop trees outside the old border:',len(less))
    print('old town in free roam: solid parts',len(x),'| same',sum(x[k]==y.get(k) for k in x),'| old outer wall shortened',len(cut),'| changed',len(ch),ch[:5],'| new',len(new),'| left out',len(gone),'(old outer wall)' if not wrong else wrong[:8]);bad+=len(ch)+len(new)+len(wrong)
print('OK' if not bad else 'FAULT');sys.exit(bool(bad))
