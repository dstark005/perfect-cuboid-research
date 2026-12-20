import CuboidGaussianABC

/-!
Two rational functions for each pair among x,y,z,iD. Numeric logarithms
are in bits. The interpretation at number field places, the external abc
estimate, and the application to ranks are written parts of the argument.
-/
namespace Cuboid.SharedABC

section Forms
variable {R : Type*} [CommRing R]

theorem base_product {X Y Z D g k : R}
    (hd : X^2+Y^2+Z^2 = D^2) (hg : X^2+Z^2 = g^2) (hk : X^2+Y^2 = k^2) :
    (g*k+Y*Z)*(g*k-Y*Z) = X^2*D^2 := by
  linear_combination X^2 * hd - k^2 * hg - (X^2+Z^2) * hk

theorem sign_products {X D C g k : R}
    (h : C^2+X^2*D^2 = 2*C*g*k) (s : g^2+k^2 = D^2+X^2) :
    (C+X^2)*(D^2+C) = C*(g+k)^2 ∧
    (C-X^2)*(D^2-C) = C*(g-k)^2 := by
  constructor
  · linear_combination h - C * s
  · linear_combination -h - C * s

theorem differences {X Y Z D C f : R} (h : C^2-X^2*D^2 = 2*C*Y*Z)
    (hf : D^2-X^2 = f^2) :
    (D*(C+X^2))^2 - (X*(D^2+C))^2 = 2*C*Y*Z*f^2 ∧
    (D*(C-X^2))^2 - (X*(D^2-C))^2 = 2*C*Y*Z*f^2 := by
  constructor <;> linear_combination (D^2-X^2)*h + 2*C*Y*Z*hf

theorem twist_square {X Y Z D C F A B f s N w : R}
    (hp : A*B = D*X*C*s^2) (hd : A^2-B^2 = 2*C*Y*Z*f^2)
    (hw : 2*N*X*Y*Z*D = w^2) (hF : F = A*B*(A^2-B^2)) :
    N*F = (w*C*s*f)^2 := by
  rw [hF,hp,hd]
  linear_combination (C*s*f)^2 * hw

theorem normalized_signs (A B T S : R) :
    (B*S+A*T)^2-(B*T+A*S)^2 = (B^2-A^2)*(S^2-T^2) ∧
    (B*S-A*T)^2-(B*T-A*S)^2 = (B^2-A^2)*(S^2-T^2) := by
  constructor <;> ring

theorem together {A B T S q : R} (h : q ∣ B*T-A*S) (hT : q ∣ S^2-T^2)
    (hs : IsCoprime q S) : q ∣ B*S-A*T := by
  have hd : q ∣ S * (B*S-A*T) := by
    rw [show S*(B*S-A*T) = B*(S^2-T^2)+T*(B*T-A*S) by ring]
    exact dvd_add (dvd_mul_of_dvd_right hT _) (dvd_mul_of_dvd_right h _)
  obtain ⟨a,b,hb⟩ := hs
  calc
    q ∣ (a*q + b*S) * (B*S-A*T) := by
      rw [add_mul, mul_assoc b]
      exact dvd_add (dvd_mul_of_dvd_left (dvd_mul_left _ _) _)
        (dvd_mul_of_dvd_right hd _)
    _ = B*S-A*T := by rw [hb,one_mul]

theorem gain_at_other_sign {A B T S q : R}
    (ht : q ∣ S^2-T^2) (hr : q ∣ B^2-A^2)
    (hs : IsCoprime q S) (hu : IsCoprime q (B*T+A*S)) :
    q ∣ B*T-A*S ∧ q ∣ B*S-A*T := by
  have h : q ∣ (B*T+A*S)*(B*T-A*S) := by
    rw [show (B*T+A*S)*(B*T-A*S) = (B^2-A^2)*S^2-B^2*(S^2-T^2) by ring]
    exact dvd_sub (dvd_mul_of_dvd_left hr _) (dvd_mul_of_dvd_right ht _)
  have he := hu.dvd_of_dvd_mul_left h
  exact ⟨he,together he ht hs⟩

theorem avoid_both {K : Type*} [Field K] {x y : K} (h2 : (2:K) ≠ 0)
    (hx : x ≠ 0) : x+y ≠ 0 ∨ x-y ≠ 0 := by
  by_contra! h
  apply mul_ne_zero h2 hx
  linear_combination h.1 + h.2

end Forms

theorem fourth_power_gain {e k n a : ℕ} (hk : 1 ≤ k)
    (he : 4*k ≤ e) (hn : n ≤ 1) (ha : 2*a = e+n) :
    2*k-1+n ≤ a-1 ∧ k ≤ a-1 := by omega

