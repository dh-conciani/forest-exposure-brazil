import sqlite3,struct,json,sys
db=sys.argv[1]; out=sys.argv[2]
c=sqlite3.connect(db)
def parse(b):
    flags=b[3]; env=(flags>>1)&7; envlen={0:0,1:32,2:48,3:48,4:64}[env]
    w=b[8+envlen:]; return wkb(w,0)[0]
def wkb(w,o):
    bo='<' if w[o]==1 else '>'; t=struct.unpack(bo+'I',w[o+1:o+5])[0]%1000; o+=5
    if t==3:
        n=struct.unpack(bo+'I',w[o:o+4])[0];o+=4;rings=[]
        for _ in range(n):
            m=struct.unpack(bo+'I',w[o:o+4])[0];o+=4
            pts=struct.unpack(bo+'%dd'%(2*m),w[o:o+16*m]);o+=16*m
            rings.append(list(zip(pts[::2],pts[1::2])))
        return [rings],o
    if t==6:
        n=struct.unpack(bo+'I',w[o:o+4])[0];o+=4;polys=[]
        for _ in range(n):
            p,o=wkb(w,o);polys+=p
        return polys,o
    raise Exception(t)
res={}
for name,g in c.execute('select biome,geom from biomes_ibge2019_simplified'):
    res[name]=parse(g)
xs=[x for v in res.values() for p in v for r in p for x,y in r]; ys=[y for v in res.values() for p in v for r in p for x,y in r]
x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys); W=1000; s=W/(x1-x0); H=(y1-y0)*s
paths={}
for k,v in res.items():
    d=''
    for p in v:
        for r in p:
            pts=[((x-x0)*s,(y1-y)*s) for x,y in r]
            # thin points
            keep=[pts[0]]
            for q in pts[1:]:
                if abs(q[0]-keep[-1][0])+abs(q[1]-keep[-1][1])>0.8: keep.append(q)
            d+='M'+' L'.join('%.1f %.1f'%q for q in keep)+'Z'
    paths[k]=d
cent={k:(sum(x for p in v for r in p for x,y in r)/sum(len(r) for p in v for r in p),) for k,v in res.items()}
json.dump({'W':W,'H':H,'paths':paths},open(out,'w'))
print(W,H,{k:len(v) for k,v in paths.items()})
