# Test A (askmath_body_diag3.out §6): certified exclusion of (q, beta) pairs from the single-marker families.
# For q = 1 mod 8 (needed in (O)) resp. q = 1 mod 4 ((E)), rho Gaussian prime of norm q, beta >= 5 not a power of 2:
#   (O): n = 8 beta;  (E): n = 4 beta.  Compute the primitive cyclotomic part Phi_n(rho, conj rho) (homogeneous cyclotomic value),
#   partially factor it (trial division up to 10^6 + sympy factorint with limit), and look for a prime r with
#   r not dividing 2 b q, rank of apparition exactly n (U_n = 0 mod r, U_{n/s} != 0 mod r for primes s | n), and v_r(U_n) ODD.
#   Such an r certifies that (q, beta) is impossible in that family ((O-W)/(E-W) violated).
import sys
from math import isqrt, gcd
from sympy import primerange, factorint, cyclotomic_poly, symbols, Poly, primefactors, isprime
SMALLP=list(primerange(2,2000000))
QMIN=int(sys.argv[1]); QMAX=int(sys.argv[2]); BMAX=int(sys.argv[3])
x=symbols('x')
def gprime(p):
    for a in range(1,isqrt(p)+1,2):
        b2=p-a*a; b=isqrt(b2)
        if b*b==b2: return (a,b)
def imul(a,b): return (a[0]*b[0]-a[1]*b[1], a[0]*b[1]+a[1]*b[0])
def ipow(z,n):
    r=(1,0)
    while n:
        if n&1: r=imul(r,z)
        z=imul(z,z); n>>=1
    return r
def lucasU_mod(rho,n,mod):  # U_n mod 'mod' via Gaussian power mod: U_n = Im(rho^n)/b ; compute Im(rho^n) mod (mod*b)
    b=rho[1]; M=mod*b
    def mm(a,c): return ((a[0]*c[0]-a[1]*c[1])%M, (a[0]*c[1]+a[1]*c[0])%M)
    r=(1,0); z=(rho[0]%M,rho[1]%M); k=n
    while k:
        if k&1: r=mm(r,z)
        z=mm(z,z); k>>=1
    im=r[1]
    assert im%b==0
    return (im//b)%mod
def vr(n,r):
    c=0
    while n%r==0: n//=r; c+=1
    return c
def phi_value(rho,n):
    # homogeneous Phi_n(rho, conj rho) = prod over d|n of (rho^d - conj^d)^{mu(n/d)} ... use U_d: Phi_n = prod_{d|n} U_d^{mu(n/d)} (n>1), up to sign
    from sympy import divisors, mobius
    num=1; den=1
    for d in divisors(n):
        Ud=abs(ipow(rho,d)[1]//rho[1]) if d>0 else 1
        mu=mobius(n//d)
        if mu==1: num*=Ud
        elif mu==-1: den*=Ud
    assert num%den==0
    return num//den
def is_pow2(n): return n&(n-1)==0
out=[]
for q in primerange(QMIN,QMAX):
    if q%4!=1: continue
    rho=gprime(q)
    for be in range(5,BMAX+1):
        if is_pow2(be): continue
        for fam,n in (("O",8*be),("E",4*be)):
            if fam=="O" and q%8!=1: continue
            F=phi_value(rho,n)
            # robust partial factorisation: trial division by primes < 2e6, then a guarded sympy attempt on the cofactor
            fac={}; rem=F
            for pr in SMALLP:
                if pr*pr>rem: break
                if rem%pr==0:
                    e=0
                    while rem%pr==0: rem//=pr; e+=1
                    fac[pr]=e
            if rem>1:
                if isprime(rem): fac[rem]=fac.get(rem,0)+1
                else:
                    try:
                        for r0,e0 in factorint(rem, limit=1, use_trial=False, use_rho=True, use_pm1=True, use_ecm=False).items():
                            if isprime(r0): fac[r0]=fac.get(r0,0)+e0
                    except Exception:
                        pass
            cert=None
            for r,e in fac.items():
                if r in (2,3) or (2*rho[1]*q)%r==0: continue
                if e%2==0: continue
                # certify rank n: U_n = 0 mod r and U_{n/s} != 0 mod r for primes s | n
                if lucasU_mod(rho,n,r)!=0: continue
                if all(lucasU_mod(rho,n//s,r)!=0 for s in primefactors(n)):
                    # certify odd valuation in U_n (not just in Phi_n): v_r(U_n) = v_r(Phi_n) for primitive r (r != 2, r not | n?)
                    if vr(F,r)%2==1: cert=(r,e); break
            out.append((q,be,fam,"EXCLUDED r=%d"%cert[0] if cert else "unresolved")); print(out[-1], flush=True)
ex=sum(1 for o in out if o[3].startswith("EXCLUDED")); print("pairs",len(out),"excluded",ex,"unresolved",len(out)-ex)
for o in out:
    if not o[3].startswith("EXCLUDED"): print("  UNRESOLVED",o)