theorem height_input {U V d y z : ℕ}
    (hp : U*V*d = y) (hd : (V^2-U^2)*d = 2*z) (hle : U ≤ V) :
    V^2*d ≤ y+2*z := by
  have h : U^2*d ≤ U*V*d := Nat.mul_le_mul_right d (by nlinarith)
  rw [← hp,← hd,Nat.sub_mul]
  have he : U^2*d ≤ V^2*d := Nat.mul_le_mul_right d (by nlinarith)
  omega

theorem pair_logs {l G u v a b t h₁ h₂ : ℝ}
    (ht : 2*t ≤ 1+2*l-(G-u-v))
    (hh₁ : h₁ ≤ 2*(1+t+l-u-a)) (hh₂ : h₂ ≤ 2*(1+t+l-u-b))
    (h : 2*v ≤ a+b) :
    h₁+h₂ ≤ 8*l+6-2*G-2*(u+v) := by linarith

theorem rad_logs {r₁ r₂ h₁ h₂ w₁ w₂ d M : ℝ}
    (ha : 2*r₁+2*r₂+2*d ≤ w₁+w₂)
    (hb : w₁ ≤ M+2*h₁+1) (hc : w₂ ≤ M+2*h₂+1) :
    r₁+r₂ ≤ h₁+h₂+M+1-d := by linarith

theorem pair_abc {q l G u v h₁ h₂ r₁ r₂ M d K : ℝ}
    (hq : 0 ≤ q)
    (h : h₁+h₂ ≤ 8*l+6-2*G-2*(u+v))
    (hr : r₁+r₂ ≤ h₁+h₂+M+1-d)
    (ha : (q-1)*h₁ ≤ q*r₁ + (q-1)*K)
    (hb : (q-1)*h₂ ≤ q*r₂ + (q-1)*K) :
    q*(d-M-1) ≤ 8*l+6-2*G-2*(u+v)+2*(q-1)*K := by
  linarith only [h, ha, hb, mul_le_mul_of_nonneg_left hr hq]

theorem opposite {q l G u v M K a b : ℝ} (hq : 0 ≤ q)
    (ha : q*(a-M-1) ≤ 8*l+6-2*G-2*(u+v)+2*(q-1)*K)
    (hb : q*(b-M-1) ≤ 8*l+6-2*G-2*(v+u)+2*(q-1)*K)
    (hu : u ≤ a) (hv : v ≤ b) :
    q*(u+v-2*M-2) ≤ 16*l+12-4*G-4*(u+v)+4*(q-1)*K := by
  linarith only [ha,hb,mul_le_mul_of_nonneg_left hu hq,mul_le_mul_of_nonneg_left hv hq]

theorem sum_six {q l G a b c M K e f g : ℝ} (hs : G = a+b+c)
    (ha : q*(a+e-2*M-2) ≤ 16*l+12-4*G-4*a+4*(q-1)*K)
    (hb : q*(b+f-2*M-2) ≤ 16*l+12-4*G-4*b+4*(q-1)*K)
    (hc : q*(c+g-2*M-2) ≤ 16*l+12-4*G-4*c+4*(q-1)*K) :
    q*(G+e+f+g-6*M-6) ≤ 48*l+36-16*G+12*(q-1)*K := by
  linarith only [ha,hb,hc,hs,congrArg (fun x : ℝ => q*x) hs]

theorem sandwich {q L K G M : ℝ} (hq : 0 ≤ q)
    (ha : (q-4)*L ≤ q*G + (5*q-4)+2*(q-1)*K)
    (hb : q*(G-6*M-6) ≤ 48*L+36-16*G+12*(q-1)*K) :
    (q^2-36*q-64)*L ≤ 6*q^2*M+(q+16)*((5*q-4)+2*(q-1)*K)+
      q*(6*q+36+12*(q-1)*K) := by
  linarith only [mul_le_mul_of_nonneg_left ha (show 0 ≤ q+16 by linarith),
      mul_le_mul_of_nonneg_left hb hq]

theorem lower_38 {L G M K : ℝ} (hk : 1 ≤ K) (hl : 100000*K ≤ L)
    (ha : 34*L ≤ 38*G+186+74*K)
    (hb : 38*(G-6*M-6) ≤ 48*L+36-16*G+444*K) :
    L < 1000*M ∧ 894*L < 1000*G := by constructor <;> linarith

theorem bounds_144 {L G W M K : ℝ} (hk : 1 ≤ K) (hl : 100000*K ≤ L)
    (ha : 140*L ≤ 144*W+716+286*K) (hw : W ≤ G)
    (hb : 144*(G-6*M-6) ≤ 48*L+36-16*G+1716*K) (hc : 2*G+M ≤ 4*L) :
    124*L < 1000*M ∧ 972*L < 1000*W ∧ 100*G < 186*L := by
  refine ⟨?_,?_,?_⟩ <;> linarith

