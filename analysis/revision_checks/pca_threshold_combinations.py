"""PCA robustness across all 2,000 threshold combinations (8 edge x 5 patch x 5 isolation x 10 fire).
Usage: python3 pca_threshold_combinations.py data/derived/col11/exposure_biome.csv
Prints the range of variance explained by PC1/PC2 and of the loadings; the literature-based
scenario (150 m, 50 ha, 5 km, >=1 fire) gives PC1 73.9% and PC2 22.9%."""
import csv,sys,itertools,numpy as np
r=list(csv.DictReader(open(sys.argv[1])))
D={}
for x in r:
    if x['biome']=='Brazil': continue
    D[(x['driver'],x['threshold'],x['biome'],int(x['year']))]=float(x['pct_exposed'])
biomes=sorted({k[2] for k in D}); years=sorted({k[3] for k in D})
th={d:sorted({k[1] for k in D if k[0]==d},key=float) for d in ['Edge area','Small-sized patches','Habitat isolation','Fire frequency']}
print({d:len(v) for d,v in th.items()}, len(biomes), len(years))
res=[];combos=0
for e,p,i,f in itertools.product(*th.values()):
    combos+=1
    X=np.array([[D[('Edge area',e,b,y)],D[('Small-sized patches',p,b,y)],D[('Habitat isolation',i,b,y)],D[('Fire frequency',f,b,y)]] for b in biomes for y in years])
    Z=(X-X.mean(0))/X.std(0,ddof=1)
    w,V=np.linalg.eigh(np.cov(Z.T)); o=w.argsort()[::-1]; w=w[o]; V=V[:,o]
    v1=V[:,0]*np.sign(V[:3,0].sum()); v2=V[:,1]*np.sign(V[3,1])
    res.append((w[0]/w.sum(),w[1]/w.sum(),v1[:3].min(),v1[:3].max(),abs(v1[3]),v2[3],(e,p,i,f)))
a=np.array([r_[:6] for r_ in res])
print('combos',combos)
print('PC1 var %.1f-%.1f'%(a[:,0].min()*100,a[:,0].max()*100),'PC2 var %.1f-%.1f'%(a[:,1].min()*100,a[:,1].max()*100))
print('PC1 frag loadings %.2f-%.2f'%(a[:,2].min(),a[:,3].max()),'PC1 fire |load| max %.2f'%a[:,4].max(),'PC2 fire load %.2f-%.2f'%(a[:,5].min(),a[:,5].max()))
sc=[x for x in res if x[6]==('150','50','5','1')][0]; print('scenario',sc)
