import CuboidRotationIndex
import CuboidSignedResidual

/-!
A saturation criterion for three points on one curve. The arithmetic bridge
from the signed faces, the canonical height and the identification of the
finite quotient with division tests are written in cuboid_shared_index.md.
-/
namespace Cuboid.SharedIndex

theorem signed_cap {L G M h : ℝ} (hh : 2*h ≤ 3*L-G+4)
    (ht : 12*L+43 < 10*M+4*G) : h < 10*((M-8/3)/8) := by linarith

theorem smaller_cap {L G M h : ℝ} (hh : 2*h ≤ 3*L-G+4)
    (ht : 12*L+38 < 8*M+4*G) : h < 8*((M-8/3)/8) := by linarith

theorem exceptional {L B G M : ℝ} (h : 100 ≤ B) (hl : L ≤ B)
    (hg : 6747*B < 10000*G) (hm : 11206*B < 10000*M) :
    12*L+43 < 10*M+4*G := by linarith

theorem exceptional_rotation {L B M : ℝ} (h : 100 ≤ B) (hl : L ≤ B)
    (hm : 8048*B-30000 ≤ 10000*M) :
    6*L+46 < 15*M ∧ 2*(L+1)/3+8/3 < M := by constructor <;> linarith

-- Units throughout the lattice calculation are the nontorsion height floor.
def Q (a b c u v w i j k : ℝ) : ℝ :=
  a*i^2+b*j^2+c*k^2+2*(u*i*j+v*i*k+w*j*k)

theorem three_sparse {a b c u v w : ℝ}
    (hx : Q a b c u v w 1 1 1 < 10)
    (hy : Q a b c u v w 1 1 (-1) < 10) (hc : 1 ≤ c) :
    Q a b c u v w 1 1 0 < 9 := by
  unfold Q at *
  linarith

theorem three_full {s t : ℝ} (hs : s < 10)
    (he : s = 9*t) (hk : 2 ≤ t) : False := by linarith

/-- Sum of squares of the positive half of the centered residues, times 6. -/
theorem sq_sum (n : ℕ) : 6 * (∑ i ∈ Finset.range (n+1), i^2) =
    n*(n+1)*(2*n+1) := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, mul_add, ih]
    ring

theorem variance {p n : ℝ} (h : p = 2*n+1) :
    2*n*(n+1)*(2*n+1)*12 = 6*(p-1)*p*(p+1) := by rw [h]; ring

theorem score_identity (t u v w d x y z : ℝ) :
    (t+2*(u+v+w))*(d+x+y+z) + (t+2*(u-v-w))*(d+x-y-z) +
    (t+2*(v-u-w))*(d+y-x-z) + (t+2*(w-u-v))*(d+z-x-y) =
    4*(t*d+2*(u*x+v*y+w*z)) := by ring

theorem score_bounds {d x y z : ℝ} (h0 : 0 ≤ 3*d+2*(x+y+z))
    (hx : -d ≤ x) (hy : -d ≤ y) (hz : -d ≤ z) :
    -d/2 ≤ d+x+y+z ∧ 0 ≤ (d+x+y+z)+(d+x-y-z) ∧
    0 ≤ (d+x+y+z)+(d+y-x-z) ∧ 0 ≤ (d+x+y+z)+(d+z-x-y) := by
  refine ⟨?_,?_,?_,?_⟩ <;> linarith

theorem weighted {a b c d r s t u V : ℝ}
    (ha : 0 ≤ a ∧ a < 10) (hb : b < 10) (hc : c < 10) (hd : d < 10)
    (hr : -V/2 ≤ r) (hs : 0 ≤ s) (ht : 0 ≤ t) (hu : 0 ≤ u)
    (hv : r+s+t+u = 4*V) (hp : 0 < V) :
    a*r+b*s+c*t+d*u < 45*V := by
  by_cases h : 0 ≤ r
  · nlinarith [mul_le_mul_of_nonneg_right ha.2.le h,
      mul_le_mul_of_nonneg_right hb.le hs, mul_le_mul_of_nonneg_right hc.le ht,
      mul_le_mul_of_nonneg_right hd.le hu]
  · have hst : s+t+u > 0 := by linarith
    have h' : b*s+c*t+d*u < 10*(s+t+u) := by
      rcases lt_or_ge 0 s with h1|h1
      · nlinarith [mul_lt_mul_of_pos_right hb h1,
          mul_le_mul_of_nonneg_right hc.le ht, mul_le_mul_of_nonneg_right hd.le hu]
      rcases lt_or_ge 0 t with h2|h2
      · nlinarith [mul_lt_mul_of_pos_right hc h2,
          mul_le_mul_of_nonneg_right hb.le hs, mul_le_mul_of_nonneg_right hd.le hu]
      nlinarith [mul_lt_mul_of_pos_right hd (show 0 < u by linarith),
        mul_le_mul_of_nonneg_right hb.le hs, mul_le_mul_of_nonneg_right hc.le ht]
    nlinarith [mul_nonpos_of_nonneg_of_nonpos ha.1 (le_of_not_ge h)]

