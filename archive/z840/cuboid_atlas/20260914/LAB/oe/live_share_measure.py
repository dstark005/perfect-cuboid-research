# Measures the real live share (novel_pairs / examined) vs edge size from the per-edge records that carry the counter,
# so stage 1's screening estimate is fitted instead of guessed. Mode-1 bands only (mode 3 tests only live pairs by construction).
import json,math,os,glob,collections
R='/home/researcher/cuboid_atlas/20260914/RUN_01'
bins=collections.defaultdict(lambda:[0,0,0])   # log10(x) decile -> [novel, examined, edges]
by_np=collections.defaultdict(lambda:[0,0,0])
rows=0;withc=0
for p in sorted(glob.glob(R+'/hunt_*/hunt_results.jsonl')):
    if 'hunt_gpu' in p:continue                # mode 3
    sz=os.path.getsize(p)
    with open(p) as fh:
        if sz>3_000_000_000:fh.seek(sz-3_000_000_000);fh.readline()
        for line in fh:
            rows+=1
            if '"novel"' not in line:continue
            try:d=json.loads(line)
            except Exception:continue
            nov=d.get('novel');ex=d.get('examined') or 0
            if nov is None or not ex:continue
            withc+=1
            k=round(math.log10(int(d['x'])),1);b=bins[k];b[0]+=nov;b[1]+=ex;b[2]+=1
            k2=min(int(math.log10(max(d.get('np',1),1))*2)/2,4.5);b2=by_np[k2];b2[0]+=nov;b2[1]+=ex;b2[2]+=1
print('rows scanned',rows,'with novel counter',withc)
print('live share by log10(edge):')
for k in sorted(bins):
    n,e,c=bins[k]
    if e>1e6:print('  log10x %.1f  share %.4f  edges %d  pairs %.2e'%(k,n/e,c,e))
print('live share by log10(partners):')
for k in sorted(by_np):
    n,e,c=by_np[k]
    if e>1e6:print('  log10np %.1f  share %.4f  edges %d  pairs %.2e'%(k,n/e,c,e))
