"""Do live pairs carry objects at the same rate as all pairs? The judge assumes yes (density is fitted on all pairs,
applied to live ones). Beyond-all-bounds objects are too rare to fit, so test the same question at a threshold where
objects are plentiful: for catalog objects, how the 'beyond' fraction behaves, and whether it depends on edge shape."""
import json,glob,math,collections,os
CAT='/home/researcher/cuboid_atlas/20260914/RUN_01/catalog/catalog.jsonl'
rows=[]
if os.path.exists(CAT):
    rows=[json.loads(l) for l in open(CAT)]
else:
    for p in glob.glob('/home/researcher/cuboid_atlas/20260914/RUN_01/hunt_*/objects.jsonl'):
        for l in open(p):
            try:rows.append(json.loads(l))
            except Exception:pass
print('objects:',len(rows))
B=collections.Counter()
for o in rows:
    b=o.get("flags") or o.get("bounds") or {}
    B['total']+=1
    for k in ('beyond_rathbun','beyond_matson_smallest_edge','odd_edge_beyond_matson','odd_edge_beyond_project','body_beyond_yoyo_catalog','body_beyond_yoyo_perfect','beyond_all'):
        if b.get(k):B[k]+=1
    if b.get('perfect_compatible'):B['compatible']+=1
print('how far the objects we DO find actually reach:')
for k in ('beyond_rathbun','beyond_matson_smallest_edge','odd_edge_beyond_matson','odd_edge_beyond_project','body_beyond_yoyo_catalog','body_beyond_yoyo_perfect','beyond_all','compatible'):
    print('   %-32s %6d  %5.1f%%'%(k,B[k],100*B[k]/max(B['total'],1)))
# per-edge: does the reach of an edge's objects depend on its partner count?
per=collections.defaultdict(lambda:[0,0])
for o in rows:
    b=o.get("flags") or o.get("bounds") or {}
    try:x=int(o['x'])
    except Exception:continue
    if not (2e11<=x<=1e13):continue
    k='%d'%int(math.log10(x))
    per[k][0]+=1
    if b.get('body_beyond_yoyo_perfect'):per[k][1]+=1
print()
print('objects in the hunt band by edge size, and the share whose BODY clears 2^53 (the binding condition for live pairs):')
for k in sorted(per):
    n,f=per[k]
    print('   10^%s: %5d objects, %4d with body > 2^53  (%.1f%%)'%(k,n,f,100*f/max(n,1)))
