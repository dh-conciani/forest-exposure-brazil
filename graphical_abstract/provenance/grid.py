import sqlite3,struct,math,csv,json,sys
sys.path.insert(0,'/tmp/gs')
from PIL import Image,ImageDraw
gp='/tmp/ref/forest-exposure-brazil-main/data/raw/biome/biomes_ibge2019_simplified.gpkg'
# extents of biomes (same as gpkg2svg)
exec(open('/tmp/gs/gpkg2svg.py').read().split('res={}')[0].split('c=sqlite3.connect(db)')[1].replace('',''), globals()) if False else None
import importlib.util
c=sqlite3.connect(gp)
def parse(b):
    flags=b[3]; env=(flags>>1)&7; envlen={0:0,1:32,2:48,3:48,4:64}[env]; return wkb(b[8+envlen:],0)[0]
def wkb(w,o):
    bo='<' if w[o]==1 else '>'; t=struct.unpack(bo+'I',w[o+1:o+5])[0]%1000; o+=5
    if t==3:
        n=struct.unpack(bo+'I',w[o:o+4])[0];o+=4;rings=[]
        for _ in range(n):
            m=struct.unpack(bo+'I',w[o:o+4])[0];o+=4;pts=struct.unpack(bo+'%dd'%(2*m),w[o:o+16*m]);o+=16*m;rings.append(list(zip(pts[::2],pts[1::2])))
        return [rings],o
    n=struct.unpack(bo+'I',w[o:o+4])[0];o+=4;polys=[]
    for _ in range(n):
        p,o=wkb(w,o);polys+=p
    return polys,o
xs=[];ys=[]
for (g,) in c.execute('select geom from biomes_ibge2019_simplified'):
    for p in parse(g):
        for r in p:
            for x,y in r: xs.append(x);ys.append(y)
x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys); W=1000; s=W/(x1-x0); H=(y1-y0)*s
a=6378137.0; f=1/298.257222101; e2=2*f-f*f
def M(p):
    e4=e2*e2;e6=e4*e2
    return a*((1-e2/4-3*e4/64-5*e6/256)*p-(3*e2/8+3*e4/32+45*e6/1024)*math.sin(2*p)+(15*e4/256+45*e6/1024)*math.sin(4*p)-(35*e6/3072)*math.sin(6*p))
def proj(lon,lat):
    p=math.radians(lat); l=math.radians(lon+54)
    if abs(p)<1e-12: X=a*l; Y=0
    else:
        N=a/math.sqrt(1-e2*math.sin(p)**2); E=l*math.sin(p); X=N/math.tan(p)*math.sin(E); Y=M(p)+N/math.tan(p)*(1-math.cos(E))
    return X+5000000, Y+10000000
# sanity: biome extents vs projected Brazil extremes
print('x',x0,x1,'y',y0,y1, proj(-73.99,-7.5), proj(-34.79,-7.15), proj(-53.4,-33.75), proj(-60.2,5.27))
d0={};d1={};pos={}
for r in csv.DictReader(open('/tmp/ref/forest-exposure-brazil-main/data/raw/col11/fragments/fragments_forest_grid10km.csv')):
    if r['year'] not in ('1986','2024'): continue
    k=r['grid_id']; v=float(r['n_fragments_forest'])
    (d0 if r['year']=='1986' else d1)[k]=v; pos[k]=(float(r['west']),float(r['north']))
SC=3  # supersample
img=Image.new('RGBA',(int(W*SC),int(H*SC)+1),(0,0,0,0)); dr=ImageDraw.Draw(img)
COL={0:'#3b6ea8',1:'#9cbad8',3:'#fde0a2',4:'#f6a04d',5:'#d7301f',6:'#7f0000'}
BR=[-20,-5,5,20,50,100]
gain=0;tot0=tot1=0
for k,(w,n) in pos.items():
    a0=d0.get(k,0);a1=d1.get(k,0);tot0+=a0;tot1+=a1
    if a0+a1<=0: continue
    dd=a1-a0; cl=sum(dd>b for b in BR)
    if cl==2: continue
    else: COLX=COL[cl]
    corners=[proj(w,n),proj(w+0.09,n),proj(w+0.09,n-0.09),proj(w,n-0.09)]
    pts=[((X-x0)*s*SC,(y1-Y)*s*SC) for X,Y in corners]
    dr.polygon(pts,fill=COLX)
img.save('/tmp/ga5/fraggrid2.png')
print('tot',tot0,tot1,tot1/tot0-1)
