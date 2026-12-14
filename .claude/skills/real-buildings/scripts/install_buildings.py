"""Puts only buildings.kn5 into the game, when models changed but the list of modelled buildings did not:   install_buildings.py <backup name> [--dry]
Refuses while the game runs, when the installed track does not load the file yet, or when the list of buildings changed: then the old version of a building is still in (or already gone from) the big track file, and the whole track has to be installed with data/batch.sh."""
import sys,os,shutil,filecmp,subprocess,hashlib
sys.path[:0]=['scripts',os.path.dirname(os.path.abspath(__file__))]
import kn5
from kn5 import read
T=os.environ.get('TRACK','C:/Program Files (x86)/Steam/steamapps/common/assettocorsa/content/tracks/west_lafayette');N='buildings.kn5';NEW=f'build/west_lafayette/{N}';FIN=f'build/final/west_lafayette';B='backup/'+sys.argv[1]
def stop(t): print('NOT INSTALLED:',t);sys.exit(1)
def busy(): return any(l.lower().startswith(('acs.exe','acs_x86','acs_pro')) for l in subprocess.run(['tasklist'],capture_output=True,text=True).stdout.splitlines())
ids=lambda f:{n['name'].split('_')[1] for n in read(f)['nodes'] if n['cls']==2 and n['rend']}
if busy(): stop('the game is running')
if not os.path.exists(f'{T}/{N}') or not all(f'FILE={N}' in open(f'{T}/{q}').read() for q in os.listdir(T) if q.startswith('models_')): stop('the installed track does not load buildings.kn5 yet, install the whole track first')
a,b=ids(f'{T}/{N}'),ids(NEW)
if a!=b: stop(f'the list of modelled buildings changed ({sorted(a^b)}), install the whole track')
if filecmp.cmp(f'{T}/{N}',NEW,shallow=False): print('already the same, nothing to do');sys.exit()
if not os.path.exists(f'{FIN}/{N}'): stop('no joined track here to check the file against')
shutil.copyfile(f'{FIN}/{N}',f'{FIN}/{N}.old');shutil.copyfile(NEW,f'{FIN}/{N}');r=subprocess.run([sys.executable,'scripts/05n_buildings.py',FIN],capture_output=True,text=True);print(r.stdout)
if r.returncode: os.replace(f'{FIN}/{N}.old',f'{FIN}/{N}');stop('the check found problems '+r.stderr[-300:])
os.remove(f'{FIN}/{N}.old')
if '--dry' in sys.argv: print('would install now');sys.exit()
if os.path.exists(B): stop(f'backup name already used: {B}')
os.makedirs(B);shutil.copy2(f'{T}/{N}',f'{B}/{N}');assert filecmp.cmp(f'{T}/{N}',f'{B}/{N}',shallow=False);shutil.copyfile(NEW,f'{T}/{N}.new');assert filecmp.cmp(NEW,f'{T}/{N}.new',shallow=False)
if busy(): os.remove(f'{T}/{N}.new');stop('the game was started meanwhile')
os.replace(f'{T}/{N}.new',f'{T}/{N}');print('installed, the old file is in',B)