theorem lower_1024 {L G M K : ℝ} (hk : 1 ≤ K) (hl : 100000*K ≤ L)
    (ha : 1020*L ≤ 1024*G+5116+2046*K)
    (hb : 1024*(G-6*M-6) ≤ 48*L+36-16*G+12276*K) :
    16*L < 100*M := by linarith

theorem short_exclusion {L M t u : ℝ} (hl : 100000 ≤ L)
    (ht : M ≤ 8*t+8/3) (hu : M ≤ 4*u+4/3) :
    (L < 1000*M → L+1 < 10000*t) ∧
    (124*L < 1000*M → L+1 < 65*t ∧ 2*(L+1) < 65*u) := by
  constructor
  · intro h
    linarith
  · intro h
    constructor <;> linarith

theorem small_label {L G W M A m K : ℝ} (hk : 1 ≤ K) (hl : 100000*K ≤ L)
    (hg : 972*L < 1000*W) (hw : W ≤ G) (hm : W ≤ m+A)
    (h : 144*(A-2*M-2) ≤ 16*L+12-4*G-4*A+572*K) :
    (1000*m ≤ 124*L → 848*L < 1000*A ∧ 39*L < 100*M) ∧
    (M = m → 3*L < 10*M) := by
  constructor
  · intro e
    constructor <;> linarith
  · intro e
    linarith

theorem triangle_growth {B C U D : ℝ} (hb : 1 ≤ B) (hc : 1 ≤ C)
    (hu : 1 ≤ U) (ht : B^2+C^2=U^2) (h : B*C*U ≤ D)
    (hbu : 1 ≤ U-B) (hcu : 1 ≤ U-C) :
    U^5 ≤ 2*D^2 := by
  have hb' : U ≤ B^2 := by
    nlinarith [mul_le_mul_of_nonneg_right hcu (show 0 ≤ U+C by linarith)]
  have hc' : U ≤ C^2 := by
    nlinarith [mul_le_mul_of_nonneg_right hbu (show 0 ≤ U+B by linarith)]
  have he : U^3 ≤ 2*B^2*C^2 := by
    linear_combination -U*ht + C^2*hb' + B^2*hc'
  have hf : (B*C*U)^2 ≤ D^2 := by
    exact pow_le_pow_left₀ (by have : 0 < B := by linarith
                               have : 0 < C := by linarith
                               have : 0 < U := by linarith
                               positivity) h _
  linarith only [hf,mul_le_mul_of_nonneg_right he (sq_nonneg U)]

theorem triangle_labels {L W A m : ℝ} (hl : 100000 ≤ L)
    (hg : 972*L < 1000*W) (hu : 5*A ≤ 1+2*L) (hm : W ≤ m+A) :
    57*L < 100*m := by linarith

theorem heights_for_relation :
    68 + 400*(32*10000^2)^2 ≤ (10:ℕ)^22 ∧
    640*(500*65^3)^2*(1710*(500*65^3)^2) < (10:ℕ)^40 := by decide

end Cuboid.SharedABC

#print axioms Cuboid.SharedABC.base_product
#print axioms Cuboid.SharedABC.sign_products
#print axioms Cuboid.SharedABC.differences
#print axioms Cuboid.SharedABC.twist_square
#print axioms Cuboid.SharedABC.normalized_signs
#print axioms Cuboid.SharedABC.together
#print axioms Cuboid.SharedABC.gain_at_other_sign
#print axioms Cuboid.SharedABC.avoid_both
#print axioms Cuboid.SharedABC.fourth_power_gain
#print axioms Cuboid.SharedABC.height_input
#print axioms Cuboid.SharedABC.pair_logs
#print axioms Cuboid.SharedABC.rad_logs
#print axioms Cuboid.SharedABC.pair_abc
#print axioms Cuboid.SharedABC.opposite
#print axioms Cuboid.SharedABC.sum_six
#print axioms Cuboid.SharedABC.sandwich
#print axioms Cuboid.SharedABC.lower_38
#print axioms Cuboid.SharedABC.bounds_144
#print axioms Cuboid.SharedABC.lower_1024
#print axioms Cuboid.SharedABC.short_exclusion
#print axioms Cuboid.SharedABC.small_label
#print axioms Cuboid.SharedABC.triangle_growth
#print axioms Cuboid.SharedABC.triangle_labels
#print axioms Cuboid.SharedABC.heights_for_relation
