"""Quick QA/summary of the Col. 11 isolation CSVs without R (python3 tests/check_isolation_col11.py .).
Same logic as R/utils.R::isolation_from_js_long (exclusive -> cumulative >= d), Brazil = sum of
biomes, Mann-Kendall (no tie correction) and Sen slope. Writes docs/isolation_col11_summary.csv.
The R pipeline (run_all.R) remains the reference for the paper tables and figures."""
import pandas as pd, glob, math, itertools, sys
repo=sys.argv[1]
df=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(repo+'/data/raw/col11/isolation/*.csv'))])
bn={1:"Amazon",2:"Atlantic Forest",3:"Pantanal",4:"Cerrado",5:"Caatinga",6:"Pampa"}
df['biome']=(df.territory//100).map(bn); df=df[(df.territory%100).isin([3,5,6,49])]
def add_br(s):
    br=s.groupby([l for l in s.index.names if l!='biome']).sum()
    br=pd.concat({'Brazil':br},names=['biome']); return pd.concat([s,br])
ref=add_br(df[df.dist_class==0].groupby(['biome','year']).area_ha.sum())
rows=[]
for (s,t) in itertools.product([100,500,1000],[25,50,100]):
    sub=df[(df.source_ha==s)&(df.target_ha==t)&(df.dist_class>0)]
    for d in [500,1000,2000,5000,10000]:
        a=add_br(sub[sub.dist_class>=d].groupby(['biome','year']).area_ha.sum()).reindex(ref.index,fill_value=0)
        r=pd.DataFrame({'area_exposed_ha':a,'area_forest_ha':ref}).reset_index()
        r['source_ha']=s;r['target_ha']=t;r['threshold_km']=d/1000; rows.append(r)
X=pd.concat(rows); X['pct']=100*X.area_exposed_ha/X.area_forest_ha
def mk_sen(y,v):
    n=len(v); S=0; sl=[]
    for i in range(n):
        for j in range(i+1,n):
            S+= (v[j]>v[i])-(v[j]<v[i]); sl.append((v[j]-v[i])/(y[j]-y[i]))
    var=n*(n-1)*(2*n+5)/18; z=(S-1)/math.sqrt(var) if S>0 else ((S+1)/math.sqrt(var) if S<0 else 0)
    p=math.erfc(abs(z)/math.sqrt(2)); sl.sort(); m=len(sl)
    sen=sl[m//2] if m%2 else (sl[m//2-1]+sl[m//2])/2
    return S/(n*(n-1)/2), p, sen
main=X[(X.source_ha==1000)&(X.target_ha==100)]
out=[]
for (b,d),g in main.groupby(['biome','threshold_km']):
    g=g.sort_values('year'); tau,p,sen=mk_sen(g.year.tolist(),g.pct.tolist())
    _,_,senha=mk_sen(g.year.tolist(),g.area_exposed_ha.tolist())
    a=g.set_index('year')
    out.append(dict(biome=b,threshold_km=d,pct_1986=a.pct[1986],pct_2024=a.pct[2024],Mha_1986=a.area_exposed_ha[1986]/1e6,Mha_2024=a.area_exposed_ha[2024]/1e6,tau=tau,p=p,sen_pp_yr=sen,sen_ha_yr=senha))
O=pd.DataFrame(out)
pd.set_option('display.width',250); pd.set_option('display.max_rows',100)
print(O.round(4).to_string(index=False))
O.to_csv(repo+'/docs/isolation_col11_summary.csv',index=False)
# sensitivity: 2024 % >=5km all combos, Brazil + biomes
print(X[(X.year==2024)&(X.threshold_km==5)].pivot_table(index=['source_ha','target_ha'],columns='biome',values='pct').round(3))
