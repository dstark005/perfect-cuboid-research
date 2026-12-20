import CuboidSurvivorCount

/-!
A cover by two families of elliptic curves. The link from primitive triangles
to Euclid parameters, the lattice packing theorem and the analytic height
inputs are documented in research/cuboid_power_cover.md.
-/

namespace Cuboid.PowerCover

/-- Cross-factor a common divisor of two products. No coprimality is needed. -/
theorem cross_product {m x D y z : ℕ} (h : m ∣ x*D) (k : m ∣ y*z) :
    m ∣ (x.gcd y * x.gcd z) * (D.gcd y * D.gcd z) := by
  obtain ⟨a,b,ha,hb,rfl⟩ := Nat.dvd_mul.mp h
  have f : ∀ {s t : ℕ}, s ∣ t → s ∣ y*z → s ∣ t.gcd y * t.gcd z := by
    intro s t hs hd
    obtain ⟨i,j,hi,hj,rfl⟩ := Nat.dvd_mul.mp hd
    exact Nat.mul_dvd_mul (Nat.dvd_gcd (dvd_trans (dvd_mul_right i j) hs) hi)
      (Nat.dvd_gcd (dvd_trans (dvd_mul_left j i) hs) hj)
  exact Nat.mul_dvd_mul (f ha (dvd_trans (dvd_mul_right a b) k))
    (f hb (dvd_trans (dvd_mul_left b a) k))

/-- Both integer numerators are m times squares. -/
theorem cosine_support {m x D y z a b : ℕ} (ho : Odd m)
    (prod : (m*a^2)*(m*b^2) = (x*D)^2) (diff : m*a^2 = m*b^2 + 2*(y*z)) :
    m ∣ (x.gcd y * x.gcd z) * (D.gcd y * D.gcd z) := by
  have h : m ∣ x*D := by
    apply (Nat.pow_dvd_pow_iff (by decide : 2 ≠ 0)).mp
    rw [← prod, sq m]
    exact Nat.mul_dvd_mul (dvd_mul_right _ _) (dvd_mul_right _ _)
  have k : m ∣ y*z := by
    apply (Nat.coprime_two_right.mpr ho).dvd_of_dvd_mul_left
    apply (Nat.dvd_add_iff_right (dvd_mul_right m (b^2))).mpr
    rw [← diff]
    exact dvd_mul_right _ _
  exact cross_product h k

theorem branch {m x D y z T : ℕ}
    (hp : 0 < (x.gcd y * x.gcd z) * (D.gcd y * D.gcd z))
    (h : m ∣ (x.gcd y * x.gcd z) * (D.gcd y * D.gcd z)) :
    m ≤ T^4 ∨ T < x.gcd y ∨ T < x.gcd z ∨ T < D.gcd y ∨ T < D.gcd z := by
  by_cases xy : T < x.gcd y
  · exact Or.inr (Or.inl xy)
  by_cases xz : T < x.gcd z
  · exact Or.inr (Or.inr (Or.inl xz))
  by_cases dy : T < D.gcd y
  · exact Or.inr (Or.inr (Or.inr (Or.inl dy)))
  by_cases dz : T < D.gcd z
  · exact Or.inr (Or.inr (Or.inr (Or.inr dz)))
  left
  apply le_trans (Nat.le_of_dvd hp h)
  rw [show T^4 = (T*T)*(T*T) by ring]
  exact Nat.mul_le_mul (Nat.mul_le_mul (le_of_not_gt xy) (le_of_not_gt xz))
    (Nat.mul_le_mul (le_of_not_gt dy) (le_of_not_gt dz))

/-- Face-leg branch. X is the squared body in units of the common divisor. -/
theorem face_cubic {R : Type*} [CommRing R] {a b t g k : R}
    (hg : t^2-a^2 = g^2) (hk : t^2-b^2 = k^2) :
    (t*g*k)^2 = t^2*(t^2-a^2)*(t^2-b^2) := by rw [hg,hk]; ring

