import CuboidExplicitCutoff

/-!
Counting a union of primitive slope classes by determinant spacing, the
polynomial family, and the final local obstruction. The divisor encoding,
harmonic estimates, arithmetic of the family and global elliptic descent
are separate arguments in research/cuboid_survivor_count.md.
-/

namespace Cuboid.SurvivorCount

def bin (H h : ℕ) (p : ℕ × ℕ) := p.2 * H / (p.1 * h)

theorem separated {a b c d h H : ℕ} (ha : 0 < a) (hc : 0 < c) (hh : 0 < h)
    (det : b*c + h ≤ d*a) (size : a*c ≤ H) :
    bin H h (a,b) < bin H h (c,d) := by
  let k := b*H/(a*h)
  change k + 1 ≤ d*H/(c*h)
  apply (Nat.le_div_iff_mul_le (Nat.mul_pos hc hh)).mpr
  apply Nat.le_of_mul_le_mul_right _ ha
  calc
    _ = k*(a*h)*c + a*c*h := by ring
    _ ≤ b*H*c + H*h := Nat.add_le_add
      (Nat.mul_le_mul_right c (Nat.div_mul_le_self _ _)) (Nat.mul_le_mul_right h size)
    _ = (b*c+h)*H := by ring
    _ ≤ d*a*H := Nat.mul_le_mul_right H det
    _ = _ := by ring

theorem bin_range {a b h H : ℕ} (ha : 0 < a) (hb : b ≤ a) (hh : 0 < h) :
    bin H h (a,b) ≤ H/h := by
  apply (Nat.le_div_iff_mul_le hh).mpr
  apply Nat.le_of_mul_le_mul_right _ ha
  calc
    _ = bin H h (a,b) * (a*h) := by ring
    _ ≤ b*H := Nat.div_mul_le_self _ _
    _ ≤ a*H := Nat.mul_le_mul_right _ hb
    _ = _ := mul_comm _ _

/-- A bucket may contain records with any extra fields. The determinant
hypothesis includes the fact that no two records have the same slope. -/
def Packed {α : Type*} (r : α → ℕ × ℕ) (H h : ℕ) (s : Finset α) : Prop :=
  0 < h ∧ (∀ x ∈ s, 0 < (r x).1 ∧ (r x).2 ≤ (r x).1 ∧ (r x).1^2 ≤ H) ∧
  ∀ x ∈ s, ∀ y ∈ s, x ≠ y →
    (r x).2*(r y).1 + h ≤ (r y).2*(r x).1 ∨
    (r y).2*(r x).1 + h ≤ (r x).2*(r y).1

