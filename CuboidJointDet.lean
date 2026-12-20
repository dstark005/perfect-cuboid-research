import CuboidPowerGrid
import Mathlib.Data.ZMod.Basic

/-! A second determinant retaining both square moduli and the local
polynomial divisibility. See research/cuboid_joint_det.md. -/
namespace Cuboid.JointDet
open Finset Matrix
open Cuboid.GridCover (I Mat)

theorem det_transfer (A B : Mat) (k : ℕ)
    (same : ∀ i j, (A i j : ZMod k) = (B i j : ZMod k))
    (hb : (k:ℤ) ∣ B.det) : (k:ℤ) ∣ A.det := by
  let f := Int.castRingHom (ZMod k)
  have he : f.mapMatrix A = f.mapMatrix B := by
    ext i j
    exact same i j
  rw [← ZMod.intCast_zmod_eq_zero_iff_dvd] at hb ⊢
  change f A.det = 0
  rw [f.map_det,he,← f.map_det]
  exact hb

/-- Local expansions can be truncated modulo m^120. Row scalings
need not be invertible for divisibility in this direction. -/
theorem local_lift (A : Mat) (m : ℕ) {r : ℕ} (u y : I → ℤ) (c : I → Fin r → ℤ)
    (approx : ∀ i j, (A i j : ZMod (m^120)) =
        ((y i * ∑ k : Fin r, ((m:ℤ)*u i)^k.val*c j k : ℤ) : ZMod (m^120))) :
    (m:ℤ)^120 ∣ A.det := by
  let B : Mat := Matrix.of fun i j => ∑ k : Fin r, ((m:ℤ)*u i)^k.val*c j k
  have h : (m:ℤ)^120 ∣ B.det := by
    simpa only [I,Fintype.card_fin,show (16:ℕ)*(16-1)/2=120 by decide] using
      (Cuboid.PowerGrid.local_det u c (m:ℤ))
  rw [← Nat.cast_pow]
  apply det_transfer A (Matrix.of fun i j => y i * B i j) _ approx
  rw [Matrix.det_mul_column,Nat.cast_pow]
  exact dvd_mul_of_dvd_right h _

theorem joint_vanish {a b z : I → ℤ} {r s d e : ℤ} {m : ℕ} (A : Mat)
    (ha : ∀ i j, ∀ h : j < 9, A i ⟨j,by omega⟩ = a i*z i^j)
    (hb : ∀ i j, ∀ h : j < 7, A i ⟨9+j,by omega⟩ = b i*z i^j)
    (plus : ∀ i, d ∣ a i*(r-z i)^2 + s*b i)
    (minus : ∀ i, e ∣ a i*(r-z i)^2 - s*b i)
    (cop : IsCoprime d e) (aux : IsCoprime (d*e) (m:ℤ))
    {n : ℕ} (u : I → ℤ) (c : I → Fin n → ℤ)
    (approx : ∀ i j, (A i j : ZMod (m^120)) =
        ((b i * ∑ k : Fin n, ((m:ℤ)*u i)^k.val*c j k : ℤ) : ZMod (m^120)))
    (small : |A.det| < (d*e)^7*(m:ℤ)^120) : A.det = 0 := by
  have hj : (d*e)^7*(m:ℤ)^120 ∣ A.det := by
    apply aux.pow.mul_dvd
    · rw [mul_pow]
      exact Cuboid.GridCover.divisible A ha hb plus minus cop
    · exact local_lift A m u b c approx
  by_contra hn
  have hv : (d*e)^7*(m:ℤ)^120 ∣ |A.det| := by
    rcases le_total 0 A.det with h|h
    · rwa [abs_of_nonneg h]
    · rwa [abs_of_nonpos h,dvd_neg]
  exact (not_lt_of_ge (Int.le_of_dvd (abs_pos.mpr hn) hv)) small

/-- Binary logs. The four excesses x,y,z,t track how much
larger the four roots are than R H^(13/100). -/
theorem window {U j a v : ℝ} (ht : j-a < 87*U/200)
    (hv : 113*U/200+v ≤ j) (ha : 4*a ≤ j) :
    v ≤ 3*U/200 ∧ 13*U/100+v < a := by constructor <;> linarith

theorem excess {U v A B C D x y z t : ℝ}
    (hJ : v+113*U/200 ≤ A+B+C+D)
    (a : A ≤ x+v+13*U/100+1) (b : B ≤ y+v+13*U/100+1)
    (c : C = z+v+13*U/100) (d : D = t+v+13*U/100) :
    9*U/200-3*v-2 ≤ x+y+z+t := by linarith

noncomputable def base (U v w : ℝ) := 1+6*U/25-2*v+128*w
noncomputable def width (U v : ℝ) := 1+v+59*U/10000
noncomputable def moduli (U v z t : ℝ) := 13*U/25+4*v+2*(z+t)

theorem power_gap {U v w x y z t : ℝ} (hw : 2 ≤ w) (hu : 10^6*w ≤ U)
    (hv : v ≤ 3*U/200) (hx : 0 ≤ x)
    (he : 9*U/200-3*v-2 ≤ x+y+z+t) :
    34224 + 47740*(base U v w-2*x) + 37820*(base U v w-2*y+2*v) +
      134726*width U v < 37820*moduli U v z t := by
  unfold base width moduli
  linarith

theorem mixed_gap {U v w x y z t : ℝ} (hw : 2 ≤ w) (hu : 10^6*w ≤ U)
    (hv : v ≤ 3*U/200) (hx : 0 ≤ x)
    (he : 9*U/200-3*v-2 ≤ x+y+z+t) :
    45 + 9*(base U v w-2*x) + 7*(base U v w-2*y+2*v) +
      57*width U v < 7*moduli U v z t + 120*(59*U/10000) := by
  unfold base width moduli
  linarith

theorem terminal_gap {U v w : ℝ} (hw : 2 ≤ w) (hu : 10^6*w ≤ U)
    (hv : 0 ≤ v) :
    1+base U v w+2*v+128*w < 26*U/100+2*v := by unfold base; linarith

theorem minor_cost {U v w : ℝ} (hw : 2 ≤ w) (hu : 10^6*w ≤ U)
    (hv : v ≤ 3*U/200) :
    width U v ≤ 21*U/1000 ∧ base U v w + 2*v < U/4 ∧
    243*8+243*U/4+14762*v < 300*U ∧ 242*(8+300*U)<73000*U := by
  unfold base width
  constructor
  · linarith
  constructor
  · linarith
  constructor <;> linarith

theorem grid_saving {R V E C : ℝ} (hr : 0<R) (hv : 0<V)
    (hc : C ≤ 2*(R*V)*(V*E)) :
    C/(R*V)^2 ≤ 2*E/R := by
  rw [div_le_div_iff₀ (by positivity) hr]
  nlinarith [mul_le_mul_of_nonneg_right hc hr.le]

theorem record_bound {v z p L : ℝ} (hv : 1 ≤ v)
    (labels : z ≤ 113*L/200 + 171400*v) (packing : p ≤ 259*v) :
    z+2*p+2 ≤ 113*L/200+172000*v := by linarith

theorem improvement : (113:ℚ)/200 + 17/10000 < 3189/5627 ∧
    (113:ℚ)/200 + 172000/(10^10) < 565018/1000000 := by norm_num

#print axioms det_transfer
#print axioms local_lift
#print axioms joint_vanish
#print axioms window
#print axioms excess
#print axioms power_gap
#print axioms mixed_gap
#print axioms terminal_gap
#print axioms minor_cost
#print axioms grid_saving
#print axioms record_bound
#print axioms improvement
end Cuboid.JointDet
