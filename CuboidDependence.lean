import CuboidSevenCover

/-! Algebraic and local implications of the common triangle test.
The formal subgroup and elliptic curve facts are separate written inputs. -/
namespace Cuboid.Dependence

section Group
variable {G : Type*} [AddCommGroup G]

theorem odd_on_two (n : ℤ) (T : G) (ht : (2:ℤ) • T = 0) (hn : n%2=1) :
    n • T = T := by
  rw [show n = n/2*2+1 by omega, add_zsmul, mul_zsmul, ht, smul_zero, zero_add, one_smul]

/-- This works in the quotient at every depth separately. -/
theorem joint_zero {a b i j : ℤ} {P : G} (h : i*a+j*b=1) :
    a • P = 0 ∧ b • P = 0 ↔ P = 0 := by
  constructor
  · rintro ⟨ha,hb⟩
    calc
      P = (i*a+j*b) • P := by rw [h, one_smul]
      _ = 0 := by rw [add_zsmul, mul_zsmul, mul_zsmul, ha, hb, smul_zero, smul_zero, zero_add]
  · rintro rfl
    simp

theorem joint_odd {a b i j : ℤ} {P T : G} (h : i*a+j*b=1)
    (ha : a%2=1) (hb : b%2=1) (ht : (2:ℤ) • T = 0) :
    a • P = T ∧ b • P = T ↔ P = T := by
  have q := joint_zero (P:=P-T) h
  simpa only [smul_sub, odd_on_two a T ht ha, odd_on_two b T ht hb,
    sub_eq_zero] using q

theorem joint_mixed {a b i j : ℤ} {P T : G} (h : i*a+j*b=1)
    (ha : a%2=0) (hb : b%2=1) (ht : (2:ℤ) • T = 0) :
    a • P = 0 ∧ b • P = T ↔ P = T := by
  have e : a • T = 0 := by rw [show a=a/2*2 by omega, mul_zsmul, ht, smul_zero]
  have q := joint_zero (P:=P-T) h
  simpa only [smul_sub, e, sub_zero, odd_on_two b T ht hb, sub_eq_zero] using q

theorem no_common_mixed {a b : ℤ} {P T : G} (ha : a%2=0) (hb : b%2=1)
    (ht : (2:ℤ) • T = 0) (hne : T ≠ 0) (h1 : a • P = T) (h2 : b • P = T) :
    False := by
  have e : a • T = 0 := by rw [show a=a/2*2 by omega, mul_zsmul, ht, smul_zero]
  apply hne
  calc
    T = b • (a • P) := by rw [h1,odd_on_two b T ht hb]
    _ = 0 := by rw [smul_comm, h2,e]

/-- If the two chords are odd multiples, the two halves differ from the
naive halves by exactly the same element of order dividing two. -/
theorem lift_odd {A B W : G} {n k : ℤ}
    (h1 : A+B = (n+k) • W) (h2 : A-B = (n-k) • W) :
    ∃ T : G, (2:ℤ) • T = 0 ∧ A=n • W+T ∧ B=k • W+T := by
  rw [add_zsmul] at h1
  rw [sub_zsmul] at h2
  refine ⟨A-n • W, ?_, ?_, ?_⟩
  · rw [two_zsmul]
    calc
      _ = (A+B)+(A-B)-(n • W+n • W) := by abel
      _ = 0 := by rw [h1,h2]; abel
  · abel
  · calc
      B = A-(A-B) := by abel
      _ = k • W+(A-n • W) := by rw [h2]; abel

/-- With unequal parities the same two halves are odd multiples of one point. -/
theorem lift_mixed {A B P : G} {n k : ℤ} (hn : n%2=1) (hk : k%2=1)
    (h1 : A+B = (n+k) • P) (h2 : A-B = (n-k) • P) :
    ∃ U : G, (2:ℤ) • U = (2:ℤ) • P ∧ A=n • U ∧ B=k • U := by
  obtain ⟨T,ht,r,s⟩ := lift_odd h1 h2
  exact ⟨P+T, by rw [smul_add,ht,add_zero],
    by rw [smul_add,odd_on_two n T ht hn,r],
    by rw [smul_add,odd_on_two k T ht hk,s]⟩

end Group

theorem parity_halves {a b : ℤ} (ha : a%2=1) (hb : b%2=1) :
    (a+b)/2+(a-b)/2=a ∧ (a+b)/2-(a-b)/2=b ∧
    ((a+b)/2)%2 ≠ ((a-b)/2)%2 := by omega

