
import json,collections,os,sys
p=sys.argv[1]
rs=[json.loads(l) for l in open(p)][-60:] if os.path.exists(p) else []
ok=[r for r in rs if r.get('ok')]
c=collections.Counter(r.get('model','?') for r in ok)
print('recent calls by lane:',dict(c))
for m in c:
    ts=sorted(r['seconds'] for r in ok if r.get('model')==m)
    cb=sum(1 for r in ok if r.get('model')==m and r.get('code_block'))
    print('   %-26s median %5.0fs   code block %d/%d'%(m,ts[len(ts)//2],cb,len(ts)))
