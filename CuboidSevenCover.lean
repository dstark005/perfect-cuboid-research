import CuboidPowerCover

/-!
Arithmetic steps of the four-sevenths cover and of the cyclic-pair argument.
See research/cuboid_seven_cover.md and research/cuboid_cyclic_pairs.md
for the scope of each lemma and the external inputs.
-/
namespace Cuboid.SevenCover

/-- At an odd prime the four coordinates have valuation vector (a,b,c,d).
An m-bit may only be set across its cut. Primitivity gives two zero
coordinates, so some pair of coordinates has sum zero. -/
theorem local_budget {a b c d x y z : ℕ}
    (prim : a+b=0 ∨ a+c=0 ∨ a+d=0 ∨ b+c=0 ∨ b+d=0 ∨ c+d=0)
    (hx : x ≤ 1) (hy : y ≤ 1) (hz : z ≤ 1)
    (ex : x = 0 ∨ (0 < a+d ∧ 0 < b+c))
    (ey : y = 0 ∨ (0 < b+d ∧ 0 < c+a))
    (ez : z = 0 ∨ (0 < c+d ∧ 0 < a+b)) :
    x+y+z+(a+b+c+d)%2 ≤ a+b+c+d := by
  omega

theorem choose_twist {N x y z H : ℕ} (bound : N*x*y*z ≤ H^4) :
    N^7 ≤ H^4 ∨ x^7 ≤ H^8 ∨ y^7 ≤ H^8 ∨ z^7 ≤ H^8 := by
  by_contra! h
  obtain ⟨hn,hx,hy,hz⟩ := h
  have lt := Nat.mul_lt_mul_of_lt_of_lt
    (Nat.mul_lt_mul_of_lt_of_lt (Nat.mul_lt_mul_of_lt_of_lt hn hx) hy) hz
  have le := Nat.pow_le_pow_left bound 7
  rw [mul_pow, mul_pow, mul_pow] at le
  have bad := lt_of_lt_of_le lt le
  rw [show H^4*H^8*H^8*H^8=(H^4)^7 by ring] at bad
  exact (lt_irrefl _) bad

theorem gaussian_norm {K : Type*} [CommRing K] {s t p q x D k g l : K}
    (a : D+k=l*s*q) (b : D-k=l*t*p) (c : x+g=l*t*q) (e : g-x=l*s*p) :
    4*(D^2+x^2)=l^2*(s^2+t^2)*(p^2+q^2) := by
  have hd : 2*D = l*(s*q+t*p) := by linear_combination a+b
  have hx : 2*x = l*(t*q-s*p) := by linear_combination c-e
  rw [show 4*(D^2+x^2)=(2*D)^2+(2*x)^2 by ring, hd,hx]
  ring

theorem small_norm {A B H : ℕ} (h : A*B ≤ 8*H^2) : A ≤ 3*H ∨ B ≤ 3*H := by
  by_contra! b
  have z := (Nat.mul_lt_mul_of_lt_of_lt b.1 b.2).trans_le h
  nlinarith

/-- Coordinates of a primitive vector constrained by one of the four forms. -/
theorem determinant_forms (s t u v : ℤ) :
    (s+t)*v-t*(u+v) = s*v-t*u ∧
    (s-t)*v-t*(u-v) = s*v-t*u := by constructor <;> ring

theorem recover_rows {K : Type*} [CommRing K] {x y z c v : K}
    (body : x+y+z=1) (edge : c*v=x) (cross : (c-v)^2=4*y*z) :
    (1-y)*(1-z)=x+y*z ∧
    4*(y^2-(1-c*v)*y)+(c-v)^2=0 ∧
    4*(z^2-(1-c*v)*z)+(c-v)^2=0 := by
  constructor
  · linear_combination -body
  constructor
  · linear_combination 4*y*body + 4*y*edge + cross
  · linear_combination 4*z*body + 4*z*edge + cross

/-- A shell close to a zero of one form must be correspondingly narrow. -/
theorem narrow {p q r : ℕ} (ha : r ≤ q) (hb : r+q ≤ p) :
    (p*r)^2 ≤ p*q*((p+q)*(p-q)) := by
  have h : r ≤ p-q := by omega
  rw [show (p*r)^2 = p*r*(p*r) by ring]
  exact Nat.mul_le_mul (Nat.mul_le_mul_left _ ha) (Nat.mul_le_mul (by omega) h)