/-- c,v are the negatives of the chord abscissas for rotations u and -r.
The two Vieta expressions use u=(D+k)/(x+g), r=(D-k)/(x+g). -/
theorem rotation_chords {K : Type*} [Field K] {D x k g z : K}
    (hx : x+g ≠ 0) (h1 : D^2-k^2=z^2) (h2 : g^2-x^2=z^2) :
    let u := (D+k)/(x+g)
    let r := (D-k)/(x+g)
    (1-u*r)^2*D^2 = x^2*(u+r)^2 ∧
    (u-r)*(1+u*r)*D^2 = g*k*(u+r)^2 := by
  dsimp
  have eu : ((D+k)/(x+g))*((D-k)/(x+g)) = (g-x)/(x+g) := by
    field_simp
    linear_combination h1-h2
  rw [eu]
  constructor <;> field_simp <;> ring

/-- In the odd-prime valuation calculation a,b are v(c),v(v).
The valuation of c-v gives min(a,b) unless they agree. -/
theorem common_parts (a b X Y Z D : ℤ) (hx : 0 ≤ X) (hy : 0 ≤ Y)
    (hz : 0 ≤ Z) (hd : 0 ≤ D)
    (prim : X+Y=0 ∨ X+Z=0 ∨ X+D=0 ∨ Y+Z=0 ∨ Y+D=0 ∨ Z+D=0)
    (prod : a+b=2*(X-D))
    (diff : (a=b ∧ a ≤ Y+Z-2*D) ∨ (a≠b ∧ min a b=Y+Z-2*D)) :
    max 0 (min a b) = min X (Y+Z) ∧
    max 0 (min (-a) (-b)) = min D (Y+Z) ∧
    max 0 (min a (-b)) + max 0 (min (-a) b) = 2*min X D := by
  omega

theorem two_depths (j J a b : ℤ) (hJ : j+2 ≤ J)
    (h : a+b=2*J) (d : (a=b ∧ a ≤ j+1) ∨ (a≠b ∧ min a b=j+1)) :
    min a b=j+1 ∧ max a b=2*J-j-1 ∧ a≠b := by omega

/-- A pole in either rotation forces the chosen z to be too even. -/
theorem force_translation {j e t : ℤ} (he : 2*j ≤ e)
    (ht : 0 ≤ t) (cost : 2*j=2+e+t) : False := by omega

theorem rotation_products {K : Type*} [CommRing K] {s t p q l D x k g y z : K}
    (a : D+k=l*s*q) (b : D-k=l*t*p) (c : x+g=l*t*q) (d : g-x=l*s*p)
    (e : D^2-k^2=z^2) (f : k^2-x^2=y^2) :
    z^2=l^2*s*t*p*q ∧ 4*y^2=l^2*(s^2-t^2)*(q^2-p^2) := by
  have vk : 2*k = l*(s*q-t*p) := by linear_combination a-b
  have vx : 2*x = l*(t*q-s*p) := by linear_combination c-d
  constructor
  · linear_combination -e + (D-k)*a + (l*s*q)*b
  · rw [show 4*y^2=(2*k)^2-(2*x)^2 by linear_combination -4*f, vk,vx]
    ring

theorem upper_split {r t B C U : ℕ} (hb : B=r*t)
    (hc : 2*C=r^2-t^2) (hu : 2*U=r^2+t^2) (hrt : t ≤ r) :
    B^2+C^2=U^2 := by
  have h : r^2=t^2+2*C := by have := Nat.pow_le_pow_left hrt 2; omega
  rw [hb]
  apply mul_left_cancel₀ (show (4:ℕ) ≠ 0 by decide)
  calc
    4*((r*t)^2+C^2) = (2*r*t)^2 + (r^2-t^2)^2 := by rw [← hc]; ring
    _ = (2*U)^2 := by rw [hu]; nlinarith [congrArg (fun z : ℕ => z^2) h]
    _ = 4*U^2 := by ring

def Triangle (a b c d e u : ℕ) : Prop :=
  a = 1 ∧ d = 1 ∧ e = 1 ∧ b^2+c^2=u^2

