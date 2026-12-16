"""Exposure within the stable-forest mask (pixels forest in every year 1986-2024) at every threshold:
percentage in 1986 and 2024, Mann-Kendall (Kendall tau-b vs year) and Benjamini-Hochberg adjustment.
Usage: python3 stable_forest_trends.py data/raw/col11/revision OUT.json
Inputs: g1_stable_forest_col11_<year>_v2.csv (GEE revision run G1). Summarised in
outputs/col11/tables/table_stable_forest_all_thresholds.csv (Supplementary stable-forest table)."""
import csv,glob,collections,sys,json
import numpy as np
from scipy.stats import kendalltau
A=collections.defaultdict(float)
for f in glob.glob(sys.argv[1]+'/g1_*.csv'):
    for x in csv.DictReader(open(f)):
        if not x['area_ha']: continue
        A[(int(x['year']),x['biome'],x['driver'],float(x['class_id']))]+=float(x['area_ha'])
years=list(range(1986,2025))
idx=collections.defaultdict(dict)
for (y,b,d,c),v in A.items(): idx[(y,b,d)][c]=idx[(y,b,d)].get(c,0)+v
BN={'1':'Amazon','2':'Atlantic Forest','5':'Caatinga','4':'Cerrado','6':'Pampa','3':'Pantanal'}
TH={'edge':[30,60,90,120,150,300,600,1000],'patch':[5,10,25,50,100],'isolation':[500,1000,2000,5000,10000],'fire':list(range(1,11))}
def pct(y,bs,d,T):
    F=sum(sum(idx[(y,b,'reference')].values()) for b in bs)
    s=0
    for b in bs:
        for c,v in idx[(y,b,d)].items():
            if (d in('edge','patch') and c<=T) or (d in('isolation','fire') and c>=T): s+=v
    return 100*s/F
res=[]
units=[(n,[k]) for k,n in BN.items()]+[('Brazil',list(BN))]
for name,bs in units:
    for d,ths in TH.items():
        for T in ths:
            s=np.array([pct(y,bs,d,T) for y in years])
            if len(np.unique(np.round(s,12)))<3: tau,p=float('nan'),float('nan')
            else:
                r=kendalltau(years,s,variant='b',method='asymptotic'); tau,p=r.statistic,r.pvalue
            res.append(dict(unit=name,driver=d,T=T,p86=s[0],p24=s[-1],tau=tau,p=p,F86=sum(sum(idx[(1986,b,'reference')].values()) for b in bs)))
# BH over all tests with finite p
ps=[(i,r['p']) for i,r in enumerate(res) if r['p']==r['p']]
m=len(ps); order=sorted(ps,key=lambda t:t[1]); adj=[0]*m; prev=1
for rank in range(m,0,-1):
    i,p=order[rank-1]; prev=min(prev,p*m/rank); adj[rank-1]=(i,prev)
for i,a in adj: res[i]['padj']=a
for r in res:
    pa=r.get('padj',float('nan'))
    r['trend']='insufficient' if pa!=pa else ('increase' if pa<0.05 and r['tau']>0 else ('decrease' if pa<0.05 else 'ns'))
json.dump(res,open(sys.argv[2],'w'))
# checks vs caption
for r in res:
    if (r['unit'],r['driver'],r['T']) in [('Atlantic Forest','patch',50),('Atlantic Forest','isolation',5000),('Caatinga','isolation',5000)]:
        print('CHECK',r['unit'],r['driver'],r['T'],round(r['tau'],2),r['p'],r.get('padj'))
c=collections.Counter((r['unit'],r['driver'],r['trend']) for r in res)
for name,_ in units:
    print(name, {d:{t:c[(name,d,t)] for t in ('increase','ns','decrease','insufficient') if c[(name,d,t)]} for d in TH})
