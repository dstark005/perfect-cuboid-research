"""Bounded table preparation and exact reconstruction for the native sieve.

Only finite-field points are enumerated in prepare(); the native program owns
coefficient lattices. Formula provenance: reports/EXISTENCE_CONSTRUCTIVE_MATH_2026-09-05.md
and research/orders_20260907/geometry/GEOMETRY_ORDERS_RESEARCH.md.
"""
from fractions import Fraction as F
from hashlib import sha256
from math import gcd, isqrt, lcm
from pathlib import Path
from time import perf_counter
import json
from sympy import factorint, isprime, primerange

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
DEFAULT={"fiber":[22,1],"face":[483,44,485],
         "generators":[["-10164","4319700"],
                       ["1636404/25","4537748292/125"]],
         "scope":"supplied rank-two subgroup; full Mordell-Weil saturation is not certified"}


class ReconstructionLimit(RuntimeError):pass


def point_bits(point):
    return 0 if point is None else max(max(abs(x.numerator).bit_length(),x.denominator.bit_length()) for x in point)


def add(p,q,a,b,bit_cap=None):
    if p is None:r=q
    elif q is None:r=p
    else:
        x,y=p;u,v=q
        if x==u and y==-v:r=None
        else:
            slope=(3*x*x+2*(a*a+b*b)*x+a*a*b*b)/(2*y) if p==q else (v-y)/(u-x)
            xx=slope*slope-a*a-b*b-x-u
            r=(xx,slope*(x-xx)-y)
    if bit_cap is not None and point_bits(r)>bit_cap:
        raise ReconstructionLimit('exact rational intermediate exceeds bit budget')
    return r


def multiply(n,p,a,b,bit_cap=None):
    if n<0:n=-n;p=(p[0],-p[1])
    out=None
    while n:
        if n&1:out=add(out,p,a,b,bit_cap)
        n>>=1
        if n:p=add(p,p,a,b,bit_cap)
    return out


def add_mod(p,q,prime,a,b):
    if p is None:return q
    if q is None:return p
    x,y=p;u,v=q
    if x==u:
        if (y+v)%prime==0:return None
        numerator=3*x*x+2*(a*a+b*b)*x+a*a*b*b;denominator=2*y
    else:numerator=v-y;denominator=u-x
    slope=numerator*pow(denominator%prime,-1,prime)%prime
    xx=(slope*slope-a*a-b*b-x-u)%prime
    return xx,(slope*(x-xx)-y)%prime


def reduce_point(point,p):
    if point is None:return None
    if any(x.denominator%p==0 for x in point):raise ValueError('seed denominator prime')
    return tuple(x.numerator*pow(x.denominator,-1,p)%p for x in point)


