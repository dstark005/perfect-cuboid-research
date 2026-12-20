"""Elementary, integer-verifiable height certificates for one MW direction.

Standard height convention: hhat(P)=1/2 lim 4^-j h_x(2^j P).
Only the supplied cyclic subgroup plus torsion is covered. No basis-index or
rank upper certificate is manufactured here. SymPy is used only by the builder
to solve an eight-dimensional rational linear system; verification uses ints.
"""
from fractions import Fraction as F
from math import gcd,isqrt,lcm
from paired_models import axis_model,point_bits,Incomplete

def convolution(a,b):
    out=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):out[i+j]+=x*y
    return out

def duplicate_forms(model):
    A,B=model.a2,model.a4
    # Index i is the coefficient of X^i Z^(4-i).
    return [B*B,0,-2*B,0,1],[0,4*B,4*A,4,0]

def verify_duplication(model,cert):
    if cert.get('kind')!='homogeneous_duplication_bezout_v1' or cert.get('model')!=list(model.coefficients):
        raise ValueError('wrong duplication certificate model')
    f,g=duplicate_forms(model);R=cert['R'];C=cert['C'];sums=[]
    if type(R)is not int or R<=0 or type(C)is not int or C<1:raise ValueError('invalid positive certificate constants')
    if len(cert['identities'])!=2:raise ValueError('two homogeneous identities required')
    for row,power in zip(cert['identities'],(7,0)):
        a,b=row['f_multiplier'],row['g_multiplier']
        if len(a)!=4 or len(b)!=4 or any(type(x)is not int for x in a+b):raise ValueError('invalid multipliers')
        lhs=[x+y for x,y in zip(convolution(a,f),convolution(b,g))]
        rhs=[0]*8;rhs[power]=R
        if lhs!=rhs:raise ValueError('Bezout identity failed')
        sums.append(sum(map(abs,a))+sum(map(abs,b)))
    if C<max(1,*sums,sum(map(abs,f)),sum(map(abs,g))):raise ValueError('height constant too small')
    return True

def build_duplication(model):
    from sympy import Matrix
    f,g=duplicate_forms(model);columns=[]
    for form in (f,g):
        for i in range(4):columns.append([0]*i+form+[0]*(3-i))
    matrix=Matrix(8,8,lambda i,j:columns[j][i]);solutions=[]
    for power in (7,0):
        rhs=[0]*8;rhs[power]=1
        solutions.append([F(int(v.p),int(v.q)) for v in matrix.inv()*Matrix(rhs)])
    R=lcm(*(v.denominator for sol in solutions for v in sol))
    rows=[];sums=[]
    for sol in solutions:
        ints=[int(v*R) for v in sol]
        rows.append({'f_multiplier':ints[:4],'g_multiplier':ints[4:]})
        sums.append(sum(map(abs,ints)))
    C=max(1,*sums,sum(map(abs,f)),sum(map(abs,g)))
    cert={'kind':'homogeneous_duplication_bezout_v1','model':list(model.coefficients),'R':R,'C':C,'identities':rows}
    verify_duplication(model,cert);return cert

def ceil_log2(n):
    if type(n)is not int or n<1:raise ValueError('positive integer required')
    return (n-1).bit_length()

def build_rank_one(model,seed,steps=4,bit_cap=262144):
    if type(steps)is not int or not 0<=steps<=6:raise ValueError('doubling step capacity')
    if seed is None or not model.contains(seed) or point_bits(seed)>4096:raise ValueError('bounded nonzero rational seed required')
    dup=build_duplication(model);Q=model.multiply(1<<steps,seed,bit_cap)
    if Q is None:raise Incomplete('torsion_seed')
    x=F(Q[0]);Hx=max(abs(x.numerator),x.denominator)
    lower=3*(Hx.bit_length()-1)-ceil_log2(dup['C'])
    if lower<=0:raise Incomplete('height_lower_bound_not_positive')
    cert={'kind':'rank_one_body_height_v1','m':model.m,'n':model.n,'axis':model.which,
          'seed':[str(F(v)) for v in seed],'steps':steps,'doubling_point':[str(v) for v in Q],
          'doubling_x_projective_height':str(Hx),'lower_2height_log2_numerator':lower,
          'lower_2height_log2_denominator':3*4**steps,'duplication':dup,
          'scope':'supplied cyclic subgroup plus torsion; no full basis claim'}
    verify_rank_one(cert,bit_cap);return cert

