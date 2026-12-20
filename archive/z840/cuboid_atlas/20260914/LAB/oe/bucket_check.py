"""Is the leading program's score earned or extrapolated? Take its realized edges, ask the model for their density,
then measure the EMPIRICAL density of the same feature bucket in the fitted dataset (objects / pair tests)."""
import json,math,os,random,sys,csv
sys.path.insert(0,'/home/researcher/cuboid_atlas/20260914/LAB/oe');sys.path.insert(0,'/home/researcher/cuboid_atlas/20260914/LAB')
os.environ.setdefault('CUBOID_OE_RUN','/home/researcher/cuboid_atlas/20260914/RUN_01/openevolve_campaign')
import cuboid_oe_core as core, yield_model as ym
from hunt_loop import realize
M='/home/researcher/cuboid_atlas/20260914/RUN_01/yield_model/model.json'
m=ym.load(M)
sha=sys.argv[1]
import glob
code=None
for p in sorted(glob.glob(os.environ['CUBOID_OE_RUN']+'/openevolve/checkpoints/*/programs/*.json'),key=os.path.getmtime,reverse=True):
    d=json.load(open(p))
    if core.code_sha(d['code'])==sha:code=d['code'];break
assert code
# realize its edges exactly as the judge does
import multiprocessing as mp
ctx=mp.get_context('fork');q=ctx.Queue();pr=ctx.Process(target=core._gen,args=(code,12345,4000,q));pr.start()
status,props=q.get(timeout=60);pr.join(5)
rng=random.Random(12346);edges=[]
for pat,rough in props:
    x=realize(pat,int(2e11),int(1e13),rng,max(1,rough),require_rough=True)
    if x:edges.append((x,pat,rough))
print('realized edges',len(edges))
def factor(x):
    f=[];n=x;p=2
    while p*p<=n and p<100000:
        e=0
        while n%p==0:n//=p;e+=1
        if e:f.append((p,e))
        p+=1 if p==2 else 2
    if n>1:f.append((n,1))
    return f
feat=[];dens=[];nps=[];roughs=[];bits=[]
for x,pat,rough in edges[:300]:
    fac=factor(x);f=ym.edge_features(fac,x);d=ym.predict_density(m,f)
    feat.append(f);dens.append(d);nps.append(ym.partner_count(fac,x))
    roughs.append(sum(1 for p,_ in fac if p>97));bits.append(math.log2(max(1,math.prod(p**e for p,e in fac if p<=97))))
dens.sort()
print('predicted density per 1e9 pairs: p10 %.2f  median %.2f  p90 %.2f  max %.2f   (dataset baseline %.3f)'%(
    1e9*dens[len(dens)//10],1e9*dens[len(dens)//2],1e9*dens[9*len(dens)//10],1e9*dens[-1],m['baseline_density_per_1e9']))
nps.sort();bits.sort()
print('partners: median %d  p90 %d | smooth bits: median %.1f  p90 %.1f | rough: mean %.2f'%(
    nps[len(nps)//2],nps[9*len(nps)//10],bits[len(bits)//2],bits[9*len(bits)//10],sum(roughs)/len(roughs)))
lo_np,hi_np=nps[len(nps)//10],nps[9*len(nps)//10]
lo_b,hi_b=bits[len(bits)//10],bits[9*len(bits)//10]
rmin=min(roughs)
print('bucket: partners %d-%d, smooth bits %.1f-%.1f, rough >= %d, edge 2e11-1e13'%(lo_np,hi_np,lo_b,hi_b,rmin))
# empirical density of that bucket in the fitted dataset
tot_pairs=0;tot_obj=0;rows=0;every=8
SM=set([2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97])
with open('/home/researcher/cuboid_atlas/20260914/RUN_01/yield_model/edges_sub.csv') as fh:
    for r in csv.DictReader(fh):
        try:
            np_=int(r['np']);ex=int(r['examined']);x=int(r['x'])
            if not (lo_np<=np_<=hi_np) or not (2e11<=x<=1e13) or ex<=0:continue
            fac=json.loads(r['factors'])
            rg=sum(1 for p,_ in fac if p>97)
            if rg<rmin:continue
            b=math.log2(max(1,math.prod(p**e for p,e in fac if p<=97)))
            if not (lo_b<=b<=hi_b):continue
        except Exception:continue
        new=int(r['new']);rows+=1
        tot_pairs+=ex*(every if new==0 else 1);tot_obj+=int(r['compatible'])
print('EMPIRICAL in that bucket: %d edge records, %.3e pair tests, %d rule-compatible objects -> %.3f per 1e9'%(
    rows,tot_pairs,tot_obj,1e9*tot_obj/max(tot_pairs,1)))
print('model median prediction for the same bucket: %.3f per 1e9'%(1e9*dens[len(dens)//2]))