theorem large_prime {p V : ℝ} (hp : 17 ≤ p) (hv : 12*p*V = p+1) :
    45*V < 4 := by
  by_contra! h
  nlinarith [mul_le_mul_of_nonneg_left h (show 0 ≤ p by linarith)]

theorem small_prime {p V : ℝ} (hp : 5 ≤ p) (hv : 12*p*V = p+1) :
    10*V ≤ 1 := by
  by_contra! h
  nlinarith [mul_lt_mul_of_pos_left h (show 0 < p by linarith)]

def centered (p n : ℕ) : ℤ := (↑((n+p/2)%p) : ℤ) - ↑(p/2)

def weightTest (p : ℕ) : Bool :=
  (List.range (p-1)).all fun a =>
    (List.range (p-1)).all fun b =>
      let s := ((List.range p).map fun i =>
        (centered p i + centered p ((a+1)*i) + centered p ((b+1)*i))^2).sum
      decide ((p:ℤ)*((p:ℤ)^2-1) ≤ 12*s)

set_option maxRecDepth 4096 in
set_option maxHeartbeats 3000000 in
theorem small_scores : weightTest 5 && weightTest 11 && weightTest 13 := by
  decide +kernel

/-- Two representatives in the same cyclic subgroup modulo seven.
    Each cyclic permutation is a multiple modulo 7. -/
theorem seven {a b c u v w : ℝ}
    (h : 4*(a+b+c)-Q a b c u v w 1 1 1 < 30)
    (h1 : 147 ≤ Q a b c u v w 1 2 (-3) + Q a b c u v w 2 (-3) 1 +
        Q a b c u v w (-3) 1 2)
    (h2 : 147 ≤ Q a b c u v w 1 2 4 + Q a b c u v w 2 4 1 +
        Q a b c u v w 4 1 2) : False := by
  unfold Q at *
  linarith

theorem repeated_score {d x : ℝ} (hx : -d ≤ x) :
    d ≤ 5*d+4*x := by linarith

theorem eighth_reduces {a b c : ℕ} (ha : a < 8) (hb : b < 8) (hc : c < 8)
    (h1 : a%4 = 1) (h2 : b%4 = 2) (h3 : c%4 = 0) :
    (a=1 ∨ a=5) ∧ (b=2 ∨ b=6) ∧ (c=0 ∨ c=4) := by omega

theorem two_odd {p c : ℝ} (hp : 2 ≤ p/4) (hc : 2 ≤ c) :
    10 ≤ p+c := by linarith

theorem first_half_cost {a b c : ℝ} (ha : 2 ≤ a/4) (hb : 1 ≤ b)
    (hc : 1 ≤ c) : 10 ≤ a+b+c := by linarith

theorem fourth_cost {a b c u : ℝ} (ha : 4 ≤ a) (hc : 1 ≤ c)
    (hx : 16 ≤ a+4*b+4*u) (hy : 16 ≤ a+4*b-4*u) : 8 ≤ a+b+c := by linarith

theorem no_more_halves {a b c : ℝ} (ha : 4 ≤ a)
    (hb : 4 ≤ a/4+b) (hc : 4 ≤ a/4+c) : 10 ≤ a+b+c := by linarith

theorem two_single {a b c : ℝ} (ha : 4 ≤ a) (hb : 4 ≤ b)
    (hc : 2 ≤ c) : 10 ≤ a+b+c := by linarith

