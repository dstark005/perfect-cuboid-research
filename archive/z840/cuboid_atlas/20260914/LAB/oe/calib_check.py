"""Pair-weighted calibration on the edge shapes the new leaders actually propose: for every dataset row in the leader's
feature region, sum model-predicted objects (density x pair tests) against objects actually found there."""
import json,math,os,sys,csv,collections
sys.path.insert(0,'/home/researcher/cuboid_atlas/20260914/LAB/oe')
import yield_model as ym
m=ym.load('/home/researcher/cuboid_atlas/20260914/RUN_01/yield_model/model.json')
every=64   # edges.csv is already 1-in-8 from build_yield_dataset, and edges_sub.csv is 1-in-8 of that
B=collections.defaultdict(lambda:[0.0,0.0,0])   # bucket -> [predicted objects, actual objects, rows]
def bucket(np_,rg,x):
    return ('np %s'%('<1k' if np_<1000 else '1k-10k' if np_<10000 else '10k-100k' if np_<100000 else '>100k'),'rough %d'%min(rg,3))
tot=[0.0,0.0]
with open('/home/researcher/cuboid_atlas/20260914/RUN_01/yield_model/edges_sub.csv') as fh:
    for r in csv.DictReader(fh):
        try:
            np_=int(r['np']);ex=int(r['examined']);x=int(r['x'])
            if ex<=0 or np_<2 or not (2e11<=x<=1e13):continue
            fac=[(int(p),int(e)) for p,e in json.loads(r['factors'])]
        except Exception:continue
        rg=sum(1 for p,_ in fac if p>97)
        w=ex*(every if int(r['new'])==0 else 1)
        d=ym.predict_density(m,ym.edge_features(fac,x))
        b=B[bucket(np_,rg,x)];b[0]+=d*w;b[1]+=int(r['compatible']);b[2]+=1
        tot[0]+=d*w;tot[1]+=int(r['compatible'])
print('%-22s %10s %10s %8s %s'%('bucket (hunt band)','predicted','actual','ratio','rows'))
for k in sorted(B,key=lambda k:-B[k][0]):
    p,a,n=B[k]
    if n<500:continue
    print('%-22s %10.1f %10d %8s %d'%(' '.join(k),p,a,('%.2f'%(p/a) if a else 'inf'),n))
print('%-22s %10.1f %10d %8.2f'%('TOTAL hunt band',tot[0],tot[1],tot[0]/max(tot[1],1)))
