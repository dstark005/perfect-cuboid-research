"""Pinned AAC sources, integer log bounds and small independent controls.
Run with the Sage environment's python. Does not compile the AAC sources."""
from hashlib import sha256
from math import isqrt, comb
from pathlib import Path
from urllib.request import urlopen

from sage.all import ZZ, GF, matrix, vector, PolynomialRing, set_random_seed

PIN = '91ea0fd91b5fa65ae27c3b5a743ea0b3a856fb14'
BASE = ('https://raw.githubusercontent.com/AndrewVSutherland/alpoge-anon-claude/'
        + PIN + '/projects/03-effective-mordell-skolem-ridout/src/')
SOURCES = {
    "P/AbcPolynomialMethod/DerivativeIdealElimination/GrpOver": "2692b85e7b7c6d3750c3c27b27c64d5f16032fce8a812b9611e3be6fe074c883",
    "P/AbcPolynomialMethod/WittCoordinatePolynomials/DepRestrictSupport": "2dcfe76ef6a8d27232506150c9fed9901a86f12aa59a6388cc4bab21a25f2f9b",
    "P/AbcPolynomialMethod/SubspaceAuxiliaryPolynomial/RulesDep": "382d57c2f6c66372736186f8a96d967cd75048da2334d5a8a4c64532788e61fd",
    "P/NumberFieldHouses/EffectiveCurveHeights/WeightInr": "fa5e5fcfc9639073823802192797442b669ad7978fda5abe046d9edba468588e",
    "P/NumberFieldHouses/EffectiveCurveHeights/Shift": "6af42b648f33f7237f34c070dff20a0418fbed8a670e34b7b60c321734e54c43",
    "P/NumberFieldHouses/EffectiveCurveHeights/CardConditionConstantTuple": "36abe0948670dfd67701832e5b28b06b2c8c0e8460fb213488121e2d5358140c",
    "P/ResidueGeometry/ResidueBoundAssembly/ArithmeticCurveHeights": "586e60131220223eeb898283e646de88f550a6372fe88cdb06f41a2e640e7262",
    "P/AbcPolynomialMethod/AbcOverRationals/TripleLogb": "4eccd97fffdb6cc97930dcac93d04e6043464a4dec5906b742ec4b14369270d2",
    "P/ResidueGeometry/ResidueBoundAssembly/DisjointUnion": "311842057fd73c2ed356133ba637bf61387e5ff256e1d30777fe9b9574e1ec77",
    "P/ResidueGeometry/PrimeErrorTerms/PrimesErr": "342789dfd7ee86a92eb67868caa1efc8f51b600c77826e489205563398b4cab4",
    "P/AbcPolynomialMethod/TowerConstants/AbcStatementTowerCondition": "cddbfd55df9951e92454fef60e213bc18df8c305d42df00a740d794b9d9551ff",
    "P/AbcPolynomialMethod/TowerConstants/DepthCondition": "a3d74aafe227f18169d5f1dcd82b14208e8ed148f670d32e0ad5d16a8a4b7f16",
    "P/Framework/PrimePowerFiltrations/AsymptoticGeometry/WeightedProjectiveModel": "4dd7e7476177cee1d5e07f29936d23653fc97e20019847605f48ea4b12ba2a32"
}

def check_sources():
    folder = Path('../cuboid383/prime_sources')
    print('readable source, checksums only', BASE)
    for key, expected in SOURCES.items():
        name = key.split('/')[-1]+'.lean'
        src = folder/name
        data = src.read_bytes() if src.exists() else urlopen(BASE+key+'.lean', timeout=40).read()
        assert sha256(data).hexdigest() == expected
        print(expected, name)
    print('pinned sources', len(SOURCES))


