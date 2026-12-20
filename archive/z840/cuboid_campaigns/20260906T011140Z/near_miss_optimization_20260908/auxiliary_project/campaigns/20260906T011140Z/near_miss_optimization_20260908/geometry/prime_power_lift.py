"""Exact p² elliptic local images and conservative body-square lifts.

Ring points are (base-point index, formal-kernel coordinate). Good reduction
gives an exact sequence 0 -> F_p -> E(Z/p²) -> E(F_p) -> 0. No large rational
elliptic coordinates are constructed by this module.
"""
from collections import Counter
from fractions import Fraction
from math import isqrt
from time import perf_counter


class LocalUnknown(ValueError):pass


def isprime(p):return p>=3 and p%2 and all(p%d for d in range(3,isqrt(p)+1,2))


class LiftGroup:
    def __init__(self,a,b,p):
        if not isinstance(p,int) or not 3<=p<=43 or not isprime(p):raise ValueError('supported odd prime range is3..43')
        if (2*a*b*(a*a-b*b))%p==0:raise LocalUnknown('bad_reduction')
        self.a,self.b,self.p,self.q=a,b,p,p*p;self.A=a*a+b*b;self.B=a*a*b*b
        self.base=[None]+[(x,y) for x in range(p) for y in range(p) if (y*y-self.f(x))%p==0]
        self.index={point:i for i,point in enumerate(self.base)};self.N=len(self.base)
        if p*self.N>4096:raise LocalUnknown('local_group_capacity')
        self.section=[None]
        for x,y in self.base[1:]:
            if y:
                shift=((self.f(x)-y*y)//p)*pow(2*y,-1,p)%p
                self.section.append((x,(y+p*shift)%(p*p)))
            else:
                roots=[r%(p*p) for r in (0,-a*a,-b*b) if r%p==x]
                if len(roots)!=1:raise LocalUnknown('ambiguous_torsion_lift')
                self.section.append((roots[0],0))
        self.sums=[[0]*self.N for _ in self.base];self.cocycle=[[0]*self.N for _ in self.base]
        for i,P in enumerate(self.base):
            for j,Q in enumerate(self.base):
                if P is None:r=j;k=0
                elif Q is None:r=i;k=0
                elif P[0]==Q[0] and (P[1]+Q[1])%p==0:r=0;k=0
                else:
                    x,y=self.section[i];u,v=self.section[j]
                    den=2*y if i==j else u-x
                    if den%p==0:raise LocalUnknown('nonunit_section_denominator')
                    slope=(self.derivative(x) if i==j else v-y)*pow(den,-1,p*p)%(p*p)
                    xx=(slope*slope-self.A-x-u)%(p*p);yy=(slope*(x-xx)-y)%(p*p)
                    r,k=self.identify_affine(xx,yy)
                self.sums[i][j]=r;self.cocycle[i][j]=k

    def f(self,x):return x*(x+self.a*self.a)*(x+self.b*self.b)
    def derivative(self,x):return 3*x*x+2*self.A*x+self.B

    def identify_affine(self,x,y):
        p,q=self.p,self.q;x%=q;y%=q
        if (y*y-self.f(x))%q:raise LocalUnknown('point_not_on_ring_curve')
        index=self.index.get((x%p,y%p))
        if index is None:raise LocalUnknown('unidentified_reduction')
        u,v=self.section[index]
        if v%p:
            diff=(x-u)%q
            if diff%p:raise LocalUnknown('invalid_x_lift')
            k=(diff//p)*pow(2*v,-1,p)%p
        else:
            diff=(y-v)%q
            if diff%p or self.derivative(u)%p==0:raise LocalUnknown('invalid_y_lift')
            k=(diff//p)*pow(self.derivative(u),-1,p)%p
        if ((u+2*v*p*k)%q,(v+self.derivative(u)*p*k)%q)!=(x,y):raise LocalUnknown('tangent_lift_mismatch')
        return index,k

    def affine(self,point):
        i,k=point
        if i==0:return None
        x,y=self.section[i];p,q=self.p,self.q
        return (x+2*y*p*k)%q,(y+self.derivative(x)*p*k)%q

    def add(self,P,Q):
        i,k=P;j,l=Q
        return self.sums[i][j],(k+l+self.cocycle[i][j])%self.p

    def multiply(self,P,n):
        if n<0:
            i,k=P;neg=0 if not i else self.index[(self.base[i][0],(-self.base[i][1])%self.p)]
            P=(neg,(-k)%self.p);n=-n
        out=(0,0)
        while n:
            if n&1:out=self.add(out,P)
            P=self.add(P,P);n//=2
        return out

    def reduce_rational(self,P):
        if P is None:return 0,0
        x,y=map(Fraction,P);p,q=self.p,self.q
        if x.denominator%p and y.denominator%p:
            return self.identify_affine(x.numerator*pow(x.denominator,-1,q),y.numerator*pow(y.denominator,-1,q))
        # On the good integral model, a nonintegral point lies in the formal
        # neighbourhood of O. t=-x/y is integral and divisible byp.
        if not y:raise LocalUnknown('nonintegral_zero_y')
        t=-x/y
        if t.denominator%p==0:raise LocalUnknown('formal_parameter_nonunit_denominator')
        z=t.numerator*pow(t.denominator,-1,q)%q
        if z%p:raise LocalUnknown('formal_parameter_not_in_kernel')
        return 0,z//p

    def body_allowed(self,point,mode):
        i,k=point;p,q=self.p,self.q
        if i==0:return True,'formal_infinity_pass'
        x,y=self.section[i]
        F=((x*x-self.B)**2+4*self.A*y*y)%q
        residue=F%p
        if residue:
            return pow(residue,(p-1)//2,p)==1,'unit_prime_condition'
        if mode=='p':return True,'zero_mod_p_pass'
        # dF evaluated on the invariant tangent (dx,dy)=(2y,f'(x)).
        derivative=(8*y*(x*(x*x-self.B)+self.A*self.derivative(x)))%p
        if y%p==0:return True,'UNKNOWN_nonunit_body_denominator'
        if derivative==0:return True,'UNKNOWN_singular_body_lift'
        return (F//p+derivative*k)%p==0,'nonsingular_prime_square_lift'


def prepare_table(data,offset,p=13,mode='p2'):
    if mode not in ('p','p2'):raise ValueError('lift mode must be p or p2')
    started=perf_counter();stats={'prime':p,'modulus':p if mode=='p' else p*p,'mode':mode,'offset':offset}
    def bypass(reason):
        stats.update(status='BYPASSED_UNKNOWN',reason=reason,seconds=perf_counter()-started)
        return {'prime':p,'M':1,'h':1,'lambda_':0,'masks':(0,0,0),'labels':[0]},stats
    try:
        a,b,c=data['face']
        if a*a+b*b!=c*c:raise ValueError('fixed face is not Pythagorean')
        group=LiftGroup(a,b,p)
        P=group.reduce_rational(data['seeds'][0]);Q=group.reduce_rational(data['seeds'][1])
        T=(0,0) if offset=='identity' else group.reduce_rational(data['torsion']) if offset=='order_four' else None
        if T is None:raise ValueError('unknown torsion offset')
        if any(group.multiply(point,p*group.N)!=(0,0) for point in (P,Q,T)):raise LocalUnknown('group_period_check_failed')
        if mode=='p':
            P=(P[0],0);Q=(Q[0],0);T=(T[0],0)
            add=lambda u,v:(group.sums[u[0]][v[0]],0)
            bound=group.N
        else:add=group.add;bound=p*group.N
        orbit=[];lookup={};current=(0,0)
        while current not in lookup:
            if len(orbit)>=bound:raise LocalUnknown('orbit_capacity')
            lookup[current]=len(orbit);orbit.append(current);current=add(current,P)
        if current!=(0,0):raise LocalUnknown('orbit_did_not_close_at_identity')
        rows=[(0,0)];current=Q
        while current not in lookup:
            if len(rows)*len(orbit)>=bound:raise LocalUnknown('image_capacity')
            rows.append(current);current=add(current,Q)
        slope=lookup[current];labels=[];reasons=Counter();rejected=0
        for row in rows:
            shift=add(row,T)
            for point in orbit:
                allowed,reason=group.body_allowed(add(shift,point),mode);labels.append(0 if allowed else 128)
                reasons[reason]+=1;rejected+=not allowed
        original={'M':len(orbit),'h':len(rows),'lambda_':slope,'image_size':len(labels)}
        table={'prime':p,'M':len(orbit),'h':len(rows),'lambda_':slope,'masks':(0,0,0),'labels':labels}
        if not rejected:table={'prime':p,'M':1,'h':1,'lambda_':0,'masks':(0,0,0),'labels':[0]}
        stats.update(status='EXACT_NECESSARY_GATE',curve_order_mod_p=group.N,period_bound=p*group.N,original_image=original,
                     rejected_image_points=rejected,allowed_image_points=len(labels)-rejected,reasons=dict(reasons),
                     all_allowed_compressed=not rejected,seconds=perf_counter()-started)
        return table,stats
    except LocalUnknown as exc:return bypass(str(exc))
