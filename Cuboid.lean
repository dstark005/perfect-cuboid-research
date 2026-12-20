import Mathlib.RingTheory.Coprime.Basic
import Mathlib.Data.Int.ModEq
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace Cuboid

/-- All seven lengths are positive, and all four diagonal equations hold. -/
def IsPerfect (x y z a b c d : ℤ) : Prop :=
  0 < x ∧ 0 < y ∧ 0 < z ∧ 0 < a ∧ 0 < b ∧ 0 < c ∧ 0 < d ∧
    x ^ 2 + y ^ 2 = a ^ 2 ∧ x ^ 2 + z ^ 2 = b ^ 2 ∧
    y ^ 2 + z ^ 2 = c ^ 2 ∧ x ^ 2 + y ^ 2 + z ^ 2 = d ^ 2

def ExistsPerfect : Prop := ∃ x y z a b c d : ℤ, IsPerfect x y z a b c d

/-- The partner length comes from an ordered positive factor pair of x². -/
def IsPartner (x s : ℤ) : Prop :=
  ∃ u v : ℤ, 0 < u ∧ u < v ∧ u * v = x ^ 2 ∧ v - u = 2 * s

private theorem twice_leg_le_sq_sub_one {x s h : ℤ}
    (hx : 0 < x) (hs : 0 < s) (hh : 0 < h) (heq : x ^ 2 + s ^ 2 = h ^ 2) :
    2 * s + 1 ≤ x ^ 2 := by
  have hxs : 0 < x ^ 2 := sq_pos_of_ne_zero hx.ne'
  have hlt : s < h := by
    by_contra! hle
    have hprod := mul_nonneg (sub_nonneg.mpr hle) (show 0 ≤ s + h by omega)
    nlinarith
  have hsum : 2 * s + 1 ≤ h + s := by omega
  have hprod := mul_nonneg (show 0 ≤ h - s - 1 by omega) (show 0 ≤ h + s by omega)
  nlinarith

/-- Bounding any edge (here x) bounds the body diagonal and hence every length.
Permuting the edges gives the same conclusion for y and z. -/
theorem body_le_edge_sq {x y z a b c d : ℤ} (h : IsPerfect x y z a b c d) :
    d ≤ x ^ 2 := by
  obtain ⟨hx, hy, hz, ha, hb, _, hd, hxy, hxz, _, hbody⟩ := h
  let s := x ^ 2
  have hs : 1 ≤ s := by
    dsimp [s]
    have hmul := mul_nonneg (show 0 ≤ x - 1 by omega) (show 0 ≤ x + 1 by omega)
    nlinarith
  have hy' : 2 * y + 1 ≤ s := twice_leg_le_sq_sub_one hx hy ha hxy
  have hz' : 2 * z + 1 ≤ s := twice_leg_le_sq_sub_one hx hz hb hxz
  have hy_sq : 4 * y ^ 2 ≤ (s - 1) ^ 2 := by
    have hmul := mul_nonneg (show 0 ≤ s - 1 - 2 * y by omega)
      (show 0 ≤ s - 1 + 2 * y by omega)
    nlinarith
  have hz_sq : 4 * z ^ 2 ≤ (s - 1) ^ 2 := by
    have hmul := mul_nonneg (show 0 ≤ s - 1 - 2 * z by omega)
      (show 0 ≤ s - 1 + 2 * z by omega)
    nlinarith
  change s + y ^ 2 + z ^ 2 = d ^ 2 at hbody
  have hs_sq : 1 ≤ s ^ 2 := by
    have hmul := mul_nonneg (show 0 ≤ s - 1 by omega) (show 0 ≤ s + 1 by omega)
    nlinarith
  have hd_sq : d ^ 2 ≤ s ^ 2 := by nlinarith
  change d ≤ s
  by_contra! hlt
  have hmul := mul_pos (sub_pos.mpr hlt) (show 0 < d + s by omega)
  nlinarith

