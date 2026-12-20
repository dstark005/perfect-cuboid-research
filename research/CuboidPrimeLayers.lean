import Mathlib.RingTheory.Length
import Mathlib.LinearAlgebra.Isomorphisms

/-!
Layers in a localized derivative quotient. A quotient onto T is obtained
once for every surviving power. See cuboid_prime_layers.md for the
geometric assumptions and the difference between local and global.
-/
namespace Cuboid.PrimeLayers
variable {R Q T : Type} [CommRing R] [AddCommGroup Q] [Module R Q]
  [AddCommGroup T] [Module R T]

theorem layer (u v : Module.End R Q) (ψ : Q →ₗ[R] T)
    (hs : Function.Surjective ψ) (hk : LinearMap.ker v ≤ LinearMap.ker ψ)
    (hu : ∀ x, ψ (u x) = 0) :
    Module.length R (LinearMap.range (v*u)) + Module.length R T ≤
      Module.length R (LinearMap.range v) := by
  let φ : LinearMap.range v →ₗ[R] T :=
    (v.ker.liftQ ψ hk).comp v.quotKerEquivRange.symm.toLinearMap
  have hz (x : Q) (h : v x ∈ v.range) : φ ⟨v x,h⟩ = ψ x := by
    simp only [φ, LinearMap.comp_apply, LinearEquiv.coe_coe,
      LinearMap.quotKerEquivRange_symm_apply_image]
    rfl
  have hf : Function.Surjective φ := by
    intro y
    obtain ⟨x,rfl⟩ := hs y
    exact ⟨⟨v x,⟨x,rfl⟩⟩,hz x _⟩
  have hi : LinearMap.range (v*u) ≤ v.range := by
    rintro _ ⟨x,rfl⟩
    exact ⟨u x,rfl⟩
  have hker (x : LinearMap.range (v*u)) : Submodule.inclusion hi x ∈ φ.ker := by
    obtain ⟨_,y,rfl⟩ := x
    rw [LinearMap.mem_ker]
    exact (hz (u y) _).trans (hu y)
  let ι := LinearMap.codRestrict φ.ker (Submodule.inclusion hi) hker
  have hinj : Function.Injective ι := by
    intro x y h
    exact Submodule.inclusion_injective hi (congrArg Subtype.val h)
  rw [Module.length_eq_add_of_exact (LinearMap.ker φ).subtype φ
    (Submodule.subtype_injective _) hf (LinearMap.exact_subtype_ker_map φ)]
  exact add_le_add_left (Module.length_le_of_injective ι hinj) _

theorem layers (u : Module.End R Q) (ψ : Q →ₗ[R] T)
    (hs : Function.Surjective ψ) (hu : ∀ x, ψ (u x) = 0)
    (m : ℕ) (h : ∀ j < m, LinearMap.ker (u^j) ≤ ψ.ker) :
    Module.length R (LinearMap.range (u^m)) + (m:ENat)*Module.length R T ≤
      Module.length R Q := by
  induction m with
  | zero =>
    rw [Nat.cast_zero, zero_mul, add_zero]
    exact Module.length_le_of_injective _ (Submodule.subtype_injective _)
  | succ m ih =>
    rw [pow_succ, Nat.cast_succ, add_mul, one_mul, add_comm ((m:ENat)*_), ← add_assoc]
    exact (add_le_add_left (layer u (u^m) ψ hs (h m (Nat.lt_succ_self m)) hu) _).trans
      (ih (fun j hj => h j (Nat.lt_succ_of_lt hj)))

/-- In the application ψ is residual translation. Every nonzero residual
coefficient lifts to a unit of the higher local ring, hence cannot
annihilate a nonzero power there. -/
theorem power_bound {B : Type} [CommRing B] (b : B)
    (u : Module.End R Q) (ψ : Q →ₗ[R] T)
    (hs : Function.Surjective ψ) (hu : ∀ x, ψ (u x) = 0)
    (coeff : ∀ x, ψ x ≠ 0 → ∃ y : B, IsUnit y ∧
      ∀ j : ℕ, (u^j) x = 0 → b^j*y = 0)
    (m : ℕ) (h : Module.length R Q < ((m+1:ℕ):ENat)*Module.length R T) :
    b^m = 0 := by
  by_contra hn
  have hk (j : ℕ) (hj : j < m+1) : LinearMap.ker (u^j) ≤ ψ.ker := by
    intro x hx
    rw [LinearMap.mem_ker]
    by_contra hx'
    obtain ⟨y,hy,hy'⟩ := coeff x hx'
    have hz : b^j = 0 := hy.mul_left_inj.mp (by
      rw [zero_mul]
      exact hy' j hx)
    apply hn
    rw [← Nat.add_sub_of_le (Nat.le_of_lt_succ hj), pow_add, hz, zero_mul]
  exact h.not_ge (le_trans le_add_self (layers u ψ hs hu (m+1) hk))

#print axioms layer
#print axioms layers
#print axioms power_bound
end Cuboid.PrimeLayers