/-- Body-leg branch. X is minus the square of the other leg in these units. -/
theorem body_cubic {R : Type*} [CommRing R] {a b z g k : R}
    (hg : z^2+a^2 = g^2) (hk : b^2-z^2 = k^2) :
    (z*g*k)^2 = (-z^2)*(-z^2-a^2)*(-z^2+b^2) := by
  rw [show -z^2-a^2 = -(z^2+a^2) by ring, show -z^2+b^2=b^2-z^2 by ring, hg,hk]
  ring

theorem twist_cubic {R : Type*} [CommRing R] {m i s t : R}
    (hs : s^2 = m*i) (ht : t^2 = 1-i^2) :
    (m*s*t)^2 = (-m*i)^3 - m^2*(-m*i) := by rw [mul_pow,mul_pow,hs,ht]; ring

theorem decode_pair {R : Type*} [CommRing R] {x y z c v : R}
    (sphere : x^2+y^2+z^2=1) (prod : c*v=x^2) (gap : c-v=2*y*z) :
    (y+z)^2=(1+c)*(1-v) ∧ (y-z)^2=(1-c)*(1+v) := by
  constructor
  · linear_combination sphere + prod - gap
  · linear_combination sphere + prod + gap

theorem triangle_cutoff {g n T H : ℕ} (hg : T < g) (hn : g*n ≤ H) :
    n ≤ H/(T+1) := by
  apply (Nat.le_div_iff_mul_le (by omega)).mpr
  rw [mul_comm]
  exact (Nat.mul_le_mul_right n hg).trans hn

theorem twist_power {T H : ℕ} (h : T^5 ≤ H) : (T^4)^5 ≤ H^4 := by
  rw [← pow_mul, mul_comm 4 5, pow_mul]
  exact Nat.pow_le_pow_left h _

theorem triangle_power {T H : ℕ} (h : H ≤ (T+1)^5) : (H/(T+1))^5 ≤ H^4 := by
  apply Nat.le_of_mul_le_mul_right _ (show 0 < (T+1)^5 by positivity)
  rw [← mul_pow]
  calc
    _ ≤ H^5 := Nat.pow_le_pow_left (Nat.div_mul_le_self _ _) 5
    _ = H^4 * H := by ring
    _ ≤ _ := Nat.mul_le_mul_left _ h

theorem full_cover_count {α ι κ : Type*} [DecidableEq α]
    (rows : Finset α) (twists : Finset ι) (triangles : Finset κ)
    (pair : ι → Finset α) (single : κ → Finset α) (F H T : ℕ)
    (cover : rows ⊆ twists.biUnion pair ∪ triangles.biUnion single)
    (tw : twists.card ≤ T^4) (tr : triangles.card ≤ H/(T+1))
    (hp : ∀ i ∈ twists, (pair i).card ≤ F^2)
    (hs : ∀ j ∈ triangles, (single j).card ≤ F) :
    rows.card ≤ T^4*F^2 + H/(T+1)*F := by
  apply le_trans (Finset.card_le_card cover)
  apply le_trans (Finset.card_union_le _ _)
  apply Nat.add_le_add
  · apply le_trans Finset.card_biUnion_le
    apply le_trans (Finset.sum_le_sum hp)
    simpa using Nat.mul_le_mul_right (F^2) tw
  · apply le_trans Finset.card_biUnion_le
    apply le_trans (Finset.sum_le_sum hs)
    simpa using Nat.mul_le_mul_right F tr

theorem exponent {H T F R : ℕ} (lo : T^5 ≤ H) (hi : H ≤ (T+1)^5) (hf : 0 < F)
    (hr : R ≤ T^4*F^2+H/(T+1)*F) :
    R^5 ≤ 2^5*H^4*F^10 := by
  let M := max (T^4) (H/(T+1))
  have hm : M^5 ≤ H^4 := by
    rcases le_total (T^4) (H/(T+1)) with g|g
    · simpa only [M, max_eq_right g] using triangle_power hi
    · simpa only [M, max_eq_left g] using twist_power lo
  have h : R ≤ 2*M*F^2 := by
    apply hr.trans
    rw [two_mul, add_mul]
    exact Nat.add_le_add (Nat.mul_le_mul_right _ (le_max_left _ _))
      (Nat.mul_le_mul (le_max_right _ _) (by simpa using
        (Nat.pow_le_pow_right hf (by decide : 1 ≤ 2))))
  apply le_trans (Nat.pow_le_pow_left h 5)
  rw [mul_pow, mul_pow, ← pow_mul]
  exact Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ hm)

