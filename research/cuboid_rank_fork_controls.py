"""Positive controls with actual coprime Pythagorean legs, no perfect box assumed."""
from math import gcd,prod
from cuboid_rank_fork_verify import assign, factors, split_signs
from cuboid_rank_fork import local, possible


def odd_class(v):
    w=abs(v)
    ans=1 if v>0 else -1
    for p in factors(w):
        if p==2:continue
        b=0
        while w%p==0:
            w//=p
            b+=1
        if b%2:ans*=p
    return ans


def main():
    cnt=pos=large=0
    for M in range(1,551,2):
        for N in range(2,551,2):
            if gcd(M,N)!=1:continue
            o,l=abs(M*M-N*N),2*M*N
            if not all(any(v%p**3==0 for p in factors(v) if p!=2) for v in (o,l)):continue
            ps=sorted(set(factors(l)+factors(o))-{2})
            # Synthetic A with the correct parity of exponents in each
            # gcd and with at least one strict surplus on either leg.
            A=4*(l&-l)
            for p in ps:
                v=o*l
                b=0
                while v%p==0:v//=p;b+=1
                A*=p**(1 if b%2 else 2)
            hyp=factors(M*M+N*N)
            checks={p:split_signs(p) for p in hyp}
            j=(l&-l).bit_length()-1
            # j>=4 is used only by parity and a zero residue mod 8.
            k=j if j<=5 else 4+(j%2)
            target=odd_class(M),odd_class(N)<<(k-1),odd_class(M+N),odd_class(M-N),k
            assert possible(A,ps,hyp)
            assert target in set(local(A,ps,hyp))
            assert target in set(assign(A,ps,checks))
            cnt+=1
            pos+=M>N
            large+=j>5
    print("positive class controls",cnt,"positive Q",pos,"negative Q",cnt-pos,"j greater than five",large)
    assert pos and cnt>pos


if __name__=="__main__":main()
