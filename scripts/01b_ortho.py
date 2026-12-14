"""Step 1b: 2023 aerial photo (Indiana GIO, CC0) at 0.15 m ground pixels, in Web Mercator strips."""
import math,os,json,subprocess
R='https://di-ingov.img.arcgis.com/arcgis/rest/services/DynamicWebMercator/Indiana_Current_Imagery/ImageServer/exportImage'
LON0,LON1,LAT0,LAT1=-86.9130,-86.8960,40.4175,40.4380
mx=lambda l:l*111319.490793;my=lambda a:math.log(math.tan(math.pi/4+math.radians(a)/2))*6378137
px=0.15/math.cos(math.radians(40.4278))
x0,x1,y0,y1=mx(LON0),mx(LON1),my(LAT0),my(LAT1);W=int((x1-x0)/px);H=int((y1-y0)/px);n=5;h=H//n+1
os.makedirs('data/ortho/strips',exist_ok=True)
json.dump(dict(x0=x0,y1=y1,px=px,W=W,h=h,n=n),open('data/ortho/strips/meta.json','w'))
for i in range(n):
    f=f'data/ortho/strips/{i}.jpg'
    if os.path.exists(f): continue
    b=f'{x0},{y1-(i+1)*h*px},{x0+W*px},{y1-i*h*px}'
    subprocess.run(['curl','-fsSL','--retry','4','--retry-all-errors','-m','170','-G',R,'-d',f'bbox={b}&bboxSR=3857&imageSR=3857&size={W},{h}&format=jpg&compressionQuality=90&f=image','-o',f],check=True)
    print(i,W,h,os.path.getsize(f)//1000,'kB',flush=True)
# the campus side: same rows and pixel size, joined on the west edge -> data/ortho/strips_w
W2=int(round((x0-mx(-86.9232))/px));os.makedirs('data/ortho/strips_w',exist_ok=True);json.dump(dict(x0=x0-W2*px,y1=y1,px=px,W=W2,h=h,n=n),open('data/ortho/strips_w/meta.json','w'))
for i in range(n):
    f=f'data/ortho/strips_w/{i}.jpg'
    if os.path.exists(f): continue
    b=f'{x0-W2*px},{y1-(i+1)*h*px},{x0},{y1-i*h*px}'
    subprocess.run(['curl','-fsSL','--retry','4','--retry-all-errors','-m','170','-G',R,'-d',f'bbox={b}&bboxSR=3857&imageSR=3857&size={W2},{h}&format=jpg&compressionQuality=90&f=image','-o',f],check=True)
    print('west',i,W2,h,os.path.getsize(f)//1000,'kB',flush=True)
# further west, to McCormick Road -> data/ortho/strips_ww
x2=x0-W2*px;W3=int(round((x2-mx(-86.9346))/px));os.makedirs('data/ortho/strips_ww',exist_ok=True);json.dump(dict(x0=x2-W3*px,y1=y1,px=px,W=W3,h=h,n=n),open('data/ortho/strips_ww/meta.json','w'))
for i in range(n):
    f=f'data/ortho/strips_ww/{i}.jpg'
    if os.path.exists(f): continue
    b=f'{x2-W3*px},{y1-(i+1)*h*px},{x2},{y1-i*h*px}'
    subprocess.run(['curl','-fsSL','--retry','4','--retry-all-errors','-m','170','-G',R,'-d',f'bbox={b}&bboxSR=3857&imageSR=3857&size={W3},{h}&format=jpg&compressionQuality=90&f=image','-o',f],check=True)
    print('far west',i,W3,h,os.path.getsize(f)//1000,'kB',flush=True)