/-- All logarithms in the next two lemmas are base two. The d_i are
the logarithms of the square roots of the square parts, in decreasing order. -/
theorem pick_divisors {L a b c d : ℝ} (hL : 0 ≤ L) (ha : a ≤ 1+L/4)
    (hab : b ≤ a) (hbc : c ≤ b) (hcd : d ≤ c) :
    a+b+c+d ≤ 2+4*L/7 ∨
    (3*L/7 ≤ a+b ∧ a+b ≤ 2+4*L/7) ∨
    (3*L/7 ≤ a+b+c ∧ a+b+c ≤ 4*L/7) ∨ 4*L/7 < a+b+c := by
  by_cases g : 3*L/7 ≤ a+b
  · exact Or.inr (Or.inl ⟨g,by linarith⟩)
  by_cases j : 3*L/7 ≤ a+b+c
  · rcases le_or_gt (a+b+c) (4*L/7) with h|h
    · exact Or.inr (Or.inr (Or.inl ⟨j,h⟩))
    · exact Or.inr (Or.inr (Or.inr h))
  left
  linarith

theorem triple_key {L a b c u v w : ℝ} (h : 4*L/7 < a+b+c) (ha : c ≤ a)
    (hb : c ≤ b) (hu : u+2*a ≤ 2+L/2) (hv : v+2*b ≤ 2+L/2)
    (hw : w+2*c ≤ 2+L/2) : u+v+w+c ≤ 6+23*L/42 := by linarith

theorem conic_separation {R : Type*} [CommRing R] {a b c d N : R}
    (h : a^2-b^2=N) (k : c^2-d^2=N) :
    N*((c+d)^2-(a+b)^2)=2*(a*d-b*c)*(a+b)*(c+d) := by
  linear_combination (a+b)^2*k - (c+d)^2*h

theorem ratio_gap {r : ℝ} (h : 1 ≤ r) (dist : r ≤ 2*(r^2-1)) :
    5/4 < r := by
  by_contra! e
  nlinarith [mul_nonneg (sub_nonneg.mpr e) (by linarith : 0 ≤ r+1)]

