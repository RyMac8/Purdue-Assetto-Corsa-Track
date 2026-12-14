"""Free CC0 photo textures from ambientCG -> data/cc0/<id>/ , with the source list in data/cc0/SOURCES.md (copied to TEXTURES.md)."""
import os,io,zipfile,urllib.request,datetime
USE=dict(Asphalt031='street asphalt',Asphalt025A='newer asphalt, patches',Asphalt026A='cracked asphalt',Asphalt021='badly cracked asphalt',Asphalt015='parking lots',
 Gravel041='light gravel lots',Gravel032='brown gravel, dirt shoulders',Grass004='lawns',Grass001='lush grass',Ground037='worn lawn edges',Ground003='bare ground',
 Concrete034='sidewalks, curbs',Concrete042A='retaining walls',Concrete030='weathered concrete',Concrete023='old concrete',RoofingTiles003='asphalt shingles',WoodSiding009='painted clapboard',WoodSiding011='weathered siding',
 Bricks031='red brick',Bricks020='orange brick',Bricks066='concrete block',Bricks008='limestone',Bricks038='light stone',Bark001='maple and ash bark',Bark014='pine bark',LeafSet024='broad leaves',LeafSet010='maple leaves',LeafSet019='spruce twigs',
 AsphaltDamage001='broken asphalt patches',ManholeCover009='manhole covers',Leaking008='water stains on walls',Facade018A='brick office front',Facade020A='office front',CorrugatedSteel005='metal sheds')
def get(a,res='2K-JPG'):
    d=f'data/cc0/{a}'
    if os.path.isdir(d) and os.listdir(d): return 'have'
    for r in(res,'2K-PNG','1K-JPG','1K-PNG','4K-PNG'):
        try: b=urllib.request.urlopen(urllib.request.Request(f'https://ambientcg.com/get?file={a}_{r}.zip',headers={'User-Agent':'asset-fetch/1.0'}),timeout=120).read();z=zipfile.ZipFile(io.BytesIO(b))
        except Exception: continue
        os.makedirs(d,exist_ok=True)
        for n in z.namelist():
            if n.lower().endswith(('.jpg','.png')) and '/' not in n and '..' not in n: open(f'{d}/{n}','wb').write(z.read(n))
        return r
    return 'FAILED'
if __name__=='__main__':
    L=['# Photo textures','','All from [ambientCG](https://ambientcg.com), license [CC0 1.0](https://docs.ambientcg.com/license/) (free for any use, no attribution needed). Downloaded '+datetime.date(2026,12,14).isoformat()+'.','','| Asset | Used for | Source |','|---|---|---|']
    for a,u in USE.items(): r=get(a);print(a,r,sorted(x.split('_')[-1] for x in os.listdir(f'data/cc0/{a}')) if r!='FAILED' else '');L.append(f'| {a} | {u} | https://ambientcg.com/view?id={a} |')
    open('TEXTURES.md','w',encoding='utf8',newline='\n').write('\n'.join(L)+'\n')