/-- a,b,c,d,e,u correspond to ol, oh, lh, oD, lD, hD gcds. -/
theorem common_triangle {a b c d e u : ℕ}
    (odd : (a=1 ∧ d=1 ∧ e=1 ∧ (a*b)^2+c^2=(e*u)^2) ∨
      (a=1 ∧ d=1 ∧ e=1 ∧ (a*c)^2+b^2=(d*u)^2) ∨
      (a=1 ∧ d=1 ∧ e=1 ∧ ∃ r t : ℕ, b=r*t ∧ 2*c=r^2-t^2 ∧ 2*u=r^2+t^2 ∧ t ≤ r)) :
    Triangle a b c d e u := by
  rcases odd with ⟨r,s,t,v⟩|⟨r,s,t,v⟩|⟨r,s,t,i,j,x,y,z,h⟩
  · exact ⟨r,s,t, by simpa [r,t] using v⟩
  · exact ⟨r,s,t, by simpa [r,s,add_comm] using v⟩
  · exact ⟨r,s,t, upper_split x y z h⟩

/-- L = log2 H, u = log2 U. Heights use the generator forced by the triangle. -/
theorem seed_size {u L h : ℝ} (hl : 1 ≤ L)
    (cost : (u-2/3 ≤ 2*h ∧ 34*h ≤ L+1) ∨
            (2*u-2/3 ≤ 2*h ∧ 16*h ≤ L+1)) :
    u ≤ 1+L/16 := by rcases cost with c|c <;> linarith

theorem index_count {L u h s : ℝ} (hl : 1 ≤ L) (hu : 2 ≤ u)
    (hh : u-2/3 ≤ 2*h) (hs : 1 ≤ s) (cost : (s-1)*h ≤ L+1) :
    s ≤ 4*L ∧ (L/32 ≤ u → s ≤ 193) := by
  have q := mul_le_mul_of_nonneg_left (show u/3 ≤ h by linarith) (sub_nonneg.mpr hs)
  constructor
  · nlinarith [mul_le_mul_of_nonneg_left hu (sub_nonneg.mpr hs)]
  · intro big
    by_contra! bad
    nlinarith [mul_le_mul_of_nonneg_left big (sub_nonneg.mpr hs),
      mul_pos (sub_pos.mpr bad) (show 0 < L by linarith)]

theorem indices13 {a b : ℕ} (h : a^2+b^2 ≤ 193) : a ≤ 13 ∧ b ≤ 13 := by
  constructor
  · by_contra! bad
    have h1 := Nat.pow_le_pow_left (show 14 ≤ a by omega) 2
    norm_num at h1
    omega
  · by_contra! bad
    have h1 := Nat.pow_le_pow_left (show 14 ≤ b by omega) 2
    norm_num at h1
    omega

/-- t = H^(1/32). In the second interval we even allow equal indices. -/
theorem count_aggregate {L t small large : ℝ} (ht : 0 ≤ t) (hl : L ≤ 32*t)
    (hs : small ≤ 3*t*(4*L)) (hb : large ≤ 3*(2*t^2)*91) :
    small+large ≤ 930*t^2 := by
  nlinarith [mul_le_mul_of_nonneg_left hl ht]

/-- Euclid's parameters bound the cost of a triangle even with
independent points. z is the smaller of b and a-b. -/
theorem triangle_product {a b z : ℝ}
    (ha : 0 ≤ a) (hb : 0 ≤ b) (h : b ≤ a)
    (hs : z ≤ b) (ht : z ≤ a-b) :
    a^5*z ≤ (a^2-b^2)*(2*a*b)*(a^2+b^2) := by
  have le : a*z ≤ 2*b*(a-b) := by
    rcases le_total b (a-b) with g|g
    · nlinarith [mul_le_mul_of_nonneg_left hs ha, mul_le_mul_of_nonneg_left g hb]
    · nlinarith [mul_le_mul_of_nonneg_left ht ha,
        mul_le_mul_of_nonneg_right g (sub_nonneg.mpr h)]
  calc
    _ = a^4*(a*z) := by ring
    _ ≤ a^4*(2*b*(a-b)) := mul_le_mul_of_nonneg_left le (by positivity)
    _ ≤ ((a+b)*a*(a^2+b^2))*(2*b*(a-b)) := by
      apply mul_le_mul_of_nonneg_right _ (by have := sub_nonneg.mpr h; positivity)
      rw [show a^4=(a*a)*a^2 by ring]
      exact mul_le_mul (mul_le_mul_of_nonneg_right (by linarith) ha)
        (by nlinarith) (by positivity) (by positivity)
    _ = _ := by ring

#print axioms joint_odd
#print axioms lift_mixed
#print axioms common_parts
#print axioms upper_split
#print axioms common_triangle
#print axioms seed_size
#print axioms index_count
#print axioms count_aggregate
#print axioms triangle_product
end Cuboid.Dependence