def completed_label(point,p,kappas):
    if point is None:return 0
    values=[(point[0]+k)%p for k in kappas]
    zeros=[i for i,v in enumerate(values) if not v]
    if len(zeros)>1:raise ValueError('nonseparated residual factors')
    bits=[None if not v else int(pow(v,(p-1)//2,p)!=1) for v in values]
    if zeros:bits[zeros[0]]=sum(v for v in bits if v is not None)%2
    elif sum(bits)%2:return 128
    return sum(v<<i for i,v in enumerate(bits[:3]))


def load_config(path=None):
    if path is None:doc=dict(DEFAULT)
    else:
        if Path(path).stat().st_size>65536:raise ValueError('configuration size cap')
        doc=json.loads(Path(path).read_text())
    fiber=doc.get('fiber');face=doc.get('face');points=doc.get('generators')
    if not isinstance(fiber,list) or len(fiber)!=2 or any(type(x)is not int for x in fiber):raise ValueError('exact integer fiber required')
    m,n=fiber
    if not 0<n<m<=1000000 or gcd(m,n)!=1 or (m-n)%2==0:raise ValueError('primitive Euclid fiber required')
    if face!=[m*m-n*n,2*m*n,m*m+n*n]:raise ValueError('face does not match fiber')
    if not isinstance(points,list) or len(points)!=2 or any(not isinstance(p,list) or len(p)!=2 for p in points):raise ValueError('exactly two supplied generators required')
    parsed=[];a,b,c=face
    for point in points:
        if any(not isinstance(s,str) or len(s)>2500 for s in point):raise ValueError('bounded rational strings required')
        x,y=map(F,point)
        if not y or point_bits((x,y))>4096 or y*y!=x*(x+a*a)*(x+b*b):raise ValueError('invalid or oversized generator')
        parsed.append((x,y))
    live=ROOT/'data/trackB/live_fibers.txt';raw=live.read_bytes()
    rows={tuple(map(int,line.split()[:2])) for line in raw.decode().splitlines() if line.strip() and not line.lstrip().startswith('#')}
    if tuple(fiber) not in rows:raise ValueError('fiber is absent from canonical live list')
    return doc,parsed,sha256(raw).hexdigest()


def model(doc,original,mode):
    a,b,c=doc['face'];negative=(F(-a*a),F(0));seeds=[]
    for point in original:
        p=add(point,point,a,b) if mode=='doubled' else point
        if p is not None and p[0]<0:p=add(p,negative,a,b)
        if p is None or not p[1] or p[0]<=0:raise ValueError('supplied direction becomes boundary')
        seeds.append(p)
    kappas=tuple((c+sa*a)*(c+sb*b) for sa,sb in ((-1,-1),(-1,1),(1,-1),(1,1)))
    support=set()
    for value in (2,a,b,c,abs(a-b),a+b):
        for p,e in factorint(value).items():
            if p>=2**64 or not isprime(p):raise ValueError('support prime needs independent proof')
            support.add(int(p))
    support=sorted(support);k=len(support)
    if k>42:raise ValueError('global squareclass width exceeds126bits')
    structural=[];checks=[]
    for j,p in enumerate(support):
        masks=tuple(1<<(j+i*k) for i in range(3));allm=masks+(masks[0]^masks[1]^masks[2],)
        blocks={}
        for i,v in enumerate(kappas):blocks.setdefault(v%p,[]).append(i)
        for block in blocks.values():
            word=0
            for i in block:word^=allm[i]
            if word:structural.append(word)
        if sorted(map(len,blocks.values()))==[2,2]:
            allowed=0
            for value in range(8):
                bits=[(value>>i)&1 for i in range(3)];bits.append(bits[0]^bits[1]^bits[2])
                occupied={i for i,v in enumerate(bits) if v}
                if not occupied or any(occupied<=set(block) for block in blocks.values()):allowed|=1<<value
            checks.append((masks,allowed))
    return dict(face=tuple(doc['face']),seeds=tuple(seeds),kappas=kappas,support=support,
                structural=structural,support_checks=checks,width=3*k,
                torsion=(F(a*b),F(a*b*(a+b))))


def image_points(p,data):
    a,b,c=data['face'];P,Q=map(lambda pt:reduce_point(pt,p),data['seeds'])
    orbit=[];point=None
    while True:
        orbit.append(point);point=add_mod(point,P,p,a,b)
        if point is None:break
        if len(orbit)>4096:raise ValueError('local orbit capacity')
    lookup={point:i for i,point in enumerate(orbit)}
    rows=[];rowpoint=None;seen=set()
    while True:
        row=[add_mod(point,rowpoint,p,a,b) for point in orbit]
        if any(point in seen for point in row):raise ArithmeticError('overlapping finite cosets')
        seen.update(row);rows.append(row)
        if len(seen)>min(4096,p+1+isqrt(4*p)):raise ValueError('local image capacity')
        rowpoint=add_mod(rowpoint,Q,p,a,b)
        if rowpoint in lookup:break
    return rows,lookup[rowpoint]


def prepare(doc,original,*,generator_mode='doubled',images='cyclic',torsion='identity',
            count=32,prime_policy='legacy',order='cyclic-first'):
    if generator_mode not in ('doubled','original') or images not in ('cyclic','full') or torsion not in ('identity','both'):raise ValueError('unsupported mode')
    if prime_policy not in ('legacy','fixed') or order not in ('cyclic-first','size'):raise ValueError('unsupported policy')
    if images=='full' and prime_policy!='fixed':raise ValueError('full images require a fixed prime pool')
    if not 1<=count<=64:raise ValueError('prime-count capacity')
    started=perf_counter();data=model(doc,original,generator_mode);a,b,c=data['face'];k=len(data['support'])
    offsets=[('identity',None)]+([('order_four',data['torsion'])] if torsion=='both' else [])
    tables={name:[] for name,_ in offsets};pool=[];skipped=[]
    for p in primerange(101,2000):
        p=int(p)
        if p in data['support'] or any(x.denominator%p==0 for pt in data['seeds'] for x in pt):continue
        rows,lam=image_points(p,data);M,h=len(rows[0]),len(rows)
        pool.append(dict(prime=p,M=M,h=h,lambda_=lam))
        retained=images=='full' or h==1
        if retained:
            mask=sum(int(pow(s,(p-1)//2,p)!=1)<<i for i,s in enumerate(data['support']))
            masks=tuple(mask<<(i*k) for i in range(3))
            for name,offset in offsets:
                T=reduce_point(offset,p)
                labels=[completed_label(add_mod(point,T,p,a,b),p,data['kappas']) for row in rows for point in row]
                tables[name].append(dict(prime=p,M=M,h=h,lambda_=lam,labels=labels,masks=masks))
        else:skipped.append(p)
        if (prime_policy=='fixed' and len(pool)>=count) or (prime_policy=='legacy' and len(tables['identity'])>=count):break
    else:raise ValueError('prime pool exhausted')
    if not tables['identity']:raise ValueError('selected pool has no admitted filters')
    key=(lambda t:(t['h']>1,t['M']*t['h'],t['h'],t['prime'])) if order=='cyclic-first' else (lambda t:(t['M']*t['h'],t['h'],t['prime']))
    for rows in tables.values():rows.sort(key=key)
    return data,tables,dict(seconds=perf_counter()-started,pool=pool,skipped=skipped)


def words(value):return value&((1<<64)-1),value>>64


def native_input(data,tables):
    lines=['NATIVE_GEOMETRY_V1',f"{data['width']} {len(data['structural'])} {len(data['support_checks'])} {len(tables)}"]
    lines += [' '.join(map(str,words(m))) for m in data['structural']]
    for masks,allowed in data['support_checks']:lines.append(' '.join(str(x) for m in masks for x in words(m))+' '+str(allowed))
    for t in tables:
        lines.append(f"{t['prime']} {t['M']} {t['h']} {t['lambda_']}")
        lines.append(' '.join(str(x) for m in t['masks'] for x in words(m)))
        lines.append(' '.join(map(str,t['labels'])))
    return '\n'.join(lines)+'\n'


def exact_reconstruct(data,n,m,offset,bit_cap,body_max=0):
    a,b,c=data['face']
    P=add(multiply(n,data['seeds'][0],a,b,bit_cap),multiply(m,data['seeds'][1],a,b,bit_cap),a,b,bit_cap)
    if offset=='order_four':P=add(P,data['torsion'],a,b,bit_cap)
    if P is None or not P[1]:return {'status':'BOUNDARY'}
    X,Y=P
    z=abs((X*X-a*a*b*b)/(2*Y))
    if not z:return {'status':'BOUNDARY'}
    r=abs((X*X+2*a*a*X+a*a*b*b)/(2*Y));s=abs((X*X+2*b*b*X+a*a*b*b)/(2*Y))
    if r*r!=a*a+z*z or s*s!=b*b+z*z:raise ArithmeticError('face reconstruction identity failed')
    residual=z*z+c*c;rn,rd=isqrt(residual.numerator),isqrt(residual.denominator)
    physical={}
    if body_max:
        # gcd(a,b)=1 and z=u/v reduced: (av,bv,|u|) is primitive.
        # This is the old direct Euler z, not the reciprocal C_P parameter map.
        body_squared=c*c*z.denominator*z.denominator+z.numerator*z.numerator
        physical={'primitive_body_squared':str(body_squared),
                  'within_requested_body_max':body_squared<=body_max*body_max}
    if rn*rn!=residual.numerator or rd*rd!=residual.denominator:
        return {'status':'OUTSIDE_BODY_BOUND' if physical.get('within_requested_body_max') is False else 'EXACT_REJECTION',
                'point_bits':point_bits(P),**physical}
    lengths=list(map(F,(a,b,z,c,r,s,F(rn,rd))))
    common=lcm(*(v.denominator for v in lengths));values=[int(v*common) for v in lengths]
    content=gcd(gcd(values[0],values[1]),values[2]);values=[v//content for v in values]
    aa,bb,zz,cc,rr,ss,dd=values
    if min(values)<=0 or aa*aa+bb*bb!=cc*cc or aa*aa+zz*zz!=rr*rr or bb*bb+zz*zz!=ss*ss or aa*aa+bb*bb+zz*zz!=dd*dd:raise ArithmeticError('independent seven-length verification failed')
    return {'status':'VERIFIED_PERFECT_CUBOID','integer_lengths':[str(v) for v in values],
            'rational_point':[str(v) for v in P],**physical}
