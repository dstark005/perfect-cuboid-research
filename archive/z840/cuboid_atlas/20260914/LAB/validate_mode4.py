"""Exact validation of kernel mode 4 (usage: validate_mode4.py [kernel] [repo root]).

Mode 4: it must be mode 1 restricted to pairs in live territory.
For every edge, with complete (untruncated) runs:
  mode4.examined == mode1.novel_pairs,  mode4.novel_pairs == mode4.examined,  mode4.compatible_pairs == mode1.compatible_pairs,
  mode3.examined == mode1.compatible_pairs,  hits(mode4) subset of hits(mode1),  hits(mode3) subset of hits(mode4).
"""
import json,subprocess,sys,random,math
import os
HERE=os.path.dirname(os.path.abspath(__file__))
K=sys.argv[1] if len(sys.argv)>1 else os.path.join(HERE,'hunt256')
ROOT=sys.argv[2] if len(sys.argv)>2 else HERE
sys.path.insert(0,ROOT);sys.path.insert(0,os.path.join(ROOT,'oe'))
from hunt_loop import realize
import yield_model as ym
def factor(x):
    f=[];n=x;p=2
    while p*p<=n:
        e=0
        while n%p==0:n//=p;e+=1
        if e:f.append((p,e))
        p+=1 if p==2 else 2
    if n>1:f.append((n,1))
    return f
rng=random.Random(7)
edges=[]
for lo,hi in [(5e11,2e12),(2e12,1e13),(1e13,1e14),(1e14,2e15)]:
    n=0;tries=0
    while n<16 and tries<20000:
        tries+=1
        pat=[rng.randrange(0,6) if i<3 else rng.randrange(0,3) if i<6 else rng.randrange(0,2) for i in range(25)]
        x=realize(pat,int(lo),int(hi),rng,rough_count=rng.randrange(1,4),require_rough=True)
        if not x:continue
        np_=ym.partner_count(factor(x),x)          # keep runs complete: only edges whose full pair set is cheap
        if not (150<np_<5000):continue
        edges.append(x);n+=1
edges+=[1406691926640,321116796000]
def run(mode,budget=3*10**9):
    inp=''.join(f'{x} {mode} 3.0 {budget}\n' for x in edges)
    r=subprocess.run([K],input=inp,capture_output=True,text=True,timeout=3600)
    return [json.loads(l) for l in r.stdout.splitlines()]
m1,m3,m4=run(1),run(3),run(4)
bad=0;checked=0;trunc=0;skipped=0;excl=0
for a,c,d in zip(m1,m3,m4):
    if a.get('skipped'):skipped+=1;continue
    if a.get('edge_excluded'):
        excl+=1
        if d.get('examined',0)!=0 or c.get('examined',0)!=0:print('FAIL excluded edge not skipped in mode 3/4',a['x']);bad+=1
        continue
    if not a.get('complete',True) or not d.get('complete',True):trunc+=1;continue
    checked+=1
    h1={tuple(map(str,h)) for h in a.get('hits',[])};h3={tuple(map(str,h)) for h in c.get('hits',[])};h4={tuple(map(str,h)) for h in d.get('hits',[])}
    tests=[('examined==novel_pairs(mode1)',d['examined']==a['novel_pairs']),
           ('mode4 novel==examined',d['novel_pairs']==d['examined']),
           ('compatible preserved',d['compatible_pairs']==a['compatible_pairs']),
           ('mode3 examined==compatible(mode1)',c['examined']==a['compatible_pairs']),
           ('hits4 subset hits1',h4<=h1),('hits3 subset hits4',h3<=h4)]
    for name,ok in tests:
        if not ok:
            bad+=1;print('FAIL',name,'x=',a['x'],{k:a.get(k) for k in ('examined','novel_pairs','compatible_pairs')},
                         {k:d.get(k) for k in ('examined','novel_pairs','compatible_pairs')},{k:c.get(k) for k in ('examined','novel_pairs','compatible_pairs')})
ex1=sum(r.get('examined',0) for r in m1);ex4=sum(r.get('examined',0) for r in m4);ex3=sum(r.get('examined',0) for r in m3)
s1=sum(r.get('seconds',0) for r in m1);s4=sum(r.get('seconds',0) for r in m4);s3=sum(r.get('seconds',0) for r in m3)
hit=lambda ms:sum(len(r.get('hits',[])) for r in ms)
print('edges %d checked %d truncated %d skipped %d excluded %d FAILURES %d'%(len(edges),checked,trunc,skipped,excl,bad))
print('examined: mode1 %.3e  mode4 %.3e (%.1f%%)  mode3 %.3e (%.2f%%)'%(ex1,ex4,100*ex4/ex1,ex3,100*ex3/ex1))
print('seconds:  mode1 %.1f  mode4 %.1f  mode3 %.1f   | live pair tests per second: mode1 %.2e  mode4 %.2e'%(s1,s4,s3,sum(r.get('novel_pairs',0) for r in m1)/s1,ex4/s4))
print('hits:     mode1 %d  mode4 %d  mode3 %d'%(hit(m1),hit(m4),hit(m3)))
sys.exit(1 if bad else 0)
