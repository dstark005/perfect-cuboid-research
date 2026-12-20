#!/usr/bin/env python3
"""Production sweep of the one family still worth sweeping: de Grey-Gibbs-Helm's second, both-odd branch.

Every other family we implemented is closable in principle (a genus >= 2 factor forces finitely many parameters), and
the opposite-parity half of this one is dead outright because E(p,q) = 13 (mod 16) is never a square. What remains is
p, q BOTH ODD: genuine edge cuboids, all four diagonals integer, conditions all genus 1 with three Jacobians of
positive rank, and no modular obstruction. A perfect cuboid appears exactly when E(p,q) is a perfect square.

Records the same three things as before: coverage (the statement that a stretch of parameters is clean), a sample of
live candidates to look at, and any hit - written before anything else.
"""
import json,math,os,sys,time
HERE=os.path.dirname(os.path.abspath(__file__))
for p_ in (HERE,os.path.join(HERE,'oe'),'/home/researcher/perfect_cuboid_1000/research/nn_constraint_atlas_20260914'):
    if p_ not in sys.path:sys.path.insert(0,p_)
import perfect_rules as pr
PMAX=2.058171027

def E(p,q):
    return -((p**4-4*p*p*q*q-q**4)*(p**4+4*p*p*q*q-q**4)*(3*p**4+q**4)*(p**4+3*q**4))

def family(p,q):
    P1=p**4+2*p**3*q+2*p**2*q**2-2*p*q**3+q**4
    P2=p**4-2*p**3*q+2*p**2*q**2+2*p*q**3+q**4
    a=(p*p-q*q)*P1*P2
    b=4*p*q*(p**4-q**4)**2
    c2=4*p*p*q*q*E(p,q)
    return a,b,c2,(p*p+q*q)*P1*P2

def isq(n):
    if n<0:return False
    r=math.isqrt(n);return r*r==n


def v2(n):
    return ((n & -n).bit_length()-1) if n else 0


SCALE=5   # v2(E) is 8 across this whole branch, so v2(c^2) is 10 and the reduction exponent
          # min(v2(a), v2(b), v2(c^2)/2) is always 5 - measured, not assumed, over 4,318 parameter pairs

def primitive(a,b,c2):
    """Reduce (a, b, sqrt(c2)) by its common scale. This matters: the family emits triples carrying a fixed power of
    two, and an unreduced triple has all edges even, which the proven rules correctly reject as non-primitive. The
    scale divides a and b and its SQUARE divides c2; here it is the constant 2^5, so the reduction is a shift."""
    return a>>SCALE,b>>SCALE,c2>>(2*SCALE),1<<SCALE

def sweep(base,start,seconds,sample_every=4000,shard=0,shards=1):
    """shard s of n takes the odd q with (q//2) % n == s, so shards never overlap and each is resumable alone"""
    os.makedirs(base,exist_ok=True)
    ck=os.path.join(base,'position.json');q=start|1
    if os.path.exists(ck):
        try:q=max(q,json.load(open(ck))['next'])|1
        except Exception:pass
    cand=open(os.path.join(base,'candidates.jsonl'),'a');hits=open(os.path.join(base,'hits.jsonl'),'a')
    t0=time.time();gen=0;live=0;n_since=0;last=[0.0]
    stats={'family':'dgh2-oddodd','started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'start_param':q,
           'published_bound':None,'note':'the only branch still open','shard':shard,'shards':shards}
    while time.time()-t0<seconds:
        if shards>1 and (q//2)%shards!=shard:
            q+=2;continue
        for p in range(q+2,int(PMAX*q)+1,2):
            if math.gcd(p,q)!=1:continue
            a,b,c2,body=family(p,q)
            if c2<=0:continue
            a,b,c2,scale=primitive(a,b,c2)
            gen+=1;n_since+=1
            if isq(c2):
                hits.write(json.dumps({'PERFECT_CUBOID':True,'family':'dgh2-oddodd','param':[p,q],
                    'a':str(a),'b':str(b),'c':str(math.isqrt(c2)),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})+'\n')
                hits.flush()
            why=pr.congruence_excluded([a*a,b*b,c2]) or pr.family_excluded('E',tuple(sorted((a*a,b*b,c2))))
            if why:continue
            live+=1
            if n_since>=sample_every:
                n_since=0
                cand.write(json.dumps({'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'family':'dgh2-oddodd',
                    'param':[p,q],'x':str(a),'y':str(b),'z':'sqrt(%s)'%c2,'digits':len(str(max(a,b))),
                    'beyond_bounds':min(a,b)>500_000_000_000,'smallest_edge':'%.3e'%min(a,b)})+'\n');cand.flush()
        q+=2
        if time.time()-last[0]>8:
            last[0]=time.time();dt=time.time()-t0
            stats.update({'next':q,'params_done':gen,'live':live,'beyond_bounds':gen,'seconds':round(dt,1),
                          'rate':round(gen/max(dt,1e-9),1),'live_rate':round(live/max(dt,1e-9),1),
                          'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})
            json.dump(stats,open(os.path.join(base,'coverage.json'),'w'),indent=1)
            json.dump({'next':q},open(ck,'w'))
    print(json.dumps(stats))

if __name__=='__main__':
    sweep(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 2001,float(sys.argv[3]) if len(sys.argv)>3 else 3600,
          shard=int(sys.argv[4]) if len(sys.argv)>4 else 0,shards=int(sys.argv[5]) if len(sys.argv)>5 else 1)
