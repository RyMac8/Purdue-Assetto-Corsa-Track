"""Step 15: one table for how every material takes light in plain Assetto Corsa (shade, sun, shine, reflection, bump strength).
Runs last, on the finished files. Only the numbers and shader names of materials are rewritten: textures and meshes stay byte for byte, so driving cannot change.
Values are absolute, so running it twice gives the same file. The lap file (barriers, kerbs, cones) is left alone.
How the numbers were found: the game's own street and country tracks light a surface about 0.25 in shade and 0.20 in sun; this track had 0.40 and 0.40,
which made sunlit walls and lawns glare and shade look black next to them.
usage: 15_materials.py [track folder] [--groups a,b,...] [--out folder] [--files west_lafayette,buildings,freeroam]   (bigger free roam map: --files south,bypass,country)"""
import sys,os,re,struct
A,D,S,E='ksAmbient','ksDiffuse','ksSpecular','ksSpecularEXP'
RB=r'rb\d+\w*'
# group -> [(names, shader needed or None, new values, new shader or None)]; the first line that fits counts
T={
 'green':[(r'leaves|far_trees|hd_shrub|treefar\w*',None,{A:.345,D:.20},None),(r'bark',None,{A:.35,D:.29},None),(r'ground_\d+_\d+|farland|gravel',None,{A:.335,D:.295},None)],
 'road':[(r'road_\d+_\d+',None,{A:.385,D:.355,S:.07,E:14.},None),(r'asphalt|bridgeroad',None,{A:.40,D:.36,S:.05,E:12.},None),(r'dc_tar\d',None,{A:.385,D:.355,S:.10,E:20.},None),(r'dc_\w+',None,{A:.385,D:.355},None),
         (r'paint_\w+|stall',None,{A:.38,D:.34},None),(r'sidewalk|concrete|rampconc|bridgeconc|curb|curb_yellow|stadium',None,{A:.40,D:.345,S:.02,E:8.},None)],
 'walls':[(r'(sid|brk|st|blk|roof|shg|trim|bg|stuc|wd)_\w+|stone|stonewall|found|retaining|far_build|background|trim|trimdark|panel|wood|baydoor|metalroof|metalwall|whitefence|polewood',None,{A:.47,D:.31},None),(r'rb\d+(_far)?','ksPerPixel',{A:.47,D:.31},None),
          (RB,'ksPerPixelMultiMap_NMDetail',{A:.47,D:.31,'detailNormalBlend':.7},None)],
 'glass':[(r'rb\d+_glass','ksPerPixel',{A:.37,D:.26,S:.45,E:120.,'fresnelC':.13,'fresnelEXP':4.,'fresnelMaxLevel':.42,'isAdditive':0.},'ksPerPixelReflection'),(r'atlas',None,{A:.42,D:.31,S:.25,E:60.},None),(r'hd_gl\w*','ksPerPixelMultiMap_NMDetail',{A:.38,D:.22,S:.9,E:220.,'fresnelC':.17,'fresnelEXP':4.,'fresnelMaxLevel':.55},None)],
 'land':[(r'land_m?\d+_m?\d+|land_-?\d+_-?\d+|far_land|town_far',None,{A:.335,D:.295},None),(r'road_(conc|shoulder|asph|asph2|lanes|chip|minor|path)',None,{A:.385,D:.355,S:.07,E:14.},None),(r'road_gravel|ln_edge',None,{A:.36,D:.325,S:0.},None),(r'ln_\w+',None,{A:.38,D:.34},None),(r'cw_(pic2?|lod|low|leaf|line)',None,{A:.345,D:.20},None),(r'cw_bark',None,{A:.35,D:.29},None),(r'cr_\w+_[sr]|cr_grass',None,{A:.345,D:.21},None),(r'cr_\w+',None,{A:.335,D:.295},None),(r'ho_(wall|roof)',None,{A:.47,D:.31},None),(r'ho_atlas',None,{A:.42,D:.31,S:.25,E:60.},None),(r'po_(conc|board|wood|white|red|yellow|track)|so_(block|post)',None,{A:.42,D:.33},None),(r'po_(steel|rail|railtop|far|lattice|black|wire|hv)|so_wire',None,{A:.38,D:.31},None),(r'po_sign',None,{A:.42,D:.35},None)],
 'metal':[(r'blackmetal|steel|blackrail|ironfence|galvanised',None,{A:.38,D:.31,S:.16,E:30.},None),(r'signs|trafficsigns|streetnames|signback|letters',None,{A:.42,D:.35},None)],
}
def rule(name,shader,groups):
    n=re.sub(r'^(fr|lk)_','',name)
    for g in groups:
        for pat,sh,val,new in T[g]:
            if re.fullmatch(pat,n) and (sh is None or sh==shader or shader==new): return val,new or shader
    return None
def change(m,groups):
    """material tuple of kn5.read -> the same with new numbers"""
    r=rule(m[0],m[1],groups)
    if not r: return m
    val,sh=r;val=dict(val);p=[(k,val.pop(k,v)) for k,v in m[5]];p+=[(k,v) for k,v in val.items() if k[:7]=='fresnel' or k=='isAdditive'] if sh!=m[1] else []
    return (m[0],sh,*m[2:5],p,m[6])
def patch(src,dst,groups):
    b=open(src,'rb').read();o=10;I=lambda o:struct.unpack_from('<i',b,o)[0];assert b[:6]==b'sc6969' and I(6)==5
    n=I(o);o+=4
    for _ in range(n): o+=4;o+=4+I(o);o+=4+I(o)
    a=o;n=I(o);o+=4;S_=lambda t:struct.pack('<i',len(t.encode()))+t.encode();out=[struct.pack('<i',n)];k=0
    def st(o): z=I(o);return b[o+4:o+4+z].decode(),o+4+z
    for _ in range(n):
        s0=o;nm,o=st(o);sh,o=st(o);fl=b[o:o+6];o+=6;c=I(o);o+=4;P=[]
        for _ in range(c): q,o=st(o);P.append((q,struct.unpack_from('<f',b,o)[0],b[o+4:o+40]));o+=40
        t0=o;c=I(o);o+=4
        for _ in range(c): o+=4+I(o);o+=4;o+=4+I(o)
        new=change((nm,sh,0,0,0,[(q,v) for q,v,_ in P],()),groups)
        if rule(nm,sh,groups) is None: out.append(b[s0:o]);continue
        k+=1;ex={q:x for q,_,x in P};out.append(S_(nm)+S_(new[1])+fl+struct.pack('<i',len(new[5]))+b''.join(S_(q)+struct.pack('<f',v)+ex.get(q,bytes(36)) for q,v in new[5])+b[t0:o])
    with open(dst+'.new','wb') as f: f.write(b[:a]);f.write(b''.join(out));f.write(b[o:])
    os.replace(dst+'.new',dst);return n,k
if __name__=='__main__':
    a=sys.argv[1:];opt=lambda k,d:a[a.index(k)+1] if k in a else d;g=opt('--groups',','.join(T)).split(',');F=a[0] if a and a[0][:2]!='--' else 'build/final/west_lafayette';O=opt('--out',F)
    for f in [q for q in opt('--files','west_lafayette,buildings,freeroam').split(',') if os.path.exists(f'{F}/{q}.kn5')]: n,k=patch(f'{F}/{f}.kn5',f'{O}/{f}.kn5',g);print(f'{f}: {k} of {n} materials set | groups',','.join(g))
