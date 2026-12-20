import GaussianHeight
import CuboidProgression
import Mathlib.Data.Int.GCD

/-!
# From the geometric open to a single search bound

The geometric input is stated explicitly as finiteness of rational points
of the open chart below. See research/cuboid_absolute_finiteness.md for
the application of strong Bombieri–Lang and the low-genus classification.
This module proves the arithmetic part, including uniqueness of scale.
-/

namespace Cuboid

/-- Coordinates in the projective chart with body diagonal 1. -/
structure UnitChart where
  x : ℚ
  y : ℚ
  z : ℚ
  a : ℚ
  b : ℚ
  c : ℚ

/-- The chart avoids every supporting hyperplane in Sato's list.
The conjugate imaginary hyperplanes give x²+1, y²+1 and z²+1. -/
def geometricOpen : Set UnitChart := {q |
  q.x^2 + q.y^2 = q.a^2 ∧ q.x^2 + q.z^2 = q.b^2 ∧
  q.y^2 + q.z^2 = q.c^2 ∧ q.x^2 + q.y^2 + q.z^2 = 1 ∧
  q.x ≠ 0 ∧ q.y ≠ 0 ∧ q.z ≠ 0 ∧ q.a ≠ 0 ∧ q.b ≠ 0 ∧ q.c ≠ 0 ∧
  q.x^2 ≠ q.y^2 ∧ q.x^2 ≠ q.z^2 ∧ q.y^2 ≠ q.z^2 ∧
  q.x^2 + 1 ≠ 0 ∧ q.y^2 + 1 ≠ 0 ∧ q.z^2 + 1 ≠ 0}

@[ext] structure PrimitiveBox where
  x : ℤ
  y : ℤ
  z : ℤ
  a : ℤ
  b : ℤ
  c : ℤ
  D : ℤ
  perfect : IsPerfect x y z a b c D
  primitive : PrimitiveEdges x y z

def normalizeBox (p : PrimitiveBox) : UnitChart :=
  ⟨p.x / (p.D : ℚ), p.y / (p.D : ℚ), p.z / (p.D : ℚ),
   p.a / (p.D : ℚ), p.b / (p.D : ℚ), p.c / (p.D : ℚ)⟩

private theorem unequal_sq_ratios {x y a d : ℤ}
    (hx : 0 < x) (ha : 0 < a) (hd : 0 < d) (h : x^2+y^2 = a^2) :
    ((x : ℚ)/d)^2 ≠ ((y : ℚ)/d)^2 := by
  intro he
  rw [div_pow, div_pow] at he
  have hd' : (d : ℚ) ≠ 0 := by exact_mod_cast hd.ne'
  have he' : x^2 = y^2 := by
    exact_mod_cast (div_left_inj' (pow_ne_zero 2 hd')).mp he
  exact no_equal_legs x a hx (by linarith) ha

theorem normalizeBox_mem (p : PrimitiveBox) : normalizeBox p ∈ geometricOpen := by
  obtain ⟨hx,hy,hz,ha,hb,hc,hD,hxy,hxz,hyz,hs⟩ := p.perfect
  have d0 : (p.D : ℚ) ≠ 0 := by exact_mod_cast hD.ne'
  simp only [geometricOpen, Set.mem_setOf_eq, normalizeBox]
  refine ⟨?_, ?_, ?_, ?_, by positivity, by positivity, by positivity, by positivity,
    by positivity, by positivity, unequal_sq_ratios hx ha hD hxy, unequal_sq_ratios hx hb hD hxz,
    unequal_sq_ratios hy hc hD hyz, by positivity, by positivity, by positivity⟩
  · rw [div_pow, div_pow, div_pow, ← add_div]
    exact congrArg (fun t : ℚ => t / (p.D : ℚ)^2) (by exact_mod_cast hxy)
  · rw [div_pow, div_pow, div_pow, ← add_div]
    exact congrArg (fun t : ℚ => t / (p.D : ℚ)^2) (by exact_mod_cast hxz)
  · rw [div_pow, div_pow, div_pow, ← add_div]
    exact congrArg (fun t : ℚ => t / (p.D : ℚ)^2) (by exact_mod_cast hyz)
  · rw [div_pow, div_pow, div_pow, ← add_div, ← add_div, div_eq_one_iff_eq (pow_ne_zero 2 d0)]
    exact_mod_cast hs