theorem partner_iff (x s : ℤ) (hx : x % 2 = 1) (hs : 0 < s) :
    IsPartner x s ↔ ∃ h : ℤ, 0 < h ∧ x ^ 2 + s ^ 2 = h ^ 2 := by
  constructor
  · rintro ⟨u, v, hu, huv, hprod, hdiff⟩
    refine ⟨u + s, by omega, ?_⟩
    have hv : v = u + 2 * s := by omega
    rw [hv] at hprod
    nlinarith [hprod]
  · rintro ⟨h, hh, heq⟩
    have hx' : x ≠ 0 := by omega
    have hxs : 0 < x ^ 2 := sq_pos_of_ne_zero hx'
    have hlt : s < h := by
      by_contra! hle
      have hprod := mul_nonneg (sub_nonneg.mpr hle) (show 0 ≤ s + h by omega)
      nlinarith
    refine ⟨h - s, h + s, by omega, by omega, ?_, by omega⟩
    nlinarith

/-- Completeness of the three-partner search at a fixed positive odd edge. -/
theorem perfect_at_odd_edge (x : ℤ) (hx : 0 < x) (hodd : x % 2 = 1) :
    (∃ y z a b c d : ℤ, IsPerfect x y z a b c d) ↔
    (∃ y z c : ℤ, 0 < y ∧ 0 < z ∧ 0 < c ∧
      IsPartner x y ∧ IsPartner x z ∧ IsPartner x c ∧ y ^ 2 + z ^ 2 = c ^ 2) := by
  constructor
  · rintro ⟨y, z, a, b, c, d, _, hy, hz, ha, hb, hc, hd, hya, hzb, hyz, hbody⟩
    refine ⟨y, z, c, hy, hz, hc, (partner_iff x y hodd hy).2 ⟨a, ha, hya⟩,
      (partner_iff x z hodd hz).2 ⟨b, hb, hzb⟩,
      (partner_iff x c hodd hc).2 ⟨d, hd, ?_⟩, hyz⟩
    nlinarith
  · rintro ⟨y, z, c, hy, hz, hc, hy', hz', hc', hyz⟩
    obtain ⟨a, ha, hya⟩ := (partner_iff x y hodd hy).1 hy'
    obtain ⟨b, hb, hzb⟩ := (partner_iff x z hodd hz).1 hz'
    obtain ⟨d, hd, hcd⟩ := (partner_iff x c hodd hc).1 hc'
    refine ⟨y, z, a, b, c, d, hx, hy, hz, ha, hb, hc, hd, hya, hzb, hyz, ?_⟩
    nlinarith

private theorem coprime_leg {u v s : ℤ} (huv : IsCoprime u v) (hs : v ^ 2 - u ^ 2 = 2 * s) :
    IsCoprime (u * v) s := by
  have hvu2 : IsCoprime u (v ^ 2) := by
    simpa only [pow_two] using huv.mul_right huv
  have huv2 : IsCoprime v (u ^ 2) := by
    simpa only [pow_two] using huv.symm.mul_right huv.symm
  obtain ⟨i, j, hij⟩ := hvu2
  obtain ⟨k, l, hkl⟩ := huv2
  have h₁ : IsCoprime u s := ⟨i + j * u, 2 * j, by
    calc
      (i + j * u) * u + 2 * j * s = i * u + j * (u ^ 2 + 2 * s) := by ring
      _ = i * u + j * v ^ 2 := by rw [show u ^ 2 + 2 * s = v ^ 2 by omega]
      _ = 1 := hij⟩
  have h₂ : IsCoprime v s := ⟨k + l * v, -2 * l, by
    calc
      (k + l * v) * v + -2 * l * s = k * v + l * (v ^ 2 - 2 * s) := by ring
      _ = k * v + l * u ^ 2 := by rw [show v ^ 2 - 2 * s = u ^ 2 by omega]
      _ = 1 := hkl⟩
  exact h₁.mul_left h₂