/-- The rank-packing logarithm, after sorting by the number of odd bad primes.
The hypotheses u,v bound k and k*log(s) in units of L / log L. -/
theorem packing_cost {k s R : ℝ} (r : 1 ≤ R) (u : k ≤ 64*R)
    (v : k*Real.log s ≤ 64*R) :
    3 + 4*k*(40+5*Real.log s) ≤ 12000*R := by
  linarith

theorem global_exponent {L ell : ℝ} (hL : 0 ≤ L) (he : 25000000000 ≤ ell) :
    (4/5:ℝ)*L + 25000*L/ell ≤ (800001/1000000:ℝ)*L := by
  have hp : 0 < ell := by linarith
  rw [← le_sub_iff_add_le', div_le_iff₀ hp]
  nlinarith [mul_le_mul_of_nonneg_left he hL]

/-- The larger index n is at least twice the common divisor d. -/
theorem two_gcd {j n : ℕ} (hj : 0 < j) (h : j < n) :
    2*Nat.gcd n j ≤ n := by
  have g := Nat.gcd_dvd_left n j
  have a := Nat.le_of_dvd hj (Nat.gcd_dvd_right n j)
  have b := Nat.le_of_dvd (show 0 < n-j by omega)
    (Nat.dvd_sub g (Nat.gcd_dvd_right n j))
  omega

theorem index_gap {j n d : ℝ} (hd : 0 ≤ d) (hj : d ≤ j) (hn : 2*d ≤ n) :
    n^2 ≤ 4*(n^2+j^2-4*d^2) := by
  nlinarith [mul_nonneg (sub_nonneg.mpr hn) (show 0 ≤ n+2*d by linarith),
    mul_nonneg (sub_nonneg.mpr hj) (show 0 ≤ j+d by linarith)]

/-- Heights measured in bits. The last hypothesis bounds the cancelled
height via the denominator of 4*d*G. -/
theorem scale_free {j n d g a b c L : ℝ} (hd : 0 ≤ d) (hj : d ≤ j)
    (hn : 2*d ≤ n) (hg : 1 ≤ g)
    (ha : 8*n^2*g-2/3 ≤ a) (hb : 8*j^2*g-2/3 ≤ b)
    (hc : c ≤ 32*d^2*g+2/3) (prod : a+b-c=2*L) :
    n^2 ≤ L+1 := by
  have q := index_gap hd hj hn
  have e := mul_le_mul_of_nonneg_right hg
    (show 0 ≤ n^2+j^2-4*d^2 by nlinarith [sq_nonneg n])
  linarith

theorem checked_index {n : ℕ} (h : n^2 ≤ 250000000000+1) : n ≤ 500000 := by
  by_contra! hi
  have hl := Nat.pow_le_pow_left (show 500001 ≤ n by omega) 2
  norm_num at hl
  omega

theorem gap_control {n j L : ℕ} (h : n^2 ≤ L+1) (hj : j < n) :
    j < Nat.sqrt (L+1) := by
  exact lt_of_lt_of_le hj (Nat.le_sqrt.mpr (by rwa [← sq]))

/-- The support at 3 and 7 in the descent on E_21. -/
theorem avoid_three (a b w : ZMod 3) (hb : b ≠ 0)
    (h : w^2 = (3*a^2+7*b^2)*(3*a^2-7*b^2)) : False := by
  revert a b w
  decide

theorem avoid_seven (a b w : ZMod 7) (hb : b ≠ 0)
    (h : w^2 = (7*a^2+3*b^2)*(7*a^2-3*b^2)) : False := by
  revert a b w
  decide

theorem avoid_two (a b w : ZMod 3) (ha : a ≠ 0)
    (h : a^2+21*b^2 = 2*w^2) : False := by
  revert a b w
  decide

#print axioms scale_free
#print axioms global_exponent
#print axioms avoid_seven
#print axioms cosine_support
#print axioms full_cover_count
#print axioms exponent

end Cuboid.PowerCover
