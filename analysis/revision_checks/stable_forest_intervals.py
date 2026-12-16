"""Min-max intervals (1986 and 2024) of exposure within the stable-forest mask, by biome and Brazil.
Usage: python3 stable_forest_intervals.py data/raw/col11/revision"""
import csv,glob,collections,sys
A=collections.defaultdict(float)
for f in glob.glob(sys.argv[1]+'/g1_*.csv'):
    for x in csv.DictReader(open(f)):
        if x['area_ha'] in ('',None): continue
        A[(int(x['year']),x['biome'],x['driver'],float(x['class_id']))]+=float(x['area_ha'])
def tot(y,b,drv,pred):
    return sum(v for (yy,bb,d,c),v in A.items() if yy==y and (b is None or bb==b) and d==drv and pred(c))
TH={'edge':([30,60,90,120,150,300,600,1000],lambda T:(lambda c:c<=T)),
    'patch':([5,10,25,50,100],lambda T:(lambda c:c<=T)),
    'isolation':([500,1000,2000,5000,10000],lambda T:(lambda c:c>=T)),
    'fire':(list(range(1,11)),lambda T:(lambda c:c>=T))}
biomes=[None]+sorted({k[1] for k in A})
for b in biomes:
    out=[]
    for d,(ths,mk) in TH.items():
        r={}
        for y in (1986,2024):
            F=tot(y,b,'reference',lambda c:True)
            r[y]=[100*tot(y,b,d,mk(T))/F for T in ths]
        out.append((d,r))
    print('BIOME',b or 'Brazil')
    for d,r in out:
        print('  %-9s 1986: %s'%(d,' '.join('%.2f'%v for v in r[1986])))
        print('  %-9s 2024: %s'%('',' '.join('%.2f'%v for v in r[2024])))
