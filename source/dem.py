import truststore; truststore.inject_into_ssl()
import urllib.request,io,math,os,numpy as np
from PIL import Image
def tile(z,x,y):
    os.makedirs('tiles',exist_ok=True);f=f'tiles/{z}_{x}_{y}.png'
    if not os.path.exists(f): open(f,'wb').write(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',timeout=60).read())
    a=np.asarray(Image.open(f).convert('RGB')).astype(float); return a[...,0]*256+a[...,1]+a[...,2]/256-32768
def px(lat,lon,z):
    n=256*2**z; return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def grid(b,z):
    x0,y0=px(b[2],b[1],z); x1,y1=px(b[0],b[3],z)
    X0,Y0,X1,Y1=int(x0//256),int(y0//256),int(x1//256),int(y1//256)
    G=np.vstack([np.hstack([tile(z,x,y) for x in range(X0,X1+1)]) for y in range(Y0,Y1+1)])
    return G,(x0-X0*256,y0-Y0*256,x1-X0*256,y1-Y0*256)
def ele(lat,lon,z=14):
    x,y=px(lat,lon,z); t=tile(z,int(x//256),int(y//256)); return float(t[int(y%256),int(x%256)])
