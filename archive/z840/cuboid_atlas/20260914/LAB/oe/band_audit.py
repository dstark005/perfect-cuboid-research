"""Which bands are in the fitted dataset, and what did each contribute? Mode-3 lanes (compatible pairs only) have a
near-zero object rate by construction; counting their pair tests as exposure corrupts the density fit."""
import csv,json,collections
B=collections.defaultdict(lambda:[0,0,0,0])   # band -> [rows, exposure pair tests, objects, edges with finds]
every=64   # edges.csv is already 1-in-8 from build_yield_dataset, and edges_sub.csv is 1-in-8 of that
with open('/home/researcher/cuboid_atlas/20260914/RUN_01/yield_model/edges_sub.csv') as fh:
    for r in csv.DictReader(fh):
        try:
            ex=int(r['examined']);new=int(r['new']);c=int(r['compatible'])
        except Exception:continue
        b=B[r['band']]
        b[0]+=1;b[1]+=ex*(every if new==0 else 1);b[2]+=c;b[3]+=1 if new else 0
print('%-22s %10s %12s %8s %8s %s'%('band','rows','pair tests','objects','edges+','objects per 1e9'))
for k in sorted(B,key=lambda k:-B[k][1]):
    r_,p,o,e=B[k]
    print('%-22s %10d %12.3e %8d %8d %.4f'%(k,r_,p,o,e,1e9*o/max(p,1)))
