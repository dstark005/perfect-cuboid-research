# Odd-edge search — facts used by `oddedge.cu` (each with proof)

Setting: a perfect cuboid (x,y,z; a,b,c; d) with x²+y²=a², x²+z²=b², y²+z²=c², x²+y²+z²=d², primitive (gcd of edges 1).

1. **Exactly one edge is odd.** Squares are 0 or 1 mod 4. If two edges of a face were odd, their squares would sum to 2 mod 4, not a square. Each edge shares a face with each other edge, so at most one edge is odd; primitivity forbids all even. Hence the search index x is the unique odd edge and y, z are even; c is even (c² = y²+z²) and d = odd (d² = x²+c²).
2. **Legs of triples with odd leg x ↔ divisor pairs of x².** x²+y²=a² ⟺ (a−y)(a+y)=x². With u=a−y, v=a+y: uv=x², u<v, u≡v (mod 2) (both odd since x is odd), y=(v−u)/2, a=(u+v)/2. Conversely every factorisation x²=uv with u<v, u,v odd gives such y. So S_x := {(v−u)/2 : uv=x², u<v} is exactly the set of positive integers y with x²+y² a square. **y even ⟺ u≡v (mod 4)** (v−u ≡ 0 mod 4).
3. **The body diagonal is automatic.** x²+y²+z² = d² ⟺ x²+c² = d² ⟺ c ∈ S_x (by 2, with c = (v₃−u₃)/2 and d = (u₃+v₃)/2 = c+u₃). Therefore: *a perfect cuboid with odd edge x exists ⟺ there are y,z,c ∈ S_x (even members) with y²+z²=c².* The kernel tests exactly this: the hash of c² (mod 2^64) over S_x is probed with y²+z² (mod 2^64); every probe hit is verified exactly on the CPU (128/256-bit integers), including the full four-square check.
4. **At least two of x,y,z are divisible by 3.** Squares mod 3 are 0,1; a sum of two nonzero squares is 2, not a square. So each of the three face pairs contains a multiple of 3; if only one edge were a multiple of 3, the remaining pair would contain none. Used in production mode as: if 3∤x then 3|y and 3|z.
5. **At least one of x,y,z is divisible by 5.** Squares mod 5 are 0,1,4; nonzero pairs summing to a square are exactly {1,4}. If no edge were a multiple of 5, the three face pairs force x²,y²,z² to be pairwise {1,4}, impossible for three values in {1,4}. Used as: if 5∤x then 5|y or 5|z.
6. **Sizes.** x < 2^47 ⇒ x² < 2^94 and every leg < x²/2 < 2^93: 128-bit exact arithmetic on the GPU suffices (Matson's search used 181-bit precision for the same quantities up to x ≤ 10^14).
7. **Completeness bookkeeping.** An x whose factor list overflows MAXF slots or whose S_x exceeds MAXS members is *flagged* (line "F x") and must be processed exactly on the CPU by the driver before the range is recorded as covered; a range is covered only if the kernel exits 0 with its "searched … in [X0,X1)" line and every flagged x was completed on the CPU.

Published bound being exceeded (Matson, "Results of computer search for a perfect cuboid"): no perfect cuboid with odd edge < 2.5×10¹³ (smallest even side > 5×10¹¹). New territory: odd x ≥ 2.5×10¹³.

## Residue lemmas (proved by exhaustive computation, `oddedge.cu` v2 uses only these)
For q ∈ {3,5,7,9,11,13,16,17,19,23,29,32}, all triples (x,y,z) mod q (x odd for q=16,32) with x²+y², x²+z², y²+z², x²+y²+z² all squares mod q were enumerated:
- q=3: at least two of x,y,z ≡ 0 (if 3∤x then 3|y and 3|z).
- q=5, 7, 11, 19: at least one of x,y,z ≡ 0 (if q∤x then q|y or q|z).  (This re-proves the classical theorems by residues alone.)
- q=16 and 32: both even edges have v₂ ≥ 2, i.e. 4 | y and 4 | z (so u ≡ v mod 8 in the divisor pair). The classical "one edge divisible by 16" is NOT a consequence of residues mod 32 and is not used.
- q=9, 13, 17, 23, 29: no constraint from residues.
Each pair (y,z) tested by the kernel therefore satisfies: 4|y, 4|z; 3|y and 3|z when 3∤x; and for each q ∈ {5,7,11,19} with q∤x, q|y or q|z. The pair loop takes one member from the sublist divisible by the largest such q (as in Butler/Matson) — a strict subset of the necessary conditions, so no cuboid is lost.
