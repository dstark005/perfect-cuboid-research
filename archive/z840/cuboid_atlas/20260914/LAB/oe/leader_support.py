"""Where does the current leader's score come from, and does that region have empirical support?"""
import json,math,os,random,sys,glob,collections
sys.path.insert(0,'/home/researcher/cuboid_atlas/20260914/LAB/oe');sys.path.insert(0,'/home/researcher/cuboid_atlas/20260914/LAB')
os.environ.setdefault('CUBOID_OE_RUN','/home/researcher/cuboid_atlas/20260914/RUN_01/openevolve_campaign')
import cuboid_oe_core as core, yield_model as ym
from hunt_loop import realize
m=ym.load('/home/researcher/cuboid_atlas/20260914/RUN_01/yield_model/model.json')
sha=sys.argv[1]
code=None
for p in sorted(glob.glob(os.environ['CUBOID_OE_RUN']+'/openevolve/checkpoints/*/programs/*.json'),key=os.path.getmtime,reverse=True):
    d=json.load(open(p))
    if core.code_sha(d['code'])==sha:code=d['code'];break
assert code,'program not found'
print(code.splitlines()[1][:160]);print()
import multiprocessing as mp
ctx=mp.get_context('fork');q=ctx.Queue();pr=ctx.Process(target=core._gen,args=(code,12345,3000,q));pr.start()
st,props=q.get(timeout=60);pr.join(5)
def factor(x):
    f=[];n=x;p=2
    while p*p<=n and p<100000:
        e=0
        while n%p==0:n//=p;e+=1
        if e:f.append((p,e))
        p+=1 if p==2 else 2
    if n>1:f.append((n,1))
    return f
rng=random.Random(12346);cells=collections.Counter();wcells=collections.Counter();dens=[];nps=[]
for pat,rough in props:
    x=realize(pat,int(2e11),int(1e13),rng,max(1,rough),require_rough=True)
    if not x:continue
    fac=factor(x);f=ym.edge_features(fac,x);d=ym.predict_density(m,f);np_=ym.partner_count(fac,x)
    pairs=np_*(np_-1)/2*ym.policy_fraction(m,np_)
    k=ym.bucket_key(f);cells[k]+=1;wcells[k]+=d*pairs;dens.append(d);nps.append(np_)
dens.sort();nps.sort()
print('edges %d | partners median %d p90 %d | predicted density per 1e9: median %.3f p90 %.3f max %.3f (dataset baseline %.3f)'%(
    len(dens),nps[len(nps)//2],nps[9*len(nps)//10],1e9*dens[len(dens)//2],1e9*dens[9*len(dens)//10],1e9*dens[-1],m['baseline_density_per_1e9']))
print()
print('%-8s %7s %12s %10s %9s %8s  %s'%('cell','edges','share of the','correction','GLM pred','actual','support'))
print('%-8s %7s %12s %10s %9s %8s'%('','','score',' factor','objects','objects'))
tot=sum(wcells.values()) or 1
bc=m.get('bucket_cells',{})
for k,v in wcells.most_common(8):
    c=bc.get(k,{});sup='%d objects in the fit' % c.get('actual',0) if c else 'NO DATA (default 1.0)'
    print('%-8s %7d %11.1f%% %10s %9s %8s  %s'%(k,cells[k],100*v/tot,c.get('factor','-'),c.get('predicted','-'),c.get('actual','-'),sup))
