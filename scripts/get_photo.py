"""aerial photo (Indiana GIO 2023, CC0) and distant heights (USGS 3DEP, public domain) for the new areas, one request at a time.
get_photo.py far | mid | near : 4 m, 1 m per pixel for the whole region; 0.2 m along the new roads"""
import sys,subprocess,time;sys.path.insert(0,'scripts')
from common import *
R='https://di-ingov.img.arcgis.com/arcgis/rest/services/DynamicWebMercator/Indiana_Current_Imagery/ImageServer/exportImage'
D='https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage'
W=LOCAL.to_wkt();P4=json.dumps(dict(wkt=CRS.from_proj4(LOCAL.to_proj4()).to_wkt('WKT1_ESRI')))
def get(u,o,b,w,h,extra):
    if os.path.exists(o) and os.path.getsize(o)>2000: return 0
    for k in range(6):
        r=subprocess.run(['curl','-sS','-m','170','-A','ac-track-builder/0.1','-w','%{http_code}','-G',u,'--data-urlencode','bbox=%s'%b,'--data-urlencode',f'size={w},{h}',*sum([['--data-urlencode',e] for e in extra],[]),'-o',o+'.part'],capture_output=True,text=True)
        s=os.path.getsize(o+'.part') if os.path.exists(o+'.part') else 0;hd=open(o+'.part','rb').read(4) if s else b''
        if r.stdout.strip()=='200' and s>2000 and hd[:1]!=b'{': os.replace(o+'.part',o);return 1
        print('  answer',r.stdout,s,hd,r.stderr[:80],flush=True);time.sleep(20*(k+1))
    print('GAVE UP',o,flush=True);return 0
def merc_box(x0,y0,x1,y1): a=merc([(x0,y0),(x1,y0),(x0,y1),(x1,y1)]);return a[:,0].min(),a[:,1].min(),a[:,0].max(),a[:,1].max()
k=1/math.cos(math.radians(40.4275))
def photo(o,x0,y0,x1,y1,px):
    b=merc_box(x0,y0,x1,y1);w,h=int((b[2]-b[0])/px/k),int((b[3]-b[1])/px/k);n=get(R,o,','.join('%.3f'%v for v in b),w,h,['bboxSR=3857','imageSR=3857','format=jpg','compressionQuality=88','f=image']);json.dump(dict(b=b,w=w,h=h),open(o+'.json','w'));return n
FAR=(-18600,-6600,3600,8600);MID=(-15600,-4000,400,5200)
if __name__=='__main__':
    m=sys.argv[1];os.makedirs('data/expand/photo',exist_ok=True);t=time.time()
    if m=='far':
        photo('data/expand/photo/far.jpg',*FAR,4.);b=merc_box(*FAR);w,h=int((b[2]-b[0])/10/k),int((b[3]-b[1])/10/k);get(D,'data/expand/photo/far_dem.tif',','.join('%.3f'%v for v in b),w,h,['bboxSR=3857','imageSR=3857','format=tiff','pixelType=F32','interpolation=RSP_BilinearInterpolation','f=image']);json.dump(dict(b=b,w=w,h=h),open('data/expand/photo/far_dem.tif.json','w'))
    if m=='mid':
        for i,x in enumerate(range(MID[0],MID[2],2000)):
            for j,y in enumerate(range(MID[1],MID[3],2300)): photo(f'data/expand/photo/mid_{i}_{j}.jpg',x,y,x+2000,y+2300,1.);time.sleep(.5)
    print(m,'done',round(time.time()-t),'s')
    if m=='dem':                                                                   # 1 m ground heights from the laser scan (USGS 3DEP), same squares as the 1 m photo
        for i,x in enumerate(range(MID[0],MID[2],2000)):
            for j,y in enumerate(range(MID[1],MID[3],2300)):
                b=merc_box(x,y,x+2000,y+2300);w,h=round((b[2]-b[0])/k),round((b[3]-b[1])/k);o=f'data/expand/photo/dem_{i}_{j}.tif';get(D,o,','.join('%.3f'%v for v in b),w,h,['bboxSR=3857','imageSR=3857','format=tiff','pixelType=F32','interpolation=RSP_BilinearInterpolation','f=image']);json.dump(dict(b=b,w=w,h=h),open(o+'.json','w'));time.sleep(.5)
        print('dem done',round(time.time()-t),'s')
    if m=='near':                                                                  # 0.15 m photo along the main new roads, squares of 300 m cut to what the road needs, two at a time
        import pickle;from concurrent.futures import ThreadPoolExecutor as TP
        N=300.;Q={}
        for r in pickle.load(open('data/expand/land/roads.pkl','rb'))['main']:
            for d in(-16,0,16):
                for p in r['P'][::4]+r['n'][::4]*d: Q.setdefault((int(p[0]//N),int(p[1]//N)),[]).append(p)
        def one(k):
            i,j=k;p=np.array(Q[k]);a=np.maximum(p.min(0)-6,(i*N-1,j*N-1));b=np.minimum(p.max(0)+6,((i+1)*N+1,(j+1)*N+1));c,g=(a+b)/2,np.maximum((b-a)/2,20.);a,b=c-g,c+g;return photo(f'data/expand/photo/near_{i}_{j}.jpg',a[0],a[1],b[0],b[1],.15)
        with TP(3) as ex: n=sum(ex.map(one,sorted(Q)))
        print('near',len(Q),'squares, new',n,round(time.time()-t),'s')