theorem primitive_combination {x y z : ℤ} (prim : PrimitiveEdges x y z) :
    ∃ u v w : ℤ, x*u+y*v+z*w = 1 := by
  let g := x.gcd y
  have hg : (g : ℤ).gcd z = 1 := by
    by_contra hh
    obtain ⟨p, hp, hd⟩ := Nat.exists_prime_and_dvd hh
    have hp' : Prime (p : ℤ) := Int.prime_iff_natAbs_prime.mpr (by simpa using hp)
    have hdiv := Int.natCast_dvd_natCast.mpr hd
    have hg' := hdiv.trans (Int.gcd_dvd_left (g : ℤ) z)
    exact prim p (by exact_mod_cast hp.pos) hp'
      (hg'.trans (Int.gcd_dvd_left x y)) (hg'.trans (Int.gcd_dvd_right x y))
      (hdiv.trans (Int.gcd_dvd_right (g : ℤ) z))
  have h₁ : (g : ℤ) = x*x.gcdA y + y*x.gcdB y := Int.gcd_eq_gcd_ab x y
  have h₂ := Int.gcd_eq_gcd_ab (g : ℤ) z
  rw [hg, Nat.cast_one] at h₂
  exact ⟨x.gcdA y * (g : ℤ).gcdA z, x.gcdB y * (g : ℤ).gcdA z, (g : ℤ).gcdB z,
    by linear_combination -((g : ℤ).gcdA z)*h₁ - h₂⟩

private theorem cross_multiply {p q : PrimitiveBox} {u v : ℤ}
    (h : (u : ℚ)/p.D = (v : ℚ)/q.D) : u*q.D = v*p.D := by
  have h₁ : (p.D : ℚ) ≠ 0 := by exact_mod_cast p.perfect.2.2.2.2.2.2.1.ne'
  have h₂ : (q.D : ℚ) ≠ 0 := by exact_mod_cast q.perfect.2.2.2.2.2.2.1.ne'
  exact_mod_cast (div_eq_div_iff h₁ h₂).mp h

private theorem body_dvd_of_same_chart {p q : PrimitiveBox}
    (h : normalizeBox p = normalizeBox q) : p.D ∣ q.D := by
  have hx : p.x*q.D = q.x*p.D := cross_multiply (p := p) (q := q) (congrArg UnitChart.x h)
  have hy : p.y*q.D = q.y*p.D := cross_multiply (p := p) (q := q) (congrArg UnitChart.y h)
  have hz : p.z*q.D = q.z*p.D := cross_multiply (p := p) (q := q) (congrArg UnitChart.z h)
  obtain ⟨u,v,w,hc⟩ := primitive_combination p.primitive
  exact ⟨q.x*u+q.y*v+q.z*w, by linear_combination u*hx+v*hy+w*hz-q.D*hc⟩

theorem normalizeBox_injective : Function.Injective normalizeBox := by
  intro p q h
  have hp := p.perfect.2.2.2.2.2.2.1
  have hq := q.perfect.2.2.2.2.2.2.1
  have hd := Int.dvd_antisymm hp.le hq.le (body_dvd_of_same_chart h)
    (body_dvd_of_same_chart h.symm)
  have hu {u v : ℤ} (hh : (u : ℚ)/p.D = (v : ℚ)/q.D) : u = v := by
    have he := cross_multiply (p := p) (q := q) hh
    rw [hd] at he
    exact mul_right_cancel₀ hq.ne' he
  exact PrimitiveBox.ext (hu (congrArg UnitChart.x h)) (hu (congrArg UnitChart.y h))
    (hu (congrArg UnitChart.z h)) (hu (congrArg UnitChart.a h))
    (hu (congrArg UnitChart.b h)) (hu (congrArg UnitChart.c h)) hd

/-- The only input is finiteness of the rational points of the indicated
open subset. There are no hypotheses on the individual boxes. -/
theorem finite_primitive_boxes_of_geometric_open (h : geometricOpen.Finite) :
    Finite PrimitiveBox := by
  letI := h.to_subtype
  exact Finite.of_injective (fun p : PrimitiveBox => (⟨normalizeBox p, normalizeBox_mem p⟩ :
    ↥geometricOpen)) (fun _ _ e => normalizeBox_injective (congrArg Subtype.val e))

/-- A single bound applies to every primitive box, including when there
are none. The second conjunct makes its role in the existence question explicit. -/
theorem uniform_cutoff_of_geometric_open (h : geometricOpen.Finite) :
    ∃ B : ℕ, (∀ p : PrimitiveBox, p.D ≤ (B : ℤ)) ∧ (BoundedWitness B ↔ ExistsPerfect) := by
  letI := finite_primitive_boxes_of_geometric_open h
  obtain ⟨m, hm⟩ := (Set.finite_range PrimitiveBox.D).bddAbove
  have hB (p : PrimitiveBox) : p.D ≤ (m.toNat : ℤ) := by
    have : p.D ≤ m := hm ⟨p, rfl⟩
    omega
  exact ⟨m.toNat, hB, finite_search_of_primitive_body_bound m.toNat
    (fun x y z a b c d hp hprim => hB ⟨x,y,z,a,b,c,d,hp,hprim⟩)⟩

#print axioms normalizeBox_mem
#print axioms normalizeBox_injective
#print axioms finite_primitive_boxes_of_geometric_open
#print axioms uniform_cutoff_of_geometric_open
end Cuboid