section Divisions
variable {G : Type*} [AddCommGroup G]

/-- The quarter of A+2B gives A/2 congruent to B modulo doubles. -/
theorem quarter_to_half {A B V : G} (h : A + 2 • B = 4 • V) :
    ∃ U : G, A = 2 • U ∧ U+B = 2 • V := by
  use 2 • V - B
  constructor
  · rw [eq_sub_of_add_eq h]
    abel
  · abel

theorem quarter_to_kernel {A B C V : G} (h : A+B+2 • C = 4 • V) :
    ∃ U : G, A+B = 2 • U ∧ U+C = 2 • V := by
  exact quarter_to_half h

theorem plus_minus {A B V : G} (h : A + B = 2 • V) :
    A - B = 2 • (V - B) := by
  rw [eq_sub_of_add_eq h]
  abel

end Divisions

/-- The only sorted magnitudes surviving the small-representative test. -/
def mag (n : ℕ) := min (n%8) (8-n%8)

def survives (a b c : ℕ) : Bool :=
  [1,2,3].all fun i => decide (3 ≤ max (mag (i*a)) (max (mag (i*b)) (mag (i*c))))

theorem eighth_cases : ∀ a b c : Fin 5, a ≤ b → b ≤ c →
    (a.val%2=1 ∨ b.val%2=1 ∨ c.val%2=1) →
    survives a.val b.val c.val = true →
    (a.val=1 ∧ b.val=2 ∧ (c.val=3 ∨ c.val=4)) ∨
    (a.val=2 ∧ b.val=3 ∧ c.val=4) := by decide +kernel

theorem eighth_three {a b c u v w : ℝ}
    (hb : 1 ≤ b) (h1 : a+b+c-2*u < 10) (h2 : a+b+c+2*w < 10)
    (h3 : a+b+c+2*v < 10) (h0 : 3 ≤ a+b+c) (hs : 64 ≤ Q a b c u v w 1 2 3)
    (ht : 64 ≤ Q a b c u v w 3 (-2) 1) : False := by
  unfold Q at *
  linarith

