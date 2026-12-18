import numpy as np, tifffile, math
from PIL import Image
exec(open('/tmp/gs/grid.py').read().split("d0={};d1={};pos={}")[0])  # gives x0,y1,s,W,H,proj consts
a_=6378137.0; f=1/298.257222101; e2=2*f-f*f
def M(p):
    e4=e2*e2;e6=e4*e2
    return a_*((1-e2/4-3*e4/64-5*e6/256)*p-(3*e2/8+3*e4/32+45*e6/1024)*np.sin(2*p)+(15*e4/256+45*e6/1024)*np.sin(4*p)-(35*e6/3072)*np.sin(6*p))
fp=tifffile.imread('/tmp/rz/01_fig2_rasters/fig2_national_forest_2024.tif').astype(np.float32)
r,c=np.nonzero(fp>0); v=fp[r,c]
lon=-74.028+(c+0.5)*0.018; lat=5.418-(r+0.5)*0.018
p=np.radians(lat); l=np.radians(lon+54); p=np.where(np.abs(p)<1e-9,1e-9,p)
N=a_/np.sqrt(1-e2*np.sin(p)**2); E=l*np.sin(p)
X=N/np.tan(p)*np.sin(E)+5e6; Y=M(p)+N/np.tan(p)*(1-np.cos(E))+1e7
SC=3; Wp=int(W*SC); Hp=int(H*SC)+1
px=((X-x0)*s*SC); py=((y1-Y)*s*SC)
alpha=np.zeros((Hp,Wp),np.float32)
for dx in (0,1):
    for dy in (0,1):
        ix=np.clip((px+dx-0.5).astype(int),0,Wp-1); iy=np.clip((py+dy-0.5).astype(int),0,Hp-1)
        np.maximum.at(alpha,(iy,ix),0.10+0.55*v/100)
img=np.zeros((Hp,Wp,4),np.uint8); img[...,:3]=(0x9f,0xc0,0x8c); img[...,3]=(alpha*255).astype(np.uint8)
Image.fromarray(img,'RGBA').save('/tmp/ga5/forestbase.png')
print('ok',len(v))
