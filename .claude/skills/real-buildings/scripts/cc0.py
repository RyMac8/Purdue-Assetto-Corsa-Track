"""Fetch a CC0 colour texture and log it: cc0.py <ambientCG or Poly Haven name> "<used for>". Poly Haven names are lower case with _ , ambientCG names look like Bricks031. Adds a line to TEXTURES.md."""
from rb import *
import urllib.request
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'asset-fetch/1.0'}),timeout=120).read()
n,use=sys.argv[1:3];d=f'data/cc0/{n}'
if n[0].islower():
    if not os.path.isdir(d): j=json.loads(get(f'https://api.polyhaven.com/files/{n}'));b=get(j['Diffuse']['2k']['jpg']['url']);os.makedirs(d);open(f'{d}/{n}_2K-JPG_Color.jpg','wb').write(b)
    src=f'https://polyhaven.com/a/{n}'
else:
    import importlib;assert importlib.import_module('01d_cc0').get(n)!='FAILED';src=f'https://ambientcg.com/view?id={n}'
t=open('TEXTURES.md',encoding='utf8').read()
if f'| {n} |' not in t: open('TEXTURES.md','w',encoding='utf8',newline='\n').write(t.rstrip('\n')+f'\n| {n} | {use} | {src} |\n')
print(n,os.listdir(d))
