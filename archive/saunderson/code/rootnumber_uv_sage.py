"""rootnumber_uv_sage.py — compute the global root number w(E_uV) for each (m,n).

E_uV quartic:  y^2 = (V2^2 x^2 + 4(U2^2 - V2^2)) (W2^2 x^2 - 4 V2^2),
U2=m^2-n^2, V2=2mn, W2=m^2+n^2.

Build the Weierstrass model via PARI ellfromeqn (exact), wrap in Sage, and read
the global root number E.root_number() (Sage factors the conductor and assembles
local root-number factors — rigorous, no L-ratio, no big stack, ~1GB).

Rigorous significance (OQ3): by the functional equation, w(E)=-1 => L(E,1)=0,
so the L-ratio / rank-0 / Kolyvagin method can NEVER eliminate that fiber. On a
[0,2] fiber (Simon 2-descent gave rank>=0) this forces rank = 1 exactly, so the
fiber is provably NOT rank-0 by any L-ratio route and must be attacked by a
direct Mordell-Weil / 2-covering argument (Track F). Conversely w=+1 is
consistent with rank 0 (the eliminable ones). A clean split of the 328 by w is a
sharp structural answer to "what distinguishes the 968 from the eliminated?".

Usage:  rootnumber_uv_sage.py <inputfile of "m n" lines>
Prints  "m n w cond"  and, at the end, the partition counts.
"""
import sys
from sage.all import *
x = var('x')

def uv_rootnumber(m, n):
    U2 = m*m - n*n
    V2 = 2*m*n
    W2 = m*m + n*n
    f = (V2**2 * x**2 + 4*(U2**2 - V2**2)) * (W2**2 * x**2 - 4*V2**2)
    # exact quartic -> Weierstrass via PARI ellfromeqn
    eq = "y^2 - " + str(f)
    coeffs = list(pari(eq).ellfromeqn())
    E = EllipticCurve([ZZ(coeffs[0]), ZZ(coeffs[1]), ZZ(coeffs[2]),
                       ZZ(coeffs[3]), ZZ(coeffs[4])])
    w = E.root_number()
    cond = int(E.conductor())
    return w, cond

def main():
    fn = sys.argv[1]
    plus = minus = 0
    rows = []
    for line in open(fn):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m, n = line.split()[:2]
        m, n = int(m), int(n)
        w, cond = uv_rootnumber(m, n)
        # w may be a Sage integer or rational +/-1
        wi = int(w)
        plus += (wi == 1)
        minus += (wi == -1)
        rows.append((m, n, wi, cond))
        print(m, n, wi, cond, flush=True)
    print(f"#TOTAL plus(w=+1)={plus}  minus(w=-1)={minus}  of {len(rows)}", flush=True)

if __name__ == "__main__":
    main()
