"""Find u in Q(X,Y) with F(u)=c4 u^4+c2 u^2+c0 a square in Q(X,Y)/(Y^2-cubic).
Then v = sqrt(F(u)), and (u,v) is the quartic coordinate of the Weierstrass point.
Undetermined coefficients, exact (sympy). (5,2) fiber.
"""
import sympy as sp

c4, c2, c0 = 336400, -502076, -262400
a2, a4, a6 = -502076, 353085440000, -177275725373440000
X = sp.symbols('X')
Y = sp.Symbol('Y')
cubic = X**3 + a2*X**2 + a4*X + a6

def F(f):
    return c4*f**4 + c2*f**2 + c0

def reduce_mod_cubic(expr):
    # reduce a polynomial in Y (over Q(X)) to R0(X) + R1(X)*Y using Y^2 = cubic
    expr = sp.expand(expr)
    # collect powers of Y
    r0 = 0; r1 = 0
    for m in range(0, 9):
        # coefficient of Y^m
        try:
            cm = sp.Poly(sp.expand(expr), Y).nth(m)
        except Exception:
            cm = 0
        if cm == 0:
            continue
        if m % 2 == 0:
            r0 += cm * cubic**(m//2)
        else:
            r1 += cm * cubic**((m-1)//2) * Y
    return sp.expand(r0), sp.expand(r1)

# Ansatz: u = (P + Q*Y) / C, P,Q,C polynomials in X.
# Degrees: try deg P, Q <= 1, C <= 1.
degP = degQ = degC = 1
P = sum(sp.symbols(f'p{i}')*X**i for i in range(degP+1))
Q = sum(sp.symbols(f'q{i}')*X**i for i in range(degQ+1))
C = sum(sp.symbols(f'c{i}')*X**i for i in range(degC+1))
u = (P + Q*Y)/C
num = sp.expand(F(u)*C**4)   # clear denominator: c4(P+QY)^4 + c2(P+QY)^2 C^2 + c0 C^4
r0, r1 = reduce_mod_cubic(num)
# r0, r1 are polynomials in X. We need num = (A + B*Y)^2 for some A,B in Q(X)
# (A+B*Y)^2 = A^2 + B^2*cubic + 2AB*Y  =>  r0 = A^2 + B^2*cubic, r1 = 2AB.
# So r1^2 must equal 4*(r0 - B^2*cubic)*... simpler: r0^2 - r1^2/(4 B^2) ... 
# Instead: (A+BY)^2 - num = 0 => match. Introduce A,B as unknowns but that's circular.
# Key: num is a square iff  r0^2 - (r1^2/4)*... no.
# A square in the quadratic algebra Q(X)[Y]/(Y^2-cubic): element r0+r1 Y is a square
# iff (r0+r1 Y)(r0 - r1 Y) = r0^2 - r1^2*cubic  is a square in Q(X)  (the norm) AND the
# "trace" condition. Actually norm being a square is necessary; for our purpose just
# require the norm r0^2 - r1^2*cubic is a square of a rational function in X, then
# A = sqrt((r0 + sqrt(norm))/2) etc. But cleaner: require r0^2 - r1^2*cubic = D(X)^2
# for some D in Q(X). Then A = (r0+D)/2? No: (A+BY)^2 => norm = A^2 - B^2*cubic^2... 
# Let me just directly solve: find P,Q,C and A,B (functions of X) with
#   r0 = A^2 + B^2*cubic,  r1 = 2 A B.
# Parametrize: let A,B be rational in X. Use A,B with common denominator.
# Simpler numeric route: fix C=1 and solve. Let's first try C=1 (u = P + Q*Y).
print("trying C=1 ansatz...")