theorem eighth_four {a b c u : ℝ} (ha : 4 ≤ a)
    (hb : 16 ≤ a+4*b-4*u) (hb' : 16 ≤ a+4*b+4*u)
    (hc : 64 ≤ a+4*b+4*u+16*c) : 10 ≤ a+b+c := by linarith

theorem torsion_classes : ∀ a b c e : ZMod 2,
    0=e → b+c=e → a+c=e → a+b=e → a=b ∧ b=c := by decide

/-- A shortest vector has squared length 1. The next two coordinates
    come from a reduced basis in the orthogonal projection. -/
theorem wide_projection {b c w : ℝ} (hb : 3/4 ≤ b) (hc : 15/16 ≤ c)
    (hbc : b ≤ c) (hw : 0 ≤ w) (hw' : 2*w ≤ b) :
    1/2 ≤ b*c-w^2 := by
  have hk : 4*w^2 ≤ b*c := by
    nlinarith [mul_le_mul_of_nonneg_left hbc (show 0 ≤ b by linarith),
      mul_nonneg (sub_nonneg.mpr hw') (show 0 ≤ b+2*w by linarith)]
  nlinarith [mul_nonneg (show 0 ≤ b-3/4 by linarith) (show 0 ≤ c-15/16 by linarith)]

theorem narrow_projection {s t w : ℝ} (hs : 1/4 ≤ s) (hs' : s ≤ 1/2)
    (ht : 1/4 ≤ t) (ht' : t ≤ 1/2) (hw : 0 ≤ w)
    (hm : 1 ≤ (1-s^2)+(1-t^2)-2*w+(1-s-t)^2) :
    1/2 ≤ (1-s^2)*(1-t^2)-w^2 := by
  have h : w ≤ (1-s)*(1-t) := by nlinarith
  have h2 : w^2 ≤ ((1-s)*(1-t))^2 := by
    exact pow_le_pow_left₀ hw h 2
  have hv : 3/4-(s+t)/2 ≤ (1-s)*(1-t) := by
    nlinarith [mul_nonneg (sub_nonneg.mpr hs') (sub_nonneg.mpr ht')]
  have hk := mul_le_mul_of_nonneg_right hv (show 0 ≤ s+t by linarith)
  have hu : 1/2 ≤ 2*(1-s)*(1-t)*(s+t) := by
    nlinarith [mul_nonneg (show 0 ≤ s+t-1/2 by linarith)
      (show 0 ≤ 1-s-t by linarith)]
  linarith only [hu, h2]

theorem signed_mean (f g h : ℝ) :
    (f+g+h)^2 + (f+g-h)^2 + (f-g+h)^2 + (f-g-h)^2 =
    4*(f^2+g^2+h^2) := by ring

theorem trace_144 {L G M t : ℝ} (hL : 1000000 ≤ L)
    (hG : 972*L < 1000*G) (hM : 12444*L < 100000*M)
    (ht : 2*t ≤ 3*L-G+5/3) : t < 65.2*((M-8/3)/8) := by linarith

theorem trace_1024 {L G M t : ℝ} (hL : 1000000 ≤ L)
    (hG : 996*L < 1000*G) (hM : 16075*L < 100000*M)
    (ht : 2*t ≤ 3*L-G+5/3) : t < 49.9*((M-8/3)/8) := by linarith

theorem index_bound {a t i r : ℝ} (ha : 0 < a) (ht : t ≤ r*a)
    (hd : 27*i^2*a^3 ≤ 2*t^3) : 27*i^2 ≤ 2*r^3 := by
  have h : t^3 ≤ (r*a)^3 := (Odd.strictMono_pow (⟨1, by norm_num⟩ : Odd 3)).monotone ht
  apply le_of_mul_le_mul_right _ (pow_pos ha 3)
  linarith only [hd,h]

theorem numerical_indices :
    2*(65.2:ℝ)^3 < 27*144^2 ∧ 2*(49.9:ℝ)^3 < 27*96^2 ∧
    2*(48.05:ℝ)^3 < 27*91^2 ∧ 2*(3*64.1/2:ℝ)^3 < 27*257^2 ∧
    4/(64.1:ℝ)+520/10000000 < 1/16 := by norm_num

end Cuboid.SharedIndex

#print axioms Cuboid.SharedIndex.wide_projection
#print axioms Cuboid.SharedIndex.narrow_projection
#print axioms Cuboid.SharedIndex.signed_mean
#print axioms Cuboid.SharedIndex.trace_144
#print axioms Cuboid.SharedIndex.trace_1024
#print axioms Cuboid.SharedIndex.index_bound
#print axioms Cuboid.SharedIndex.numerical_indices
#print axioms Cuboid.SharedIndex.signed_cap
#print axioms Cuboid.SharedIndex.smaller_cap
#print axioms Cuboid.SharedIndex.exceptional
#print axioms Cuboid.SharedIndex.exceptional_rotation
#print axioms Cuboid.SharedIndex.three_sparse
#print axioms Cuboid.SharedIndex.three_full
#print axioms Cuboid.SharedIndex.sq_sum
#print axioms Cuboid.SharedIndex.variance
#print axioms Cuboid.SharedIndex.score_identity
#print axioms Cuboid.SharedIndex.score_bounds
#print axioms Cuboid.SharedIndex.weighted
#print axioms Cuboid.SharedIndex.large_prime
#print axioms Cuboid.SharedIndex.small_prime
#print axioms Cuboid.SharedIndex.small_scores
#print axioms Cuboid.SharedIndex.seven
#print axioms Cuboid.SharedIndex.repeated_score
#print axioms Cuboid.SharedIndex.fourth_cost
#print axioms Cuboid.SharedIndex.eighth_reduces
#print axioms Cuboid.SharedIndex.two_odd
#print axioms Cuboid.SharedIndex.first_half_cost
#print axioms Cuboid.SharedIndex.no_more_halves
#print axioms Cuboid.SharedIndex.two_single
#print axioms Cuboid.SharedIndex.quarter_to_half
#print axioms Cuboid.SharedIndex.quarter_to_kernel
#print axioms Cuboid.SharedIndex.plus_minus
#print axioms Cuboid.SharedIndex.eighth_cases
#print axioms Cuboid.SharedIndex.eighth_three
#print axioms Cuboid.SharedIndex.eighth_four
#print axioms Cuboid.SharedIndex.torsion_classes
