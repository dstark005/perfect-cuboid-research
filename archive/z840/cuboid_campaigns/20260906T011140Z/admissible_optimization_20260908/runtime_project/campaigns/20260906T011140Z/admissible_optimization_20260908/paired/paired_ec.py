"""Small exact group arithmetic for the isolated paired-coefficient search.

Formula provenance: code/trackC/mw_enum.py and gpu/mwsieve3.py. This module
has no PARI subprocesses, implicit rank discovery, or truncation of generators.
None denotes the elliptic identity, never an unknown point.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from math import isqrt


class Incomplete(RuntimeError):
    pass


def integer(v, name="integer"):
    if type(v) is not int:
        raise ValueError(name + " must be an integer")
    return v


def rational(v):
    if type(v) is int:
        return F(v)
    if not isinstance(v, str) or len(v) > 40000:
        raise ValueError("rational must be a bounded decimal integer or fraction string")
    parts = v.split("/")
    if len(parts) not in (1, 2) or any(not q or not q.lstrip("-").isdigit() or q.count("-") > 1 for q in parts):
        raise ValueError("malformed rational")
    if len(parts) == 2 and int(parts[1]) <= 0:
        raise ValueError("denominator must be positive")
    return F(v)


def parse_point(v):
    if v is None:
        return None
    if not isinstance(v, list) or len(v) != 2:
        raise ValueError("point must be null or [x,y]")
    return tuple(map(rational, v))


def point_json(pt):
    return None if pt is None else list(map(str, pt))


def prime(p):
    return type(p) is int and p >= 2 and all(p % d for d in range(2, isqrt(p) + 1))


@dataclass(frozen=True)
class Curve:
    a2: int
    a4: int
    a6: int = 0

    @property
    def discriminant(self):
        b,c,d = self.a2,self.a4,self.a6
        return 16*(b*b*c*c-4*c*c*c-4*b*b*b*d-27*d*d+18*b*c*d)

    def on(self, pt, p=None):
        if pt is None:
            return True
        x,y = pt
        v = y*y-x*x*x-self.a2*x*x-self.a4*x-self.a6
        return v == 0 if p is None else v % p == 0

    def add(self, left, right, p=None, max_bits=65536):
        if left is None:
            answer = right
        elif right is None:
            answer = left
        else:
            x,y = left; u,v = right
            zero = lambda q: q == 0 if p is None else q % p == 0
            if zero(x-u):
                if zero(y+v):
                    return None
                numerator,denominator = 3*x*x+2*self.a2*x+self.a4,2*y
            else:
                numerator,denominator = v-y,u-x
            slope = F(numerator)/denominator if p is None else numerator*pow(denominator % p,-1,p) % p
            xx = slope*slope-self.a2-x-u
            yy = slope*(x-xx)-y
            answer = (xx,yy) if p is None else (xx % p,yy % p)
        if p is None and answer is not None:
            answer = tuple(map(F,answer))
            if any(max(abs(q.numerator).bit_length(),q.denominator.bit_length()) > max_bits for q in answer):
                raise Incomplete("exact coordinate bit limit")
        return answer

    def mul(self, pt, n, p=None, max_bits=65536):
        if n < 0:
            pt = None if pt is None else (pt[0],-pt[1] if p is None else -pt[1] % p)
            n = -n
        result = None
        while n:
            if n & 1:
                result = self.add(result,pt,p,max_bits)
            n >>= 1
            if n:
                pt = self.add(pt,pt,p,max_bits)
        return result

    def linear(self, offset, generators, coefficients, max_bits=65536):
        if len(generators) != len(coefficients):
            raise ValueError("coefficient dimension mismatch")
        pt = offset
        for g,k in zip(generators,coefficients):
            pt = self.add(pt,self.mul(g,k,max_bits=max_bits),max_bits=max_bits)
        if not self.on(pt):
            raise ArithmeticError("exact group result off curve")
        return pt

    def reduce(self, pt, p):
        if self.discriminant % p == 0:
            raise ValueError("bad reduction")
        if pt is None:
            return None
        x,y = map(F,pt)
        if x.denominator % p == 0 or y.denominator % p == 0:
            # An on-curve rational point on a good integral Weierstrass model
            # with a nonintegral affine coordinate reduces to the identity.
            return None
        answer = (x.numerator*pow(x.denominator,-1,p) % p,
                  y.numerator*pow(y.denominator,-1,p) % p)
        if not self.on(answer,p):
            raise ArithmeticError("reduced point off curve")
        return answer

    def cycle(self, pt, p):
        result = [None]
        q = self.add(None,pt,p)
        bound = p+1+isqrt(4*p)
        while q is not None:
            if len(result) > bound:
                raise ArithmeticError("point order exceeds Hasse bound")
            result.append(q)
            q = self.add(q,pt,p)
        return result
