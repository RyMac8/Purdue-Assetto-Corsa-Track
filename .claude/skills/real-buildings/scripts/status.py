"""What is done, what is a guess, what is next. Every step of a building is written here at once, so a stopped run can go on.   data/buildings/status.json
status.py                      the overview
status.py start <id> <level>   begins a building (or goes on with it) and starts its clock
status.py step <id> <1-8>      that step is finished (1 position 2 look 3 spec 4 model 5 distance versions 6 export 7 compare 8 status)
status.py built <id>           only when check.py said ALL PASS: the building joins buildings.kn5
status.py off <id> "<what is still off>"     one more known difference
status.py pause|go <id>        stops or restarts the clock;   status.py installed      all built ones are now in the game"""
from rb import *
import time
F=f'{DB}/status.json';st=jload(F,{});a=sys.argv[1:];now=time.time()
def facts(i): s=jload(f'{DB}/{i}.json',{});return s.get('facts',[]),s
if a:
    c=a[0]
    if c=='installed':
        for s in st.values():
            if s.get('state')=='built': s.update(state='installed',installed=time.strftime('%Y-%m-%d'))
    else:
        i=a[1];int(i);s=st.setdefault(i,dict(state='new',seconds=0,steps=[],off=[]))
        if c=='start': s.update(state='started',level=a[2] if len(a)>2 else s.get('level'),since=now)
        elif c=='step': s['steps']=sorted({*s['steps'],int(a[2])})
        elif c=='off': s['off'].append(a[2])
        elif c=='pause' and s.get('since'): s['seconds']+=now-s.pop('since')
        elif c=='go': s['since']=now
        elif c=='built':
            k=jload(f'{DB}/{i}/check.json',{});ok=sys.argv[-1]=='--owner-accepted'
            assert k.get('all_ok') is True or (ok and s.get('off')),'check.py has not passed for this building (the owner may accept a logged fault: built <id> --owner-accepted)'
            if k.get('all_ok') is not True: s['accepted']='check failed, accepted by the owner: '+s['off'][-1] if isinstance(s['off'],list) else s['off']
            if s.get('since'): s['seconds']+=now-s.pop('since')
            s.update(state='built',steps=list(range(1,9)),newest=facts(i)[1].get('newest'))
        elif c not in('off',): sys.exit(__doc__)
    jsave(F,st)
else:
    import collections
    R=jload(f'{DB}/ranking.json',[]);n=collections.Counter(r['level'] for r in R);d=collections.Counter(s.get('level') for s in st.values() if s.get('state') in('built','installed'));print('done of all: '+', '.join(f"{l} {d[l]}/{n[l]}" for l in 'ABC'))
    for i,s in st.items():
        f,sp=facts(i);print(f"\n{i} {sp.get('name','')} | level {s.get('level')} | {s['state']} | {s['seconds']/60:.0f} min | look of {s.get('newest') or sp.get('newest','?')} | steps done {s['steps']}")
        for h in('measured','traced','seen','guess'):
            w=[q['what'] for q in f if q['how']==h]
            if w: print(f"   {h}: "+'; '.join(w))
        if s['off']: print('   still off: '+'; '.join(s['off']))
    if R: from rank import order;print('\nnext:');[print('  ',r) for r in order()[:8]]
