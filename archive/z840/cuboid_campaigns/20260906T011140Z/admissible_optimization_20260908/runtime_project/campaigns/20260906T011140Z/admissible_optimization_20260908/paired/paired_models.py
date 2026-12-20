"""Exact master-quartic/elliptic maps, including every smooth rational chart.

Canonical model: E(U,L): y^2=x(x+U^2)(x+L^2), L=V(P) or W(Q).
Quartic: w^2=L^2*t^4+(4U^2-2L^2)*t^2+L^2.
The parameter here is the reciprocal of code/trackC/mw_enum.py's parameter.
Both quartics are reciprocal, so common-parameter and physical-height tests
are unchanged when both axes consistently use this convention.
No rank, full basis, or full torsion certificate is inferred by a constructor.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from math import gcd,isqrt

class Incomplete(RuntimeError):pass

def point_bits(P):
    return 0 if P is None else max(max(abs(F(v).numerator).bit_length(),F(v).denominator.bit_length()) for v in P)

@lru_cache(maxsize=256)
def small_prime(p):
    if type(p) is not int or not 2<=p<=1000000:return False
    if p%2==0:return p==2
    return all(p%d for d in range(3,isqrt(p)+1,2))

@dataclass(frozen=True)
class AxisModel:
    m:int
    n:int
    which:str
    U:int
    V:int
    W:int
    L:int

    @property
    def a2(self):return self.U*self.U+self.L*self.L
    @property
    def a4(self):return self.U*self.U*self.L*self.L
    @property
    def a6(self):return 0
    @property
    def coefficients(self):return (0,self.a2,0,self.a4,0)
    @property
    def middle(self):return 4*self.U*self.U-2*self.L*self.L
    @property
    def discriminant(self):return 16*self.U**4*self.L**4*(self.U*self.U-self.L*self.L)**2

    def contains(self,P):
        if P is None:return True
        if len(P)!=2:return False
        x,y=map(F,P)
        return y*y==x*(x+self.U*self.U)*(x+self.L*self.L)

    def quartic(self,t):
        t=F(t);return self.L*self.L*(t*t-1)**2+4*self.U*self.U*t*t

    def to_legacy(self,P):
        if P is None:return None
        if not self.contains(P):raise ValueError('point is not on canonical curve')
        x,y=map(F,P);return 4*(x+self.U*self.U)-self.middle,8*y

    def from_legacy(self,P):
        if P is None:return None
        x,y=map(F,P);out=((x+self.middle)/4-self.U*self.U,y/8)
        if not self.contains(out):raise ValueError('point is not on recorded legacy model')
        return out

    def to_quartic(self,P):
        if not self.contains(P):raise ValueError('point is not on canonical curve')
        if P is None:return {'t':F(0),'w':F(self.L),'infinity_sign':None}
        x,y=map(F,P)
        if y==0:
            if x==-self.U*self.U:return {'t':F(0),'w':F(-self.L),'infinity_sign':None}
            if x==0:return {'t':None,'w':None,'infinity_sign':1}
            if x==-self.L*self.L:return {'t':None,'w':None,'infinity_sign':-1}
            raise ArithmeticError('unrecognized two-torsion point')
        t=self.L*(x+self.U*self.U)/y
        if not t:raise ArithmeticError('finite regular point has zero t')
        w=(4*(x+self.U*self.U)-self.middle)*t*t/(2*self.L)-self.L
        if w*w!=self.quartic(t):raise ArithmeticError('forward quartic identity')
        return {'t':t,'w':w,'infinity_sign':None}

    def exact_t(self,P):return self.to_quartic(P)['t']

    def from_quartic(self,t,w=None,*,infinity_sign=None):
        if t is None:
            if w is not None or infinity_sign not in (-1,1):raise ValueError('infinity sheet must be specified')
            return (F(0 if infinity_sign==1 else -self.L*self.L),F(0))
        if infinity_sign is not None:raise ValueError('finite point with infinity sheet')
        t,w=F(t),F(w)
        if w*w!=self.quartic(t):raise ValueError('invalid quartic point')
        if not t:
            if w==self.L:return None
            if w==-self.L:return (F(-self.U*self.U),F(0))
            raise ArithmeticError('zero-parameter ordinate')
        x=(self.middle+2*self.L*(w+self.L)/(t*t))/4-self.U*self.U
        y=self.L*(x+self.U*self.U)/t
        P=x,y
        if not self.contains(P):raise ArithmeticError('inverse elliptic identity')
        return P

    def good_prime(self,p):return small_prime(p) and p>2 and self.discriminant%p!=0

    def mod_t(self,P,p):
        """Input a reduced E(F_p) point (None is O). Output P1 or UNKNOWN(None).

        All good-reduction infinity/pole charts are resolved. Non-primes,
        primes outside the bounded certificate domain, bad reduction, and
        invalid supplied point data return UNKNOWN; callers must retain them.
        """
        if not self.good_prime(p):return None
        if P is None:return (0,1)
        if len(P)!=2 or any(type(v)is not int for v in P):return None
        x,y=(v%p for v in P)
        if (y*y-x*(x+self.U*self.U)*(x+self.L*self.L))%p:return None
        if not y:
            if x==(-self.U*self.U)%p:return (0,1)
            if x in (0,(-self.L*self.L)%p):return (1,0)
            return None
        return (self.L*(x+self.U*self.U)*pow(y,-1,p)%p,1)

    def torsion_points(self):
        """Eight exact known torsion points; no uniform completeness claim."""
        u,l=self.U,self.L
        out=[None,(F(0),F(0)),(F(-u*u),F(0)),(F(-l*l),F(0))]
        for x,y in [(u*l,u*l*(u+l)),(-u*l,u*l*(u-l))]:
            out.extend([(F(x),F(y)),(F(x),F(-y))])
        if len(set(out))!=8 or not all(self.contains(P) for P in out):raise ArithmeticError('torsion construction')
        return tuple(out)

    def add(self,P,Q,bit_cap=65536):
        if P is None:R=Q
        elif Q is None:R=P
        else:
            x,y=map(F,P);u,v=map(F,Q)
            if x==u and y==-v:R=None
            else:
                slope=(3*x*x+2*self.a2*x+self.a4)/(2*y) if (x,y)==(u,v) else (v-y)/(u-x)
                xx=slope*slope-self.a2-x-u;R=xx,slope*(x-xx)-y
        if point_bits(R)>bit_cap:raise Incomplete('rational_coordinate_bit_cap')
        return R

    def multiply(self,n,P,bit_cap=65536):
        if type(n)is not int:raise ValueError('integer coefficient required')
        if not self.contains(P):raise ValueError('invalid group input')
        if n<0:n=-n;P=None if P is None else (F(P[0]),-F(P[1]))
        out=None
        while n:
            if n&1:out=self.add(out,P,bit_cap)
            n>>=1
            if n:P=self.add(P,P,bit_cap)
        return out

def axis_model(m,n,which):
    if type(m)is not int or type(n)is not int or not 0<n<m<=1000000 or gcd(m,n)!=1 or (m-n)%2!=1:
        raise ValueError('primitive Euclid fibre required')
    if which not in ('P','Q'):raise ValueError('axis P or Q required')
    u,v,w=m*m-n*n,2*m*n,m*m+n*n
    return AxisModel(m,n,which,u,v,w,v if which=='P' else w)

def selected_seed(which):
    """Exact archived subgroup point, not an assertion of full saturation."""
    points={'P':(F(627264),F(-603218880)),
            'Q':(F(11449,9),F(25556950,27))}
    P=points[which]
    if not axis_model(17,16,which).contains(P):raise ArithmeticError('seed transport')
    return P

def primitive_master_lengths(m,n,t):
    """Return exact integer edges and four radicands for any finite nonboundary t.

    This routine does not assume either quartic is square. It accepts both
    coprime parameter parity classes and divides the FULL three-edge gcd.
    """
    model=axis_model(m,n,'P')
    if t is None:return {'status':'BOUNDARY'}
    t=F(t);B,A=t.numerator,t.denominator
    u1,v1,w1=A*A-B*B,2*A*B,A*A+B*B
    raw=(model.U*u1,model.U*v1,model.V*u1)
    if not all(raw):return {'status':'BOUNDARY'}
    content=gcd(gcd(abs(raw[0]),abs(raw[1])),abs(raw[2]))
    x,y,z=(abs(v)//content for v in raw)
    norms=(x*x+y*y,x*x+z*z,y*y+z*z,x*x+y*y+z*z)
    roots=tuple(isqrt(v) for v in norms);flags=tuple(r*r==v for r,v in zip(roots,norms))
    return {'status':'VERIFIED_PERFECT_CUBOID' if all(flags) else 'EXACT_REJECTION',
            'edges':(x,y,z),'diagonal_roots':roots,'norms':norms,'square_flags':flags,
            'parameter':(A,B),'primitive_content':content,'parameter_parity_gcd':gcd(u1,v1),
            'parameter_sum_squares':w1}

def parameter_height_allowed(t,body_max):
    """Safe necessary guard before large construction: A²+B²<=d*body_max."""
    if type(body_max)is not int or body_max<=0:raise ValueError('positive integer body_max required')
    if t is None:return False
    t=F(t);A,B=t.denominator,t.numerator
    if not B or abs(A)==abs(B):return False
    d=gcd(A*A-B*B,2*A*B)
    if d not in (1,2):raise ArithmeticError('coprime parameter parity')
    return A*A+B*B<=d*body_max