theorem cutoff_exponent {L e : ℝ} (hL : 0 ≤ L) (he : 600000000 ≤ e) :
    4*L/7 + 600*L/e ≤ (4/7+1/1000000:ℝ)*L := by
  have h : 0 < e := by linarith
  rw [← le_sub_iff_add_le', div_le_iff₀ h]
  nlinarith [mul_le_mul_of_nonneg_left he hL]

/-- In a quotient by a formal subgroup, if coprime multiples of P
are 0 and the given two-torsion element, then P is that element. -/
theorem common_reduction {G : Type*} [AddCommGroup G] {P S : G}
    {a b i j : ℤ} (h : i*a+j*b=1) (zero : a • P=0) (tors : b • P=S)
    (hs : (2:ℤ) • S = 0) (hne : S ≠ 0) : P=S := by
  have eq : P = j • S := by
    calc
      P = (i*a+j*b) • P := by rw [h, one_smul]
      _ = j • S := by rw [add_zsmul, mul_zsmul, mul_zsmul, zero, tors, smul_zero, zero_add]
  have r : j = (j/2)*2 + j%2 := by omega
  rcases (show j%2 = 0 ∨ j%2 = 1 by omega) with h0|h1
  · have q : P = 0 := by
      rw [eq, r, add_zsmul, mul_zsmul, hs, h0, zero_smul, smul_zero, zero_add]
    exact False.elim (hne (by rw [← tors, q, smul_zero]))
  · calc
      P = ((j/2)*2+j%2) • S := by rw [← r, eq]
      _ = S := by rw [add_zsmul, mul_zsmul, hs, h1, one_smul, smul_zero, zero_add]

theorem sharp_index {n j d h a b c L : ℝ} (hd : 0 ≤ d) (hj : d ≤ j)
    (hh : 0 ≤ h) (ha : 2*n^2*h-2/3 ≤ a) (hb : 2*j^2*h-2/3 ≤ b)
    (hc : c ≤ 2*d^2*h+2/3) (prod : a+b-c=2*L) :
    n^2*h ≤ L+1 := by
  have g := mul_le_mul_of_nonneg_right
    (show d^2 ≤ j^2 by nlinarith [mul_nonneg (sub_nonneg.mpr hj) (by linarith : 0 ≤ j+d)]) hh
  linarith

/-- Contradictions for two index ratios. Fermat's right-triangle
theorem is an explicit input. -/
def NoSquareArea : Prop :=
  ∀ a b c t : ℚ, 0 < a → 0 < b → a^2+b^2=c^2 → a*b=2*t^2 → False

theorem rule_out_two (fermat : NoSquareArea) {x r i y : ℚ}
    (hx : 0 < x) (hl : x < 1) (hr : r^2 = 1-x^2)
    (dup : i*(1+x^2)^2=4*x*(1-x^2)) (face : y^2=1-x*i) : False := by
  have hp : 0 < 1-x^2 := by nlinarith
  apply fermat (1-x^2) (2*x^2) (y*(1+x^2)) (x*r) hp (by positivity)
  · linear_combination -(1+x^2)^2*face + x*dup
  · linear_combination -2*x^2*hr

theorem rule_out_three (fermat : NoSquareArea) {x r i y : ℚ}
    (hx : 0 < x) (hl : x < 1) (hr : r^2 = 1-x^2)
    (trip : i*(1+6*x^2-3*x^4)^2=x*(3-6*x^2-x^4)^2)
    (face : y^2=1-x*i) : False := by
  have hp : 0 < 1-x^2 := by nlinarith
  have hn : r ≠ 0 := by intro h; rw [h] at hr; nlinarith
  apply fermat ((1+x^2)^2) (8*x^2) (y*(1+6*x^2-3*x^4)/r) (2*x*(1+x^2))
    (by positivity) (by positivity)
  · rw [div_pow, eq_div_iff (pow_ne_zero 2 hn)]
    linear_combination ((1+x^2)^4+64*x^4)*hr - (1+6*x^2-3*x^4)^2*face + x*trip
  · ring

theorem height_floor {h y m b : ℝ} (h1 : b ≤ h)
    (hm : m ≤ 4*h) (h2 : h-2*b/3 ≤ 2*y) : m/24 ≤ y := by
  linarith

theorem record_bound {k v R z p L : ℝ} (hr : 1 ≤ R)
    (u : k ≤ 16*R) (w : k*v ≤ 16*R)
    (labels : z ≤ 4*L/7 + 80*R) (packing : p ≤ 3+4*k*(3+v)) :
    z+2*p+2 ≤ 4*L/7+600*R := by
  linarith

theorem count_union {ι α : Type*} [DecidableEq α] (labels : Finset ι)
    (choices : ι → Finset α) (rows : Finset α) (F : ℕ)
    (cover : rows ⊆ labels.biUnion choices)
    (h : ∀ i ∈ labels, (choices i).card ≤ F^2) :
    rows.card ≤ labels.card*F^2 := by
  apply le_trans (Finset.card_le_card cover)
  apply le_trans Finset.card_biUnion_le
  simpa using (Finset.sum_le_sum h)

/-- Project a list of records back to the original ratio/class candidates.
Only up to three rows per record can be produced. No uniqueness is needed. -/
theorem linked_rows {ι α β : Type*} [DecidableEq α] [DecidableEq β]
    (labels : Finset ι) (choices : ι → Finset α) (records : Finset α)
    (rows : Finset β) (proj : α → Finset β) (F : ℕ)
    (cover : records ⊆ labels.biUnion choices)
    (h : ∀ i ∈ labels, (choices i).card ≤ F^2)
    (projects : rows ⊆ records.biUnion proj)
    (hs : ∀ i ∈ records, (proj i).card ≤ 3) :
    rows.card ≤ labels.card * F^2 * 3 := by
  apply le_trans (Finset.card_le_card projects)
  apply le_trans Finset.card_biUnion_le
  apply le_trans (Finset.sum_le_sum hs)
  simpa using Nat.mul_le_mul_right 3 (count_union labels choices records F cover h)

theorem bits21 {n : ℕ} (h : 4*n^2 ≤ 1000000000000+1) : n ≤ 500000 := by
  by_contra! hi
  have hl := Nat.pow_le_pow_left (show 500001 ≤ n by omega) 2
  norm_num at hl
  omega

#print axioms choose_twist
#print axioms common_reduction
#print axioms rule_out_three
#print axioms triple_key
#print axioms cutoff_exponent
#print axioms bits21
#print axioms count_union
#print axioms record_bound
#print axioms linked_rows
#print axioms recover_rows

end Cuboid.SevenCover
