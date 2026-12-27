"""Mapillary: list street photos in the Phase 1 area and campus (metadata only). Token is read from the user's own text file and never printed or stored."""
import json,glob,os,re,sys,urllib.request,urllib.error,datetime,collections,math
def token():
    home=os.path.expanduser('~');c=[]
    for d in('Desktop','OneDrive/Desktop'): c+=[f for f in glob.glob(f'{home}/{d}/*') if re.search(r'mapillary',os.path.basename(f),re.I) and os.path.isfile(f)]
    if not c: sys.exit('no Mapillary file found on the Desktop')
    s=open(c[0],encoding='utf-8-sig',errors='ignore').read();m=re.findall(r'MLY\|[0-9]+\|[0-9A-Za-z]+',s)
    print('token file:',os.path.basename(c[0]),'| length',len(s.strip()),'| recognised client token:',bool(m))
    if not m: sys.exit('the file does not contain a client token (it should start with MLY|)')
    return m[0]
if __name__=='__main__':
    T=token();F='id,captured_at,geometry,computed_geometry,computed_compass_angle,compass_angle,is_pano,width,height,creator,sequence,quality_score'
    B=json.load(open('data/area.json'))['latlon'] if os.path.exists('data/area.json') else (40.4175,40.4375,-86.936,-86.896);out={};step=.004;la=B[0]
    while la<B[1]:
        lo=B[2]
        while lo<B[3]:
            u=f'https://graph.mapillary.com/images?fields={F}&bbox={lo:.5f},{la:.5f},{lo+step:.5f},{la+step:.5f}&limit=2000'
            for t in range(3):
                try:
                    r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'Authorization':'OAuth '+T}),timeout=60))['data']
                    for i in r: out[i['id']]=i
                    if len(r)>=2000: print('cell full, some photos not listed',round(la,4),round(lo,4))
                    break
                except urllib.error.HTTPError as e: print('HTTP',e.code,e.read().decode()[:160].replace(T,'***'));
                except Exception as e: print('retry',type(e).__name__)
            lo+=step
        la+=step
    os.makedirs('data/mapillary',exist_ok=True);json.dump(list(out.values()),open('data/mapillary/images.json','w'))
    I=list(out.values());print('photos listed:',len(I))
    print('by year:',dict(sorted(collections.Counter(datetime.datetime.fromtimestamp(i['captured_at']/1000).year for i in I).items())));print('360 photos:',sum(bool(i.get('is_pano')) for i in I),'| sizes:',collections.Counter((i.get('width'),i.get('height')) for i in I).most_common(5))
    for n,la,lo in(('Vine Street',40.42956,-86.9082),('Dehart Street',40.43268,-86.9045),('boathouse',40.4230,-86.8980),('Dehart hill',40.4323,-86.8998)):
        q=[]
        for i in I:
            g=(i.get('computed_geometry') or i['geometry'])['coordinates'];d=math.hypot((g[1]-la)*111050,(g[0]-lo)*84700)
            if d<40: q.append(datetime.datetime.fromtimestamp(i['captured_at']/1000).strftime('%Y-%m'))
        print(n,'within 40 m:',len(q),dict(collections.Counter(q)))
