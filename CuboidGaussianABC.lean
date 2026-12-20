import CuboidShortLattice
import GaussianTwists
import Mathlib.RingTheory.Radical.Basic

/-!
The Gaussian specialization. The analytic abc input, comparison between
places and norms, descent on the elliptic curves and height comparisons
are external. All heights in the numerical implications are in bits.
-/
namespace Cuboid.GaussianABC
open UniqueFactorizationMonoid

theorem six_factors {K : Type*} [Field K]
    (U V r s t a b c : K) (hv : V ≠ 0)
    (h₁ : r * (2 * (U / V)) = a^2)
    (h₂ : s * (1 - (U / V)^2) = b^2)
    (h₃ : t * (1 + (U / V)^2) = c^2) :
    (r*s*t) * (2*U*V*(V^4-U^4)) = (a*b*c*V^3)^2 := by
  rw [mul_pow, mul_pow, mul_pow, ← h₁, ← h₂, ← h₃]
  field_simp
  ring

theorem radical_divisor {R : Type*} [CommMonoidWithZero R]
    [NormalizationMonoid R] [UniqueFactorizationMonoid R] {F w ρ : R}
    (h : ρ * F = w^2) (hw : w^2 ≠ 0) : radical F ∣ w := by
  have hd : F ∣ w^2 := h ▸ dvd_mul_left F ρ
  have he := radical_dvd_radical hd hw
  rw [radical_pow w (by decide : (2 : ℕ) ≠ 0)] at he
  exact he.trans radical_dvd_self

theorem norm_comparison {R : Type*} [CommMonoidWithZero R]
    [NormalizationMonoid R] [UniqueFactorizationMonoid R] {F w ρ : R}
    (h : ρ * F = w^2) (hw : w^2 ≠ 0) (N : R →* ℕ)
    (hn : 0 < N w) {A : ℕ} (ha : N ρ * N F = A^2) :
    N (radical F) ≤ A := by
  have hd := map_dvd N (radical_divisor h hw)
  have he := congrArg N h
  rw [map_mul, map_pow, ha] at he
  have hl : N w ≤ A := by nlinarith
  exact (Nat.le_of_dvd hn hd).trans hl

theorem norm_identities {R : Type*} [CommRing R] (a b c d : R) :
    let u := a^2+b^2
    let v := c^2+d^2
    let y := 2*(a*c+b*d)
    let z := 2*(b*c-a*d)
    4*u*v = y^2+z^2 ∧
    (c^2-d^2-(a^2-b^2))^2+(2*c*d-2*a*b)^2 = (u+v)^2-y^2 ∧
    (c^2-d^2+(a^2-b^2))^2+(2*c*d+2*a*b)^2 = (u+v)^2-z^2 := by
  dsimp
  constructor
  · ring
  constructor <;> ring

theorem split_content (a b c d : ℕ) (hac : min a c = 0) (hbd : min b d = 0) :
    min (a+c) (b+d) = min (a+d) (b+c) + min (a+b) (c+d) := by omega

