"""Global coefficient cosets for two explicitly supplied elliptic subgroups.

The sieve never replaces one global coefficient tuple by independent witnesses
at different primes. Its lattices are diagonal-period lattices with explicitly
retained residue vectors; arbitrary declared ranks are supported within caps.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from math import gcd,lcm,prod
import time

from paired_ec import Curve,Incomplete,integer,parse_point,prime


INF = (1,0)
UNSET = object()


@dataclass
class Limits:
    max_prime: int = 1009
    max_table: int = 200000
    max_image_entries: int = 500000
    max_local_pairs: int = 200000
    max_classes: int = 200000
    max_join_work: int = 1000000
    max_candidates: int = 200000
    max_exact_points: int = 20000
    max_exact_storage_bits: int = 64000000
    max_bits: int = 65536
    seconds: int = 60

    def validate(self):
        for name,value in vars(self).items():
            if type(value) is not int or value < 1:
                raise ValueError("positive integer limit required: "+name)
        if self.max_prime > 100000 or self.max_bits > 131072 or max(self.max_table,self.max_image_entries,self.max_local_pairs,self.max_classes,self.max_candidates,self.max_exact_points) > 500000:
            raise ValueError("declared limit exceeds bounded implementation capability")
        if self.max_exact_storage_bits>256000000:
            raise ValueError('exact-cache storage capability')


class Budget:
    def __init__(self, limits):
        self.limits=limits
        self.start=time.monotonic()

    def check(self):
        if time.monotonic()-self.start > self.limits.seconds:
            raise Incomplete("wall-time budget")


@dataclass
class Group:
    model: object
    generators: list
    offsets: list
    bounds: list

    @property
    def curve(self):
        return Curve(self.model.a2,self.model.a4,self.model.a6)

    @property
    def rank(self):
        # This is number of supplied directions, NOT a certified MW rank.
        return len(self.generators)

    @property
    def size(self):
        return len(self.offsets)*prod(2*b+1 for b in self.bounds)

    @classmethod
    def parse(cls, model, spec, default_bound, limits):
        if not isinstance(spec,dict) or set(spec)-{'generators','offsets','bounds','provenance'}:
            raise ValueError("unsupported group fields")
        generators=[parse_point(v) for v in spec['generators']]
        offsets=[parse_point(v) for v in spec.get('offsets',[None])]
        if not generators or not offsets:
            raise ValueError("at least one supplied direction and offset are required")
        if len(generators)>8 or len(offsets)>32:
            raise ValueError("declared dimensions/offsets exceed explicit capability")
        if any(g is None for g in generators):
            raise ValueError("identity generator is not a useful direction")
        bounds=spec.get('bounds',[default_bound]*len(generators))
        if len(bounds)!=len(generators) or any(type(b) is not int or b<0 or b.bit_length()>128 for b in bounds):
            raise ValueError("invalid coefficient bounds")
        result=cls(model,generators,offsets,bounds)
        for pt in generators+offsets:
            if pt is not None and any(max(abs(q.numerator).bit_length(),q.denominator.bit_length())>limits.max_bits for q in pt):
                raise ValueError("input coordinate bit limit")
            if not result.curve.on(pt):
                raise ValueError("supplied point is not on the exact declared model")
        return result


def projective(t):
    if t is None:
        return INF
    t=F(t)
    return (t.numerator,t.denominator)


def local_group(group,p,limits,budget):
    curve=group.curve
    if p==2 or curve.discriminant % p==0:
        return None,'bad_reduction'
    cycles=[curve.cycle(curve.reduce(g,p),p) for g in group.generators]
    periods=tuple(map(len,cycles))
    volume=prod(periods)
    if volume*len(group.offsets)>limits.max_table:
        return None,'local_coefficient_table_cap'
    tables=[]
    for offset in group.offsets:
        base=curve.reduce(offset,p)
        table={}
        for index,coeff in enumerate(product(*(range(n) for n in periods))):
            if index%256==0:
                budget.check()
            pt=base
            for cycle,k in zip(cycles,coeff):
                pt=curve.add(pt,cycle[k],p)
            label=group.model.mod_t(pt,p)
            if label is None:
                # A bad/unresolved map invalidates this prime, not its points.
                return None,'unknown_parameter_chart'
            if label[1] % p:
                label=(label[0]*pow(label[1],-1,p)%p,1)
            elif label[0] % p:
                label=INF
            else:
                return None,'unknown_parameter_chart'
            table[tuple(coeff)]=label
        tables.append(table)
    return {'periods':periods,'tables':tables},None


def prepare(left,right,primes,limits,budget):
    if len(primes)>256 or len(set(primes))!=len(primes):
        raise ValueError("prime list must be distinct and bounded")
    images=[];skipped=[];entries=0
    for p in primes:
        if type(p) is not int or p>limits.max_prime or not prime(p):
            raise ValueError("unsupported/nonprime modulus")
        budget.check()
        lp,le=local_group(left,p,limits,budget)
        if le:
            skipped.append({'p':p,'reason':le,'side':'P'});continue
        rq,re=local_group(right,p,limits,budget)
        if re:
            skipped.append({'p':p,'reason':re,'side':'Q'});continue
        added=sum(len(t) for data in (lp,rq) for t in data['tables'])
        if entries+added>limits.max_image_entries:
            skipped.append({'p':p,'reason':'aggregate_image_memory_cap'});continue
        entries+=added
        images.append({'p':p,'P':lp,'Q':rq})
    return images,skipped


def crt_axis(a,m,b,n):
    g=gcd(m,n)
    if (b-a)%g:
        return None
    modulus=m*(n//g)
    step=0 if n==g else ((b-a)//g*pow(m//g,-1,n//g))%(n//g)
    return (a+m*step)%modulus


def axis_first(residue,modulus,bound):
    return residue+((-bound-residue+modulus-1)//modulus)*modulus


def box_has(residue,periods,bounds):
    return all(axis_first(r,p,b)<=b for r,p,b in zip(residue,periods,bounds))


def coset_size(residue,periods,bounds):
    return prod(max(0,(b-axis_first(r,p,b))//p+1) for r,p,b in zip(residue,periods,bounds))


def coset_vectors(residue,periods,bounds):
    return product(*(range(axis_first(r,p,b),b+1,p) for r,p,b in zip(residue,periods,bounds)))


def local_pairs(image,oi,oj,limits):
    left=image['P']['tables'][oi];right=image['Q']['tables'][oj]
    buckets=defaultdict(list)
    for coeff,t in right.items():
        buckets[t].append(coeff)
    count=sum(len(buckets.get(t,())) for t in left.values())
    if count>limits.max_local_pairs:
        return None,count
    return [a+b for a,t in left.items() for b in buckets.get(t,())],count


def intersect(old,old_periods,new,new_periods,bounds,limits,budget):
    common=tuple(gcd(a,b) for a,b in zip(old_periods,new_periods))
    periods=tuple(lcm(a,b) for a,b in zip(old_periods,new_periods))
    buckets=defaultdict(list)
    for r in new:
        buckets[tuple(v%g for v,g in zip(r,common))].append(r)
    result=set();work=0
    for a in old:
        budget.check()
        for b in buckets.get(tuple(v%g for v,g in zip(a,common)),()):
            work+=1
            if work>limits.max_join_work:
                return None,periods,work,'CRT_join_work_cap'
            r=tuple(crt_axis(x,m,y,n) for x,m,y,n in zip(a,old_periods,b,new_periods))
            if any(v is None for v in r):
                raise ArithmeticError("CRT bucket inconsistency")
            if box_has(r,periods,bounds):
                result.add(r)
                if len(result)>limits.max_classes:
                    return None,periods,work,'CRT_class_cap'
    return sorted(result),periods,work,None


def generate_cosets(left,right,images,limits,budget):
    bounds=left.bounds+right.bounds
    dimension=len(bounds);plans=[];trace=[];all_classes=0
    for oi in range(len(left.offsets)):
        for oj in range(len(right.offsets)):
            residues=[(0,)*dimension];periods=(1,)*dimension
            for image in images:
                if not residues:
                    break
                pairs,nlocal=local_pairs(image,oi,oj,limits)
                row={'p':image['p'],'offsets':[oi,oj],'local_pairs':nlocal}
                if pairs is None:
                    row['fallback']='local_pair_cap';trace.append(row);continue
                np=image['P']['periods']+image['Q']['periods']
                new,np,work,error=intersect(residues,periods,pairs,np,bounds,limits,budget)
                row['join_work']=work
                if error:
                    # Keep the old cosets unchanged; this prime will still be
                    # checked on each emitted vector before exact expansion.
                    row['fallback']=error;trace.append(row);continue
                residues,periods=new,np
                row.update(classes=len(residues),periods=list(periods))
                trace.append(row)
            count=sum(coset_size(r,periods,bounds) for r in residues)
            all_classes+=len(residues)
            if all_classes>limits.max_classes:
                raise Incomplete('aggregate offset-coset storage cap')
            plans.append({'offsets':[oi,oj],'periods':periods,'residues':residues,'vectors_before_final_modular':count})
    return plans,trace


def modular_pair(images,oi,oj,a,b):
    for image in images:
        l=image['P'];r=image['Q']
        if l['tables'][oi][tuple(v%p for v,p in zip(a,l['periods']))] != r['tables'][oj][tuple(v%p for v,p in zip(b,r['periods']))]:
            return False
    return True


def generated_vectors(left,right,images,plans,limits,budget):
    total=sum(p['vectors_before_final_modular'] for p in plans)
    if total>limits.max_candidates:
        raise Incomplete("coset vector enumeration cap; retained classes are preserved")
    split=left.rank;bounds=left.bounds+right.bounds
    for plan in plans:
        oi,oj=plan['offsets']
        for residue in plan['residues']:
            for vec in coset_vectors(residue,plan['periods'],bounds):
                budget.check()
                a,b=vec[:split],vec[split:]
                if modular_pair(images,oi,oj,a,b):
                    yield oi,tuple(a),oj,tuple(b)


def all_coefficients(group):
    for oi in range(len(group.offsets)):
        for vec in product(*(range(-b,b+1) for b in group.bounds)):
            yield oi,tuple(vec)


def independent_modular_filter(group,other,images,side):
    """Single-side necessary images for the strong enumeration/hash baseline."""
    opposite='Q' if side=='P' else 'P'
    prepared=[]
    for image in images:
        allowed=set().union(*(set(t.values()) for t in image[opposite]['tables']))
        prepared.append((image[side],allowed))
    def accepts(oi,coeff):
        return all(data['tables'][oi][tuple(v%p for v,p in zip(coeff,data['periods']))] in allowed for data,allowed in prepared)
    return accepts


class ExactCache:
    def __init__(self,left,right,limits,budget,body_max=0):
        self.groups=(left,right);self.limits=limits;self.budget=budget
        self.data={};self.count=0;self.body_max=body_max
        self.height_rejected=0
        self.storage_bits=0

    def get(self,side,offset,coeff,known_point=UNSET):
        key=(side,offset,tuple(coeff))
        if key in self.data:
            return self.data[key]
        self.budget.check()
        if self.count>=self.limits.max_exact_points:
            raise Incomplete("exact point count cap")
        group=self.groups[side]
        pt=group.curve.linear(group.offsets[offset],group.generators,coeff,self.limits.max_bits) if known_point is UNSET else known_point
        if not group.curve.on(pt):
            raise ArithmeticError('supplied exact walk point is off curve')
        t=group.model.exact_t(pt)
        label=projective(t)
        stored_bits=sum(abs(v).bit_length() for v in label)
        if pt is not None:
            stored_bits+=sum(abs(F(v).numerator).bit_length()+F(v).denominator.bit_length() for v in pt)
        if self.storage_bits+stored_bits>self.limits.max_exact_storage_bits:
            raise Incomplete('exact-cache aggregate storage cap')
        eligible=True
        if self.body_max and t is not None and t not in (0,1,-1):
            tt=abs(t);tt=min(tt,1/tt)
            # Proven necessary bound, using both parity charts. This is only
            # exact parameter filtering inside the stated coefficient box.
            eligible=tt.numerator**2+tt.denominator**2<=2*self.body_max
        if not eligible:
            self.height_rejected+=1
        result=(pt,label,eligible)
        self.data[key]=result;self.count+=1
        self.storage_bits+=stored_bits
        return result


def exact_hash_matches(left,right,cache,filters=None):
    """O(number of single-side points + actual matches), not Cartesian work."""
    def records(side,group):
        if filters is None and group.rank==1:
            # Strong rank-one baseline: adjacent exact group additions, not
            # O(log B) independent scalar multiplications for every point.
            low=-group.bounds[0];high=group.bounds[0]
            start=group.curve.mul(group.generators[0],low,max_bits=cache.limits.max_bits)
            for oi,offset in enumerate(group.offsets):
                pt=group.curve.add(offset,start,max_bits=cache.limits.max_bits)
                for n in range(low,high+1):
                    yield oi,(n,),cache.get(side,oi,(n,),known_point=pt)
                    if n<high:
                        pt=group.curve.add(pt,group.generators[0],max_bits=cache.limits.max_bits)
        else:
            for oi,vec in all_coefficients(group):
                if filters and not filters[side](oi,vec):continue
                yield oi,vec,cache.get(side,oi,vec)
    bins=defaultdict(list)
    for oj,b,(_,label,eligible) in records(1,right):
        if eligible:
            bins[label].append((oj,b))
    for oi,a,(_,label,eligible) in records(0,left):
        if eligible:
            for oj,b in bins.get(label,()):
                yield oi,a,oj,b
