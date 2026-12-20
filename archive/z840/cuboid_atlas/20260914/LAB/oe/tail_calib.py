"""Calibration in the extreme upper tail of predicted density - the region evolution is now selecting for.
Pair-weighted: within each predicted-density band, model-expected objects vs objects actually found."""
import csv,json,math,sys,collections
sys.path.insert(0,'/home/researcher/cuboid_atlas/20260914/LAB/oe')
import yield_model as ym
m=ym.load('/home/researcher/cuboid_atlas/20260914/RUN_01/yield_model/model.json')
every=64
BANDS=[(0,0.05),(0.05,0.1),(0.1,0.2),(0.2,0.5),(0.5,1.0),(1.0,2.0),(2.0,5.0),(5.0,1e9)]
B=collections.defaultdict(lambda:[0.0,0.0,0,0.0])   # band -> [pred objects, actual objects, rows, pair tests]
with open('/home/researcher/cuboid_atlas/20260914/RUN_01/yield_model/edges_sub.csv') as fh:
    for r in csv.DictReader(fh):
        try:
            ex=int(r['examined']);np_=int(r['np']);x=int(r['x'])
            if ex<=0 or np_<2:continue
            fac=[(int(p),int(e)) for p,e in json.loads(r['factors'])]
        except Exception:continue
        d=ym.predict_density(m,ym.edge_features(fac,x));d9=1e9*d
        w=ex*(every if int(r['new'])==0 else 1)
        for lo,hi in BANDS:
            if lo<=d9<hi:
                b=B[(lo,hi)];b[0]+=d*w;b[1]+=int(r['compatible']);b[2]+=1;b[3]+=w;break
print('%-18s %10s %10s %8s %10s %12s'%('predicted /1e9','pred obj','actual','ratio','edge rows','pair tests'))
for k in BANDS:
    if k not in B:continue
    p,a,n,w=B[k]
    print('%-18s %10.1f %10d %8s %10d %12.3e'%('%.2f - %.2f'%k,p,a,('%.2f'%(p/a) if a else 'n/a'),n,w))
tp=sum(v[0] for v in B.values());ta=sum(v[1] for v in B.values())
print('%-18s %10.1f %10d %8.2f'%('all',tp,ta,tp/max(ta,1)))