theorem packed_card {α : Type*} {r : α → ℕ × ℕ} {H h : ℕ} {s : Finset α}
    (pack : Packed r H h s) : s.card ≤ H/h + 1 := by
  obtain ⟨hh, small, det⟩ := pack
  rw [← Finset.card_range (H/h+1)]
  apply Finset.card_le_card_of_injOn (fun x => bin H h (r x))
  · intro x hx
    exact Finset.mem_range.mpr (Nat.lt_succ_of_le
      (bin_range (small x hx).1 (small x hx).2.1 hh))
  · intro x hx y hy eq
    obtain ⟨ha,_,ha'⟩ := small x hx
    obtain ⟨hc,_,hc'⟩ := small y hy
    have ac : (r x).1 * (r y).1 ≤ H := by
      rcases le_total (r x).1 (r y).1 with e|e
      · exact (Nat.mul_le_mul_right _ e).trans (by simpa [sq] using hc')
      · exact (Nat.mul_le_mul_left _ e).trans (by simpa [sq] using ha')
    by_contra ne
    rcases det x hx y hy ne with h1|h2
    · exact (separated ha hc hh h1 ac).ne eq
    · exact (separated hc ha hh h2 (by rwa [mul_comm])).ne eq.symm

theorem cover_bound {α ι : Type*} [DecidableEq α] {rows : Finset α}
    (buckets : Finset ι) (part : ι → Finset α) (r : α → ℕ × ℕ) (H : ℕ) (h : ι → ℕ)
    (cover : rows ⊆ buckets.biUnion part)
    (pack : ∀ i ∈ buckets, Packed r H (h i) (part i)) :
    rows.card ≤ ∑ i ∈ buckets, (H / h i + 1) :=
  (Finset.card_le_card cover).trans (Finset.card_biUnion_le.trans
    (Finset.sum_le_sum fun i hi => packed_card (pack i hi)))

theorem conic {R : Type*} [CommRing R] (n k : R) :
    84*(21*n^2+85*k^2)^2-85*(84*n*k)^2 = 21*(2*(21*n^2-85*k^2))^2 := by ring

theorem characters {R : Type*} [CommRing R] (u v t : R)
    (h : 84*v^2-85*u^2=21*t^2) :
    21*t^2+85*(u^2+v^2) = (13*v)^2 ∧
    21*t^2+v^2 = 85*(v^2-u^2) ∧
    (19*v^2-5*u^2)^2-4*21*t^2*v^2 = 25*((2*u*v)^2+(u^2+v^2)^2) := by
  constructor
  · linear_combination -h
  constructor
  · linear_combination -h
  · linear_combination 4*v^2*h

theorem determinant {R : Type*} [CommRing R] (n k a b : R) :
    84*n*k*(21*a^2+85*b^2)-84*a*b*(21*n^2+85*k^2) =
      84*(n*b-a*k)*(85*k*b-21*n*a) := by ring

theorem grid_count {X bad good : ℕ} (part : bad + good = X^2) (hx : 4 ≤ X)
    (unionBound : 3000*bad ≤ 3000*X + 4*X^2) : X^2 ≤ 2*good := by
  have h : 4*X ≤ X^2 := by simpa [sq] using Nat.mul_le_mul_right X hx
  omega

theorem lower_example {good : ℕ} (h : ((2:ℕ)^300)^2 ≤ 2*good) :
    2^599 ≤ good := by
  apply Nat.le_of_mul_le_mul_right _ (by decide : 0 < 2)
  rw [← pow_succ, mul_comm good]
  simpa only [← pow_mul] using h

theorem size_example {B C : ℕ} (hc : C < 2^84726) (hb : B ≤ C*((2:ℕ)^300)^4) :
    B < 2^86000 := by
  apply lt_of_le_of_lt hb
  apply lt_of_lt_of_le (Nat.mul_lt_mul_of_pos_right hc (by positivity))
  rw [← pow_mul, ← pow_add]
  exact Nat.pow_le_pow_right (by decide) (by decide)

private theorem seed_le (k n : ℕ) : n ≤ Explicit.tower k n := by
  induction k with
  | zero => exact le_rfl
  | succ k ih =>
    rw [Explicit.tower]
    exact ih.trans Nat.lt_two_pow_self.le

theorem integerBound_lower (S H n : ℕ) (hs : n ≤ S) :
    2^n ≤ Explicit.integerBound S H := by
  unfold Explicit.integerBound
  apply Nat.le_sqrt.mpr
  rw [← pow_add]
  apply le_trans (Nat.pow_le_pow_left (by decide : 2 ≤ 3) _)
  apply Nat.pow_le_pow_right (by decide)
  exact le_trans (by rw [two_mul]; exact Nat.add_le_add hs hs) (le_max_left (2*S) (3*H))

theorem below_cutoff (n : ℕ) (hn : 100 ≤ n) :
    2^86000 ≤ Explicit.integerBound (32*(Explicit.tower 5 n)^2)
      (Explicit.exceptionalHeight (Explicit.tower 5 n)) := by
  have hl : 100 ≤ Explicit.tower 5 n := le_trans hn (seed_le 5 n)
  have hs : 86000 ≤ 32*(Explicit.tower 5 n)^2 :=
    le_trans (by decide : 86000 ≤ 32*100^2) (Nat.mul_le_mul_left _ (Nat.pow_le_pow_left hl 2))
  exact integerBound_lower _ (Explicit.exceptionalHeight (Explicit.tower 5 n)) _ hs

theorem same_abscissa {F : Type*} [Field F] {A B u b : F}
    (rel : b*(B*u+A) = A*u-B) (hB : B = 0) (ha : A ≠ 0) : b = u := by
  rw [hB, zero_mul, zero_add, sub_zero, mul_comm A u] at rel
  exact mul_right_cancel₀ ha rel

theorem half_zero {F : Type*} [Field F] {x m i : F}
    (hd : (x^2+m^2)^2 = 0) (hi : i^2 = -1) :
    x+m = m*(1+i) ∨ x+m = m*(1-i) := by
  have e : x^2+m^2 = 0 := by simpa using hd
  have a : (x-m*i)*(x+m*i) = 0 := by
    calc
      _ = x^2 - m^2*i^2 := by ring
      _ = 0 := by rw [hi]; linear_combination e
  rcases mul_eq_zero.mp a with h|h
  · left; linear_combination h
  · right; linear_combination h

/-- The two candidate ratios for one choice of opposite-parity parameters. -/
def legs (u v : ℕ) : Finset (ℕ × ℕ) :=
  {(2*u*v,u^2+v^2), (u^2-v^2,u^2+v^2)}

def rowBlock (u : ℕ) : Finset (ℕ × ℕ) :=
  (Finset.range (u/2)).biUnion fun j => legs u (2*j+1+u%2)

theorem rowBlock_card (u : ℕ) : (rowBlock u).card ≤ u := by
  unfold rowBlock
  apply le_trans Finset.card_biUnion_le
  calc
    _ ≤ ∑ _j ∈ Finset.range (u/2), 2 := by
      apply Finset.sum_le_sum
      intro j _
      unfold legs
      exact le_trans (Finset.card_insert_le _ _) (by simp)
    _ ≤ u := by simp; omega

/-- This covers any subcollection of the Euclid rows of the archived sieve.
No coprimality constraint or assumption about acceptance rates is required. -/
theorem row_count (H : ℕ) (s : Finset (ℕ × ℕ))
    (hs : ∀ x ∈ s, ∃ u v : ℕ, 0 < v ∧ v < u ∧ v%2 ≠ u%2 ∧
      u^2+v^2 ≤ H ∧ x ∈ legs u v) :
    s.card ≤ (H.sqrt+1)*H.sqrt/2 := by
  have sub : s ⊆ (Finset.range (H.sqrt+1)).biUnion rowBlock := by
    intro x hx
    obtain ⟨u,v,hv,hu,hp,hH,leg⟩ := hs x hx
    have us := Nat.le_sqrt.mpr (show u*u ≤ H by rw [← sq]; omega)
    refine Finset.mem_biUnion.mpr ⟨u, Finset.mem_range.mpr (by omega), ?_⟩
    refine Finset.mem_biUnion.mpr ⟨(v-1)/2, Finset.mem_range.mpr (by omega), ?_⟩
    rwa [show 2*((v-1)/2)+1+u%2 = v by omega]
  apply le_trans (Finset.card_le_card sub)
  apply le_trans Finset.card_biUnion_le
  apply le_trans (Finset.sum_le_sum (fun u _ => rowBlock_card u))
  simp only [Finset.sum_range_id, Nat.add_sub_cancel, le_refl]

/-- The tangent and its conjugate. Two forms of the norm are useful. -/
theorem tangent {R : Type*} [CommRing R] (d m a b c Y W V : R)
    (h : d*Y^2 = W^2+m*V^2) (k : d*a^2 = b^2+m*c^2) :
    (d*a*Y-b*W-m*c*V)*(d*a*Y-b*W+m*c*V) = d*(a*W-b*Y)^2 ∧
    (d*a*Y-b*W-m*c*V)*(d*a*Y+b*W+m*c*V) = m*(b*V-c*W)^2 := by
  constructor
  · linear_combination m*c^2*h + (d*Y^2-W^2)*k
  · linear_combination d*a^2*h + (W^2+m*V^2)*k

theorem tangent_value {R : Type*} [CommRing R] (d m a c t i V : R) (h : d*t^2=m) :
    (d*a*(t*V)-m*c*V)*(t*V+i*(t*V)) = m*(a-c*t)*(1+i)*V^2 := by
  linear_combination a*(1+i)*V^2*h

theorem lift_curve {R : Type*} [CommRing R] (r : R) :
    let x := -1785*(1+r)
    x*(x^2+3570*x+37485) = 1785^2*(1+r)*(1764-1785*r^2) := by
  dsimp
  ring

theorem lift_index (K J a : ℕ) (hK : K < 2^44000) (ha : a < J) :
    1+(11*a+1)*K ≤ 2^44004 * J := by
  have hs : 1+(11*a+1)*K ≤ (11*a+1)*2^44000 := by
    have hp := Nat.mul_le_mul_left (11*a+1) hK
    rw [Nat.mul_succ] at hp
    omega
  apply hs.trans
  rw [show 44004 = 4+44000 by decide, pow_add, mul_right_comm, mul_comm (2^4) J]
  exact Nat.mul_le_mul_right _ (by norm_num; omega)

theorem lift_height (t n : ℕ) (ht : 450000 ≤ t)
    (hn : n ≤ 2^44004 * 2^(t/10)) :
    100*n^10 ≤ 32*(2^t)^2 := by
  apply le_trans (Nat.mul_le_mul (show 100 ≤ 2^7 by decide) (Nat.pow_le_pow_left hn 10))
  rw [← pow_add, ← pow_mul, ← pow_add, ← pow_mul]
  apply le_trans _ (Nat.le_mul_of_pos_left _ (by decide : 0 < 32))
  apply Nat.pow_le_pow_right (by decide)
  omega

theorem lifted_bound (t n H : ℕ) (ht : 450000 ≤ t)
    (hn : n ≤ 2^44004 * 2^(t/10)) :
    2^(100*n^10) ≤ Explicit.integerBound (32*(2^t)^2) H :=
  integerBound_lower _ _ _ (lift_height t n ht hn)

#print axioms row_count
#print axioms tangent
#print axioms lifted_bound
#print axioms cover_bound
#print axioms below_cutoff
#print axioms half_zero

end Cuboid.SurvivorCount