theorem cost {B C r s t : ℝ} (hB : 0 ≤ B) (hC : 1000 ≤ C)
    (hBC : B ≤ C) (hs' : s ≤ C) (hr : r ≤ 1)
    (ht : 1/2 ≤ t) : B*r + C*s ≤ (8*C^2)*t ∧ 100000*(8*C^2) ≤ C^4 := by
  have hb := mul_le_mul_of_nonneg_left hr hB
  have hc := mul_le_mul_of_nonneg_left hs' (show 0 ≤ C by linarith)
  have hq : 1000000 ≤ C^2 := by nlinarith
  constructor
  · nlinarith [mul_le_mul_of_nonneg_left ht (sq_nonneg C)]
  · nlinarith [mul_le_mul_of_nonneg_right hq (sq_nonneg C)]

theorem fourfold (a : ℕ) : (2 : ℕ)^(2^(a+2)) = (2^(2^a))^4 := by
  rw [pow_add, pow_mul]
  rfl

/-- L = log₂ D, d = log₂ scale, W = log₂ λ, K = additive abc cost.
The slope is (p+1)/p. Retaining the scale costs nothing for p ≥ 4. -/
theorem growth {L d W K h rad p : ℝ} (hp : 4 ≤ p)
    (hd : 0 ≤ d) (hl : 2*(L+d-1) ≤ h) (hr : 2*rad ≤ 3*(L+d)+W+1)
    (habc : p*h ≤ (p+1)*rad + p*K) :
    (p-3)*L ≤ (p+1)*W + (5*p+1) + 2*p*K := by
  have ha := mul_le_mul_of_nonneg_left hl (show 0 ≤ p by linarith)
  have hb := mul_le_mul_of_nonneg_left hr (show 0 ≤ p+1 by linarith)
  linarith only [ha,hb,habc,mul_nonneg (sub_nonneg.mpr (show 3 ≤ p by linarith)) hd]

theorem slopes {L W K : ℝ} (hk : 1 ≤ K) (hl : 100000*K ≤ L)
    (h : 52*L ≤ 56*W + 276 + 110*K) : 926*L < 1000*W := by
  linarith

theorem dependent_contradiction {L W K u k : ℝ} (hk : 1 ≤ K) (hl : 100000*K ≤ L)
    (hu : W ≤ 3*u) (h : k*(u-2/3) ≤ L+1)
    (cases : (k ≥ 5 ∧ 7*L ≤ 11*W+51+20*K) ∨
             (k ≥ 13 ∧ 2*L ≤ 6*W+26+10*K) ∨
             (k ≥ 17 ∧ L ≤ 5*W+21+8*K)) : False := by
  rcases cases with ⟨hlow, hg⟩ | ⟨hlow, hg⟩ | ⟨hlow, hg⟩ <;>
    have ha : 0 ≤ u-2/3 := by linarith
  all_goals linarith [mul_le_mul_of_nonneg_right hlow ha]

theorem parity_floor (a b : ℕ) (hb : 0 < b) (ha : b < a) :
    5 ≤ a^2+b^2 ∧ (a%2 = 1 → b%2 = 1 → 10 ≤ a^2+b^2) := by
  constructor
  · nlinarith
  · intro h g
    have he : 3 ≤ a := by omega
    nlinarith

theorem large_labels {L W A B C : ℝ} (hl : 100000 ≤ L) (hg : 926*L < 1000*W)
    (hab : A ≤ B) (hbc : B ≤ C) (hp : W ≤ A+B) (ht : 2*W ≤ A+B+C) :
    463*L < 1000*B ∧ 617*L < 1000*C := by
  constructor <;> linarith

theorem point_floor {L M t u : ℝ} (hl : 100000 ≤ L) (hm : 463*L < 1000*M)
    (ht : M ≤ 8*t+8/3) (hu : M ≤ 4*u+4/3) :
    289*(L+1) < 5000*t ∧ 289*(L+1) < 2500*u ∧
    (617*L < 1000*M → 74*(L+1) < 1000*t) := by
  refine ⟨?_, ?_, fun _ => ?_⟩ <;> linarith

theorem index_bound {T t I : ℝ} (hT : 0 < T)
    (ht : 289*T < 5000*t) (hi : 3*t^2*I^2 ≤ T^2) : I < 10 := by
  by_contra! e
  have hs : (289*T)^2 < (5000*t)^2 := by
    exact pow_lt_pow_left₀ ht (by positivity) (by decide)
  have he : 100 ≤ I^2 := by nlinarith
  nlinarith [mul_le_mul_of_nonneg_left he (sq_nonneg t)]

theorem index_largest {T t I : ℝ} (hT : 0 < T)
    (ht : 74*T < 1000*t) (hi : 3*t^2*I^2 ≤ T^2) : I < 8 := by
  by_contra! e
  have hs : (74*T)^2 < (1000*t)^2 := by
    exact pow_lt_pow_left₀ ht (by positivity) (by decide)
  have he : 64 ≤ I^2 := by nlinarith
  nlinarith [mul_le_mul_of_nonneg_left he (sq_nonneg t)]

theorem no_three {T t u : ℝ} (hT : 0 < T)
    (ht : 289*T < 5000*t) (hu : 289*T < 2500*u) : T < 9*u ∧ 2*T < 36*t := by
  constructor <;> linarith

theorem allowed_indices (I : ℕ) (h : 0 < I) (hi : I < 10) (he : I%2 = 0)
    (h3 : I%3 ≠ 0) : (I = 2 ∨ I = 4 ∨ I = 8) ∧ (I < 8 → I = 2 ∨ I = 4) := by
  omega

theorem short_pair_obstruction {T t u : ℝ} (hT : 0 < T)
    (ht : 289*T < 5000*t) (hu : 289*T < 2500*u) : T < 65*t ∧ 2*T < 65*u := by
  constructor <;> linarith

section Reductions
variable {A : Type*} [AddCommGroup A]

theorem mixed_reduction {P Q : A} (hp : P+P=0) (hq : Q+Q=0) (a b : ℤ) :
    (2*a+1) • P + (2*b) • Q = P := by
  rw [add_smul, one_zsmul, mul_comm 2 a, mul_comm 2 b, mul_smul, mul_smul,
    two_zsmul, two_zsmul, hp, hq, smul_zero, smul_zero, zero_add, add_zero]

theorem odd_reduction {P Q : A} (hp : P+P=0) (hq : Q+Q=0) (a b : ℤ) :
    (2*a+1) • P + (2*b+1) • Q = P+Q := by
  rw [add_smul (2*b) 1, one_zsmul, ← add_assoc, mixed_reduction hp hq]

theorem change_parity {P Q R : A} {a b c d : ℤ}
    (hp : P = (2*a) • R) (hq : Q = (2*b+1) • R)
    (h : (2*c) • P + (2*d+1) • Q = R) :
    (2*(c+b)+1) • P + (2*(d-a)+1) • Q = R := by
  rw [hp,hq] at h ⊢
  simp only [smul_smul, ← add_smul] at h ⊢
  convert h using 2
  ring

end Reductions

/-- G is the log of the full odd gcd product. d and e are the logs of the
opposite gcds (x,D) and (y,z). a and b are upper bounds on the bit heights
of the normalized abscissa of a mixed and an odd-odd combination. -/
theorem parity_bounds {G d e a b : ℝ} (hd : 0 ≤ d) (he : 0 ≤ e)
    (hm : G+d-e ≤ 2*a) (he' : e ≤ a)
    (ho : G+e-d ≤ b) (hd' : 2*d ≤ b) :
    G ≤ 3*a ∧ 2*G ≤ 3*b ∧ 4*G ≤ 3*(a+b) := by
  constructor
  · linarith
  constructor <;> linarith

theorem dependent_height {G u n k : ℝ} (hu : 0 ≤ u)
    (hc : (2*k ≤ n ∧ G ≤ 3*(2*u+2/3)) ∨ (k ≤ n ∧ 2*G ≤ 3*(2*u+2/3))) (hk : 0 ≤ k) :
    k*(G/3-2/3) ≤ n*u := by
  rcases hc with ⟨hn,h⟩ | ⟨hn,h⟩ <;>
    linarith [mul_le_mul_of_nonneg_right hn hu, mul_le_mul_of_nonneg_left h hk]

theorem mixed_floor {G L t : ℝ} (hl : 100000 ≤ L) (hg : 926*L < 1000*G)
    (hm : G ≤ 3*(2*t+2/3)) : 3*(L+1) < 20*t := by linarith

theorem short_coefficients {x z y r s a b T : ℝ}
    (hx : 0 < x) (ht : 3*T < 20*x)
    (h : ShortLattice.norm x z y r (-b)+ShortLattice.norm x z y s a ≤ T)
    (lo : 3*x^2 ≤ 4*ShortLattice.areaSq x z y) :
    a^2+b^2 < 9 := by
  have e := mul_le_mul_of_nonneg_right lo (show 0 ≤ a^2+b^2 by positivity)
  have e' := mul_le_mul_of_nonneg_left h (show 0 ≤ 4*x by positivity)
  have h₁ : 3*x^2*(a^2+b^2) ≤ 4*x*T := by
    linarith only [e,e',ShortLattice.change_basis x z y r s a b,
      sq_nonneg (2*x*r-2*z*b),sq_nonneg (2*x*s+2*z*a)]
  apply lt_of_mul_lt_mul_left _ (show 0 ≤ 3*x^2 by positivity)
  nlinarith only [h₁, mul_lt_mul_of_pos_left ht hx, sq_pos_of_pos hx]

theorem coefficient_list (a b : ℕ) (h : b ≤ a) (hp : a.Coprime b)
    (hh : a^2+b^2 < 9) : (a = 1 ∧ b ≤ 1) ∨ (a = 2 ∧ b = 1) := by
  have ha : a ≤ 2 := by nlinarith
  have hb : b ≤ 2 := h.trans ha
  by_contra e
  have s : (a=0 ∧ b=0) ∨ (a=2 ∧ b=0) ∨ (a=2 ∧ b=2) := by omega
  rcases s with ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ <;> exact absurd hp (by decide)

theorem exclude_two_one {L G t u w : ℝ} (hl : 100000 ≤ L) (hg : 926*L < 1000*G)
    (hmin : t ≤ u) (htrace : 3*u-t+2*w ≤ L+1)
    (hjoint : 4*G ≤ 3*((2*t+2/3)+(2*w+2/3))) : False := by linarith

theorem shortest_pair (x y z : ℝ) :
    3*x - ShortLattice.norm x z y 2 1 + 2*ShortLattice.norm x z y 1 1 = x+y := by
  unfold ShortLattice.norm
  ring


/-- A single conditional implication combining the Gaussian height inequality,
the two local parity inequalities and quadratic scaling. Positivity, sign
choice and Bezout normalize a putative cyclic row. No index exclusion is used.
The number field bridge and the local estimates are explicit hypotheses. -/
theorem no_cyclic_row {A : Type*} [AddCommGroup A] (H : A → ℝ)
    {L d W G K h rad : ℝ} (hk : 1 ≤ K) (hl : 100000*K ≤ L)
    (hd : 0 ≤ d) (hw : W ≤ G) (hh : 2*(L+d-1) ≤ h)
    (hr : 2*rad ≤ 3*(L+d)+W+1) (habc : 10*h ≤ 11*rad + 10*K)
    {P Q R : A} (hne : R ≠ 0) (hu : 0 ≤ H R)
    (hscale : ∀ m : ℕ, H ((m:ℤ) • R) = (m:ℝ)^2 * H R)
    (htrace : H P + H Q ≤ L+1)
    (hm : ∀ i j : ℤ, i%2 ≠ j%2 → i • P + j • Q ≠ 0 →
      G ≤ 3*(2*H (i • P + j • Q)+2/3))
    (ho : ∀ i j : ℤ, i%2 = 1 → j%2 = 1 → i • P + j • Q ≠ 0 →
      2*G ≤ 3*(2*H (i • P + j • Q)+2/3))
    {a b : ℕ} (ha : b < a) (hb : 0 < b) (hp : P = (a:ℤ) • R)
    (hq : Q = (b:ℤ) • R) {i j : ℤ} (hij : i*(a:ℤ)+j*(b:ℤ)=1) : False := by
  have habc' := growth (p:=10) (K:=K) (by norm_num) hd hh hr (by linarith)
  have hbz : i • P + j • Q = R := by
    rw [hp,hq,smul_smul,smul_smul,← add_smul,hij,one_smul]
  have hbz' : (i+b) • P + (j-a) • Q = R := by
    rw [hp,hq,smul_smul,smul_smul,← add_smul,
      show (i+b)*(a:ℤ)+(j-a)*(b:ℤ)=1 by linear_combination hij,one_smul]
  have hm' (s t : ℤ) (he : s • P + t • Q = R) (ho' : s%2 ≠ t%2) :
      G ≤ 3*(2*H R+2/3) := by
    simpa only [he] using hm s t ho' (by rwa [he])
  have ho' (s t : ℤ) (he : s • P + t • Q = R) (h1 : s%2 = 1) (h2 : t%2 = 1) :
      2*G ≤ 3*(2*H R+2/3) := by
    simpa only [he] using ho s t h1 h2 (by rwa [he])
  have hpar := congrArg (fun z : ℤ => z%2) hij
  change (i*(a:ℤ)+j*(b:ℤ))%2 = 1%2 at hpar
  rw [Int.add_emod, Int.mul_emod, Int.mul_emod j] at hpar
  have hnorm := parity_floor a b hb ha
  have hlower : 5*(G/3-2/3) ≤ ((a:ℝ)^2+(b:ℝ)^2)*H R := by
    apply dependent_height hu _ (by norm_num)
    by_cases h1 : a%2 = 1 ∧ b%2 = 1
    · left
      constructor
      · norm_num
        exact_mod_cast hnorm.2 h1.1 h1.2
      · apply hm' i j hbz
        have ea : (a:ℤ)%2 = 1 := by omega
        have eb : (b:ℤ)%2 = 1 := by omega
        rw [ea,eb,mul_one,mul_one] at hpar
        omega
    · right
      refine ⟨by exact_mod_cast hnorm.1, ?_⟩
      have hn : (i%2 = 1 ∧ j%2 = 1) ∨ ((i+b)%2 = 1 ∧ (j-a)%2 = 1) := by
        rcases (show (a:ℤ)%2 = 0 ∨ (a:ℤ)%2 = 1 by omega) with e|e <;>
          rcases (show (b:ℤ)%2 = 0 ∨ (b:ℤ)%2 = 1 by omega) with f|f <;>
          simp only [e,f,mul_one,mul_zero] at hpar <;> omega
      rcases hn with ⟨s,t⟩|⟨s,t⟩
      · exact ho' i j hbz s t
      · exact ho' _ _ hbz' s t
  rw [hp,hq,hscale,hscale,← add_mul] at htrace
  exact dependent_contradiction (W:=W) (k:=5) (u:=G/3) hk hl (by linarith)
    (hlower.trans htrace) (Or.inl ⟨le_rfl,by linarith⟩)

end Cuboid.GaussianABC

#print axioms Cuboid.GaussianABC.no_cyclic_row

#print axioms Cuboid.GaussianABC.six_factors
#print axioms Cuboid.GaussianABC.radical_divisor
#print axioms Cuboid.GaussianABC.norm_comparison
#print axioms Cuboid.GaussianABC.norm_identities
#print axioms Cuboid.GaussianABC.split_content
#print axioms Cuboid.GaussianABC.cost
#print axioms Cuboid.GaussianABC.fourfold
#print axioms Cuboid.GaussianABC.growth
#print axioms Cuboid.GaussianABC.slopes
#print axioms Cuboid.GaussianABC.dependent_contradiction
#print axioms Cuboid.GaussianABC.parity_floor
#print axioms Cuboid.GaussianABC.large_labels
#print axioms Cuboid.GaussianABC.point_floor
#print axioms Cuboid.GaussianABC.index_bound
#print axioms Cuboid.GaussianABC.index_largest
#print axioms Cuboid.GaussianABC.no_three
#print axioms Cuboid.GaussianABC.allowed_indices
#print axioms Cuboid.GaussianABC.short_pair_obstruction
#print axioms Cuboid.GaussianABC.mixed_reduction
#print axioms Cuboid.GaussianABC.odd_reduction
#print axioms Cuboid.GaussianABC.change_parity
#print axioms Cuboid.GaussianABC.parity_bounds
#print axioms Cuboid.GaussianABC.dependent_height
#print axioms Cuboid.GaussianABC.mixed_floor
#print axioms Cuboid.GaussianABC.short_coefficients
#print axioms Cuboid.GaussianABC.coefficient_list
#print axioms Cuboid.GaussianABC.exclude_two_one
#print axioms Cuboid.GaussianABC.shortest_pair