/-- Every positive fixed modulus admits primitive triples that pass the
congruence for the fourth equality while satisfying the other three exactly.
The diagonal candidate also satisfies the strict triangle inequalities. -/
theorem fixed_modulus_survives (m : ℤ) (hm : 0 < m) :
    ∃ x y z c a b d : ℤ,
      0 < x ∧ x % 2 = 1 ∧ 0 < y ∧ y < z ∧ z < c ∧ c < y + z ∧
      0 < a ∧ 0 < b ∧ 0 < d ∧ IsCoprime x y ∧ IsCoprime x z ∧ IsCoprime x c ∧
      x ^ 2 + y ^ 2 = a ^ 2 ∧ x ^ 2 + z ^ 2 = b ^ 2 ∧ x ^ 2 + c ^ 2 = d ^ 2 ∧
      (y ^ 2 + z ^ 2) ≡ c ^ 2 [ZMOD m] ∧ y ^ 2 + z ^ 2 < c ^ 2 := by
  let p : ℤ := 1 + 8 * m
  let q : ℤ := 1 + 10 * m
  let r : ℤ := 1 + 12 * m
  let x := p * q * r
  let y := m * (3200 * m ^ 3 + 1440 * m ^ 2 + 170 * m + 6)
  let z := m * (4608 * m ^ 3 + 1920 * m ^ 2 + 246 * m + 10)
  let c := m * (7200 * m ^ 3 + 2640 * m ^ 2 + 330 * m + 14)
  let a := y + r ^ 2
  let b := z + q ^ 2
  let d := c + p ^ 2
  have hy : (p * q) ^ 2 - r ^ 2 = 2 * y := by dsimp [p, q, r, y]; ring
  have hz : (p * r) ^ 2 - q ^ 2 = 2 * z := by dsimp [p, q, r, z]; ring
  have hc : (q * r) ^ 2 - p ^ 2 = 2 * c := by dsimp [p, q, r, c]; ring
  have hpq : IsCoprime p q := ⟨5, -4, by dsimp [p, q]; ring⟩
  have hpr : IsCoprime p r := ⟨3, -2, by dsimp [p, r]; ring⟩
  have hqr : IsCoprime q r := ⟨6, -5, by dsimp [q, r]; ring⟩
  have hxodd : x % 2 = 1 := by
    have heq : x = 2 * (480 * m ^ 3 + 148 * m ^ 2 + 15 * m) + 1 := by
      dsimp [x, p, q, r]
      ring
    omega
  refine ⟨x, y, z, c, a, b, d, by dsimp [x, p, q, r]; positivity, hxodd,
    by dsimp [y]; positivity, ?_, ?_, ?_,
    by dsimp [a, y, r]; positivity, by dsimp [b, z, q]; positivity,
    by dsimp [d, c, p]; positivity, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · apply sub_pos.mp
    rw [show z - y = 1408 * m ^ 4 + 480 * m ^ 3 + 76 * m ^ 2 + 4 * m by dsimp [y, z]; ring]
    positivity
  · apply sub_pos.mp
    rw [show c - z = 2592 * m ^ 4 + 720 * m ^ 3 + 84 * m ^ 2 + 4 * m by dsimp [z, c]; ring]
    positivity
  · apply sub_pos.mp
    rw [show y + z - c = 608 * m ^ 4 + 720 * m ^ 3 + 86 * m ^ 2 + 2 * m by
      dsimp [y, z, c]; ring]
    positivity
  · simpa only [x, mul_comm r (p * q)] using coprime_leg (hpr.symm.mul_right hqr.symm) hy
  · simpa only [x, mul_left_comm, mul_assoc, mul_comm] using
      coprime_leg (hpq.symm.mul_right hqr) hz
  · simpa only [x, mul_assoc] using coprime_leg (hpq.mul_right hpr) hc
  · dsimp [x, y, a, p, q, r]
    ring
  · dsimp [x, z, b, p, q, r]
    ring
  · dsimp [x, c, d, p, q, r]
    ring
  · apply Int.modEq_iff_dvd.mpr
    refine ⟨m * ((7200 * m ^ 3 + 2640 * m ^ 2 + 330 * m + 14) ^ 2 -
      (3200 * m ^ 3 + 1440 * m ^ 2 + 170 * m + 6) ^ 2 -
      (4608 * m ^ 3 + 1920 * m ^ 2 + 246 * m + 10) ^ 2), ?_⟩
    dsimp [y, z, c]
    ring
  · apply sub_pos.mp
    rw [show c ^ 2 - (y ^ 2 + z ^ 2) =
      20366336 * m ^ 8 + 11105280 * m ^ 7 + 2606464 * m ^ 6 + 379200 * m ^ 5 +
      37724 * m ^ 4 + 2280 * m ^ 3 + 60 * m ^ 2 by dsimp [y, z, c]; ring]
    positivity

#print axioms perfect_at_odd_edge
#print axioms fixed_modulus_survives
#print axioms body_le_edge_sq

end Cuboid