def verify_rank_one(cert,bit_cap=262144):
    if cert.get('kind')!='rank_one_body_height_v1':raise ValueError('unsupported rank-one certificate')
    model=axis_model(cert['m'],cert['n'],cert['axis']);steps=cert['steps']
    if type(steps)is not int or not 0<=steps<=6:raise ValueError('doubling step capacity')
    def point(values):
        if len(values)!=2 or any(not isinstance(v,str) or len(v)>100000 for v in values):raise ValueError('point string capacity')
        P=tuple(map(F,values))
        if point_bits(P)>bit_cap:raise ValueError('point bit capacity')
        return P
    seed=point(cert['seed'])
    if point_bits(seed)>4096 or not model.contains(seed):raise ValueError('invalid seed')
    verify_duplication(model,cert['duplication'])
    doubled=model.multiply(1<<steps,seed,bit_cap)
    if doubled is None or doubled!=point(cert['doubling_point']):raise ValueError('doubling certificate failed')
    x=F(doubled[0]);Hx=max(abs(x.numerator),x.denominator)
    if str(Hx)!=cert['doubling_x_projective_height']:raise ValueError('height does not match point')
    numerator=3*(Hx.bit_length()-1)-ceil_log2(cert['duplication']['C'])
    if numerator<=0 or numerator!=cert['lower_2height_log2_numerator'] or cert['lower_2height_log2_denominator']!=3*4**steps:
        raise ValueError('height lower bound failed')
    return model,seed

def coefficient_cap(cert,body_max,*,offsets=(None,),torsion_multiple=24):
    """Every kG+torsion producing a cuboid D<=body_max has |k|<=result.

    Every supplied offset is checked to be killed by torsion_multiple. A
    non-torsion affine offset requires a different certificate and is refused.
    The default covers the identity offset only.
    """
    if type(body_max)is not int or not 0<body_max<1<<4096:raise ValueError('body height capacity')
    model,_=verify_rank_one(cert)
    if not 1<=len(offsets)<=64 or type(torsion_multiple)is not int or not 1<=torsion_multiple<=4096:
        raise ValueError('torsion verification capacity')
    for offset in offsets:
        if point_bits(offset)>4096 or not model.contains(offset):raise ValueError('invalid bounded offset')
        if model.multiply(torsion_multiple,offset) is not None:raise Incomplete('non_torsion_offset_needs_affine_height_certificate')
    Kmap=max(model.L*(max(model.U,model.L)+model.L),2)
    x_bound=2*Kmap*body_max
    upper=3*ceil_log2(x_bound)+ceil_log2(cert['duplication']['C'])
    lower=cert['lower_2height_log2_numerator'];scale=4**cert['steps']
    if lower<=0:raise ValueError('nonpositive lower height cannot prune')
    cap=isqrt((scale*upper)//lower)
    return {'coefficient_abs_max':cap,'body_max':body_max,'map_height_constant':Kmap,
            'necessary_x_projective_height_max':x_bound,'integer_inequality':{'k_squared_multiplier':lower,'right_side':scale*upper},
            'offsets':[None if P is None else [str(F(v)) for v in P] for P in offsets],
            'torsion_multiple_verified':torsion_multiple,
            'scope':'necessary for specified cyclic subgroup plus torsion, not all rational points',
            'actual_candidate_height_certificate':False}

def body_cap_from_odd_edge_upper(upper):
    if type(upper)is not int or not 0<upper<1<<2048:raise ValueError('positive bounded odd-edge upper limit required')
    return (upper*upper+1)//2

def verified_odd_edge_in_interval(edges,lower_exclusive,upper_inclusive):
    """Classify only an independently rechecked primitive perfect cuboid."""
    if not (type(lower_exclusive)is int and type(upper_inclusive)is int and 0<=lower_exclusive<upper_inclusive):
        raise ValueError('invalid odd-edge interval')
    if len(edges)!=3 or any(type(v)is not int or v<=0 for v in edges):raise ValueError('positive exact integer edges required')
    a,b,c=edges
    if gcd(gcd(a,b),c)!=1:raise ValueError('primitive edges required')
    norms=(a*a+b*b,a*a+c*c,b*b+c*c,a*a+b*b+c*c)
    if any(isqrt(v)**2!=v for v in norms):raise ValueError('not a verified perfect cuboid')
    odds=[v for v in edges if v%2]
    if len(odds)!=1:raise ArithmeticError('primitive perfect-cuboid parity')
    return lower_exclusive<odds[0]<=upper_inclusive
