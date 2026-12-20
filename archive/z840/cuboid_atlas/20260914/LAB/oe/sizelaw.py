"""Why live pairs are barren: an object needs y^2+z^2 (etc.) to be an exact square, and the chance of that falls with
the size of the partners. A pair is live only if the body clears 2^53, which forces partners >= ~5e15. So live pairs
sit far out on a falling curve. Measure the curve from the objects we have."""
import json,math,collections,os
CAT='/home/researcher/cuboid_atlas/20260914/RUN_01/catalog/catalog.jsonl'
rows=[json.loads(l) for l in open(CAT)]
B=collections.Counter();LIVE=0
for o in rows:
    y=int(o['y']);z=int(o['z']);m=max(y,z)
    B[int(math.log10(m))]+=1
    f=o.get('flags') or {}
    if f.get('body_beyond_yoyo_perfect'):LIVE+=1
print('objects by the size of their largest partner (all 1,313 catalog objects):')
tot=sum(B.values())
for k in sorted(B):
    n=B[k];print('   max(y,z) ~ 1e%-2d : %5d  %5.1f%%  %s'%(k,n,100*n/tot,'#'*int(60*n/max(B.values()))))
print()
print('a pair is LIVE (body > 2^53 = 9.01e15) only if max(y,z) >= ~5.2e15, i.e. the 1e15 bin and above.')
big=sum(n for k,n in B.items() if k>=15)
print('objects with max(y,z) >= 1e15: %d of %d  (%.2f%%)   -- objects flagged body>2^53: %d'%(big,tot,100*big/tot,LIVE))
print()
print('slope check (does object count fall like 1/max(y,z)?):')
ks=sorted(B)
for k in ks[:-1]:
    if B.get(k+1):print('   1e%d -> 1e%d : count ratio %.2f  (1/size law predicts 0.10)'%(k,k+1,B[k+1]/B[k]))