def schedule(n,b,r,loss,deg,n0):
    # Exact restored degree by GMP. Letters L=2^b, l=2L, k=l^(n0+10).
    assert n in (11,12) and 1950000 <= b <= 10500000
    assert (n+2)*(6*n+1) < loss
    assert (14*r).bit_length() < b and (175*r).bit_length() < b
    assert 10*2*10**9 <= 19000*(b+1)
    assert (b+1)*n0 >= 24000000256+4 and n0 <= 2000020000
    u = ZZ(deg)
    for j in range(n-1):
        u = u * ((u+1)*(u+2)//2)
    out = n*n*(u+2)+max(deg,3*n)
    assert out.nbits() <= b
    # Integer upper bounds for log2 of every external constant, avoiding k itself.
    logk = (b+1)*(n0+10)
    base = 12+8*logk  # log2(2000*k^8+2)
    L = ZZ(1)<<b
    a = (1<<12)*L**2
    count = (2*L+1)*(L+1)
    dim = (L+1)*(L+2)//2
    assert max(3+184+2+2*count+1+8*46,92+count+4*46,46) <= a
    assert a.nbits() < logk <= (1<<55)
    assert 2*u.nbits()+3 < logk
    assert n*7*a < (ZZ(1)<<(2*b+19))
    assert base < (1<<60)
    c = 7*a
    z = c*n
    uaux = 2*isqrt(int((6*z).nbits()))+3
    assert uaux < 2**15
    nlog = n.bit_length()
    R = base*(22*z+40)
    E = 20*base
    W = (2+c*(nlog+1)*n*n*uaux**2
         +z*(7+3*nlog+2*uaux.bit_length()+4*z.nbits()+4*E))
    m = R+1+2*W
    Q = (7+3*m)*12+1+R
    J = (200*(7+3*m)+200*n*n)*((84*n+94+max(n,10,2000))*530)
    J0 = max(J,Q,2*(14+8*logk+Q+1))
    for t,power in zip([R,W,m,Q,J0],[85,88,90,98,124]):
        assert t.nbits() <= 2*b+power
    # 2^m_exp lower bound on h. Covers all norm and logarithmic margins.
    # log2 chi^-1 + log2(10 count^2) < m_exp, etc.
    m_exp = ZZ(1)<<(2*b+124)
    assert max(logk+2*count.nbits()+10, (b+1)*10**17+2, J0) < m_exp
    assert 2**(128-124) >= 2   # log2 H = 2^(16 m_exp)
    assert 10000*4 < 2**16 and m_exp >= 16
    assert dim < count <= 4*L**2
    print('n', n, 'b', b, 'n0', n0, 'restored bits', out.nbits(),
          'logk', logk, 'log2 log2 upper bits as offsets from 2b',
          [v.nbits()-2*b for v in [R,W,m,Q,J0]], 'seed', 2*b+128)


def indices(d):
    return [(i,j,d-i-j) for i in range(d+1) for j in range(d-i+1)]


def add(a,b):
    return tuple(x+y for x,y in zip(a,b))


def moment(d):
    I = indices(d)
    G = [(i,j) for i,j,_ in I]
    ev = matrix(ZZ, [[ZZ(x)**i*ZZ(y)**j for i,j,_ in I] for x,y in G])
    assert ev.det() != 0
    row = {v:sum(ZZ(x)**v[0]*ZZ(y)**v[1] for x,y in G) for v in indices(2*d)}
    H = matrix(ZZ, [[row[add(i,j)] for j in I] for i in I])
    assert H == ev.T*ev and H.det() == ev.det()**2
    return len(I)


def lattice(d):
    # Synthetic squared coordinates, deliberately not assumed to be a box.
    I, A = indices(d), indices(2*d)
    xyz = [ZZ(1000000007)**2,ZZ(374021467)**2,ZZ(894469153)**2]
    def mon(a):
        return xyz[0]**a[0]*xyz[1]**a[1]*xyz[2]**a[2]
    t = ZZ(1000000093)**(8*d)
    mm = vector(ZZ,[mon(a) for a in A])
    inv = mm[0].inverse_mod(t)
    # First coordinate a unit. Basis for Z*mm + t*Z^l.
    N = len(A)
    Z = matrix.identity(ZZ,N)*t
    Z[0] = vector(ZZ,[(x*inv)%t for x in mm])
    assert Z[0,0] == 1
    red = Z.LLL()
    assert abs(red.det()) == t**(N-1)
    for seed in range(1,100):
        c = vector(ZZ,[(i**3+3*seed*i+seed**2)%(len(I)+1) for i in range(N)])
        vec = c*red
        val = dict(zip(A,vec))
        H = matrix(ZZ,[[val[add(i,j)] for j in I] for i in I])
        det = H.det()
        if det:
            break
    assert det
    u = (vec[0]*inv)%t
    w = {a:(val[a]-u*mon(a))//t for a in A}
    assert all(val[a] == u*mon(a)+t*w[a] for a in A)
    for p in (3,5,7,11,101,1009):
        K = GF(p**2, name='a')
        B = H.change_ring(K)
        assert (B.rank() < len(I)) == (det%p == 0)
        # Pick a nonzero form vanishing at the base point modulo p.
        b = vector(K,[K.gen()*(i+2)+i*i+1 for i in range(len(I))])
        b[0] -= sum(b[j]*mon(a) for j,a in enumerate(I))/K(mon(I[0]))
        assert b and sum(b[j]*mon(a) for j,a in enumerate(I)) == 0
        y = B*b
        assert all(y[i] == K(t)*sum(b[j]*w[add(a,h)] for j,h in enumerate(I))
                   for i,a in enumerate(I))
        if det%p:
            assert y != 0
        else:
            z = B.right_kernel().basis()[0]
            assert z != 0 and B*z == 0
    assert (2*H).change_ring(GF(2)).rank() == 0
    print('toy lattice',d,'basis',N,'matrix',H.nrows(),'grid seed',seed,
          'det bits',abs(det).nbits(),'max entry bits',max(abs(v) for v in vec).nbits(),
          'modulus bits',t.nbits())


def witt(p):
    # Check the split into low Delta terms and relation multiples in length 2.
    # X = G^2 Y + Delta, test X_1^2 times a base power. Not the surface section.
    R = PolynomialRing(GF(p),names='g,a,y,b,d,e')
    g,a,y,b,d,e = R.gens()
    h = g**2*y
    j = (g**2)**p*b + 2*g**p*a*y**p
    # Y_1 term in Witt addition, including the carry.
    q = j + e - sum((comb(p,i)//p)*(h**i)*d**(p-i) for i in range(1,p))
    f = (h+d)**(4*p) * q**2
    low,high = R.zero(),R.zero()
    for exp,c in f.dict().items():
        t = R({exp:c})
        if exp[4]+p*exp[5] <= p:
            low += t
        else:
            high += t
    assert low and high and low+high == f
    assert all(a[0] >= 6*p for a in low.dict())
    assert all(p < a[4]+p*a[5] <= 6*p for a in high.dict())
    assert all(sum(i*j for i,j in zip(a,[1,p,1,p,1,p])) <= 18*p for a in f.dict())
    print('toy Witt split p',p,'low/high terms',len(low.dict()),len(high.dict()))


if __name__ == '__main__':
    assert __debug__
    set_random_seed(383)
    check_sources()
    for args in [(11,1950000,10**9,1562,6999950000,12308),
                 (12,10500000,64*10**15,10**12,447968000000000000,2286)]:
        for n0 in [2000020000,args[-1]]:
            schedule(*args[:-1],n0)
    print('moment matrix dimensions', [moment(d) for d in range(1,9)])
    for d in (1,2,3):
        lattice(d)
    for p in [3,5,7]:
        witt(p)
    print('all prime-step checks passed')
