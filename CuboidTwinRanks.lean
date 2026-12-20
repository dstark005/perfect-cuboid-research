import CuboidJointRanks

namespace Cuboid.TwinRanks

/-- The very same pair of abscissas also works after changing the sign of x². -/
theorem opposite {x y z g h D C : ℤ}
    (hg : g^2+y^2=D^2) (hh : h^2+z^2=D^2)
    (hb : x^2+y^2+z^2=D^2) (hc : C=g*h+y*z) :
    (C*(y+z))^2=C*(C-x^2)*(C+D^2) ∧
    (-C*(y-z))^2=(-C)*(-C-x^2)*(-C+D^2) := by
  have hp : C*(g*h-y*z)=D^2*x^2 := by
    rw [hc]
    linear_combination h^2*hg+(D^2-y^2)*hh-D^2*hb
  constructor
  · linear_combination C^2*hb-C*hp-C^2*hc
  · linear_combination C^2*hb+C*hp+C^2*hc

theorem chord {x y z D : ℚ} (he : x^2+y^2+z^2=D^2) (C : ℚ) :
    C*(y+z)-(-C*(y-z))=y*(C-(-C)) ∧
    y^2-(D^2-x^2)-C-(-C)= -z^2 := by
  exact ⟨by ring,by linarith⟩

/-- Translation by the only nonzero rational two-torsion point of
nonsingular reduction at an unshared prime of D. -/
theorem shifted_square {x D u v : ℚ} (he : v^2=u*(u-x^2)*(u+D^2))
    (hu : u ≠ x^2) {t : ℚ} (ht : u=t^2) (hn : t ≠ 0) :
    x^2+x^2*(x^2+D^2)/(u-x^2)=(x*v/(t*(u-x^2)))^2 := by
  have h : u-x^2 ≠ 0 := sub_ne_zero.mpr hu
  field_simp
  linear_combination -x^2*he - x^2*(u-x^2)*(u+D^2)*ht

/-- Points with first coordinates detecting the shared prime factors. -/
theorem half_point {a b c x D : ℚ} (hx : a^2-b^2=x^2) (hd : c^2-a^2=D^2) :
    let u := (a+b)*(a+c)
    let v := (a+b)*(a+c)*(b+c)
    v^2=u*(u-x^2)*(u+D^2) := by
  dsimp
  rw [show (a+b)*(a+c)-x^2=(a+b)*(b+c) by linear_combination hx,
      show (a+b)*(a+c)+D^2=(a+c)*(b+c) by linear_combination -hd]
  ring

theorem half_parameters {x y g h D : ℚ} (hy : y ≠ 0)
    (hg : g^2+y^2=D^2) (hh : h^2=x^2+y^2) :
    (x*D/y)^2-(x*g/y)^2=x^2 ∧ (D*h/y)^2-(x*D/y)^2=D^2 ∧
    (x*D/y+x*g/y)*(x*D/y+D*h/y)=x*D*(D+g)*(x+h)/y^2 := by
  refine ⟨?_,?_,?_⟩
  · field_simp; linear_combination -x^2*hg
  · field_simp; linear_combination D^2*hh
  · field_simp

theorem flat {x D f : ℚ} (h : x^2+f^2=D^2) :
    (x*D*f)^2=x*D*(x*D-x^2)*(x*D+D^2) := by
  linear_combination x^2*D^2*h

/-- The only two-torsion in M other than zero is T, which is not a
double. Passing to 2M lets the elementary independence test apply. -/
theorem nonsingular {A : Type*} [AddCommGroup A] (M : AddSubgroup A) (P Q T : A)
    (hp : P ∈ M) (hq : Q ∈ M)
    (h2 : ∀ R ∈ M, R+R=0 → R=0 ∨ R=T)
    (ht : ∀ R ∈ M, R+R ≠ T)
    (hnd : ∀ V : A, V=P ∨ V=Q ∨ V=P+Q →
      ∀ R ∈ M, V ≠ R+R ∧ V ≠ R+R+T)
    (m n : ℤ) (hr : m • P+n • Q=0) : m=0 ∧ n=0 := by
  let K : AddSubgroup A :=
    { carrier := {U : A | ∃ R ∈ M, U=R+R}
      zero_mem' := ⟨0,M.zero_mem,by simp⟩
      add_mem' := by
        rintro a b ⟨u,hu,rfl⟩ ⟨v,hv,rfl⟩
        exact ⟨u+v,M.add_mem hu hv,by abel⟩
      neg_mem' := by
        rintro a ⟨u,hu,rfl⟩
        exact ⟨-u,M.neg_mem hu,neg_add _ _⟩ }
  have hk : ∀ U ∈ K, U+U=0 → U=0 := by
    rintro _ ⟨R,hR,rfl⟩ he
    exact (h2 _ (M.add_mem hR hR) he).resolve_right (ht R hR)
  have hs (V : A) (hV : V ∈ M) (h : V=P ∨ V=Q ∨ V=P+Q) :
      ∀ U ∈ K, U+U ≠ V+V := by
    rintro _ ⟨R,hR,rfl⟩ he
    have hd := h2 (V-(R+R)) (M.sub_mem hV (M.add_mem hR hR)) (by
      rw [show V-(R+R)+(V-(R+R))=V+V-(R+R+(R+R)) by abel, he, sub_self])
    rcases hd with h0|hT
    · exact (hnd V h R hR).1 (sub_eq_zero.mp h0)
    · exact (hnd V h R hR).2 (by rw [add_comm]; exact sub_eq_iff_eq_add.mp hT)
  have hsum := hs (P+Q) (M.add_mem hp hq) (Or.inr (Or.inr rfl))
  rw [show P+Q+(P+Q)=P+P+(Q+Q) by abel] at hsum
  apply JointRanks.independence (P+P) (Q+Q) K ⟨P,hp,rfl⟩ ⟨Q,hq,rfl⟩ hk
    (hs P hp (Or.inl rfl)) (hs Q hq (Or.inr (Or.inl rfl))) hsum m n
  rw [zsmul_add,zsmul_add,add_add_add_comm,hr,zero_add]

/-- A product used twice to read the class of C from the gcds. -/
theorem paired {a b c v w : ℤ} (hv : a^2+b^2=v^2) (hw : a^2+c^2=w^2) :
    ((a+v)*(a+w)+b*c)^2=2*(a+v)*(a+w)*(a^2+v*w+b*c) := by
  linear_combination c^2*hv + (v^2-a^2)*hw

theorem paired_body {D g h y z : ℤ} (hg : g^2+y^2=D^2) (hh : h^2+z^2=D^2) :
    ((D+g)*(D+h)+y*z)^2=2*(D+g)*(D+h)*(D^2+g*h+y*z) := by
  linear_combination z^2*hg + (D^2-g^2)*hh

theorem adjacent {x y z g h D C : ℤ}
    (hg : g^2+y^2=D^2) (hh : h^2+z^2=D^2)
    (hb : x^2+y^2+z^2=D^2) (hc : C=g*h+y*z) (hC : C ≠ 0) :
    (C+x^2)*(C+D^2)=C*(g+h)^2 := by
  have he := (JointRanks.opposite hg hh hb hc).1
  apply mul_left_cancel₀ hC
  linear_combination -he

/-- The translate by (0,0) exchanges the two possible denominators. -/
theorem invert {x y z D : ℚ} (hx : x ≠ 0) (hy : y ≠ 0)
    (hz : z ≠ 0) (hd : D ≠ 0) :
    x^2*D^2/(x*z/y)^2=(D*y/z)^2 ∧ x^2*D^2/(D*z/y)^2=(x*y/z)^2 := by
  constructor <;> field_simp

/-- At the larger power of 2 exactly R is shallow. At a prime
where z dominates, both translates reduce to the same two-torsion. -/
theorem swapped {A : Type*} [AddCommGroup A] (R S : A) (K L M : AddSubgroup A)
    (hR : R ∈ K) (hS : S ∈ K) (hK : ∀ T ∈ K, T+T=0 → T=0)
    (hr : R ∉ L) (hs : S ∈ L) (hrr : R+R ∈ L)
    (hrm : R+S ∈ M) (hsm : S ∉ M) (hssm : S+S ∈ M)
    (m n : ℤ) (hrel : m • R+n • S=0) : m=0 ∧ n=0 := by
  have rs : R+S ∉ L := fun h => hr (by simpa using L.sub_mem h hs)
  have hss := L.add_mem hs hs
  have hrr' : R+S+(R+S) ∈ L := by rw [add_add_add_comm]; exact L.add_mem hrr hss
  have h : m • (R+S)+(n-m) • S=0 := by
    rw [zsmul_add,sub_zsmul,show m • R+m • S+(n • S+ -(m • S))=m • R+n • S by abel,hrel]
  have hh := JointRanks.two_places (R+S) S K L M (K.add_mem hR hS) hS hK rs hrr'
    hss hrm hsm hssm m (n-m) h
  omega

theorem area_triangle {x y z g h D : ℤ}
    (hg : g^2=x^2+z^2) (hh : h^2=x^2+y^2) (hd : x^2+y^2+z^2=D^2) :
    (x*D)^2+(y*z)^2=(g*h)^2 := by
  rw [mul_pow, mul_pow, mul_pow, hg, hh, ← hd]
  ring

/-- A prime carrying an odd exponent of a row scale. If the first
coordinate of the flat point has even valuation, the body exponent is odd. -/
theorem odd_body {vx vd : ℕ} (h : min vx vd % 2=1) (he : (vx+vd)%2=0) :
    vd%2=1 := by omega

/-- A class in the span of the other two classes is their product
if its two projections are both odd. -/
theorem forced_product {A : Type*} [AddCommGroup A]
    (f g : A →+ ZMod 2) (u v w : A)
    (hu' : g u=0) (hv : f v=0)
    (hw : f w=1) (hw' : g w=1)
    (h : w=0 ∨ w=u ∨ w=v ∨ w=u+v) : w=u+v := by
  rcases h with h|h|h|h
  · rw [h,map_zero] at hw; contradiction
  · rw [h,hu'] at hw'; contradiction
  · rw [h,hv] at hw; contradiction
  · exact h

/-- If every row has its flat class equal to the product of its two
gcd labels, their product would give a square area. Each label occurs
twice except for the extra factor two on the largest even edge. -/
theorem class_sum {A : Type*} [AddCommGroup A] (two a b c d e f u v w : A)
    (h2 : ∀ t : A, t+t=0)
    (hx : u=(a+e)+(b+f))
    (hy : v=(a+d)+(c+f))
    (hz : w=(b+d)+(c+e)+two) :
    u+v+w=two := by
  rw [hx,hy,hz]
  calc
    _ = (a+a)+(b+b)+(c+c)+(d+d)+(e+e)+(f+f)+two := by abel
    _ = two := by rw [h2 a,h2 b,h2 c,h2 d,h2 e,h2 f]; simp

/-- The halves used in the square-class test really double to the
points of abscissa (xD/y)² and (xD/z)² on the first curve. -/
theorem half_double {a b c x D : ℚ} (hx : a^2-b^2=x^2) (hd : c^2-a^2=D^2) :
    let u := (a+b)*(a+c)
    let v := u*(b+c)
    u^2+x^2*D^2=2*a*v := by
  dsimp
  rw [← hx,← hd]
  ring

/-- At the place where the numerator is singular, its translate by T
is nonsingular. Two complementary places force independence. -/
theorem crossed {A : Type*} [AddCommGroup A] (R S T : A)
    (L M : AddSubgroup A) (ht : T+T=0)
    (hd : ∀ V : A, (V+V)+(V+V)=0 → V+V=0)
    (hR : ∃ V, R=V+V) (hS : ∃ V, S=V+V)
    (hr : R ∉ L) (hrt : R+T ∈ L) (hs : S ∈ L)
    (hrm : R ∈ M) (hsm : S ∉ M) (hstm : S+T ∈ M)
    (m n : ℤ) (he : m • R+n • S=0) : m=0 ∧ n=0 := by
  let K : AddSubgroup A :=
    { carrier := {U : A | ∃ V : A, U=V+V}
      zero_mem' := ⟨0,by simp⟩
      add_mem' := by
        rintro _ _ ⟨u,rfl⟩ ⟨v,rfl⟩
        exact ⟨u+v,by abel⟩
      neg_mem' := by
        rintro _ ⟨u,rfl⟩
        exact ⟨-u,neg_add _ _⟩ }
  have hk : ∀ U ∈ K, U+U=0 → U=0 := by
    rintro _ ⟨V,rfl⟩ h
    exact hd V h
  have hrr := L.add_mem hrt hrt
  have hss := M.add_mem hstm hstm
  rw [add_add_add_comm,ht,add_zero] at hrr hss
  exact JointRanks.two_places R S K L M hR hS hk hr hrr (L.add_mem hs hs)
    hrm hsm hss m n he

/-- A positive even residual exponent at an already shared prime
requires at least a cube in the body. -/
theorem cube_needed {body share : ℕ} (hs : 0 < share) (hb : share < body)
    (he : (body-share)%2=0) : 3 ≤ body := by omega

/-- The flat point doubles to a point with x-coordinate (xD/f)².
This is the numerator of the same duplication formula as half_double. -/
theorem flat_double (x D : ℚ) :
    (x*D)^2+x^2*D^2=2*(x*D)*(x*D) := by ring

/-- The translation used at a prime of xD, for t equal to y,z or f. -/
theorem flip_double (x D t : ℚ) (hx : x ≠ 0) (hd : D ≠ 0) (ht : t ≠ 0) :
    -(x^2*D^2)/(x*D/t)^2= -t^2 := by field_simp

#print axioms flat_double
#print axioms flip_double
#print axioms cube_needed
/-- If an odd multiple of R is an even multiple of S, then at
every place where both doubles are nonsingular, R is nonsingular. -/
theorem oriented {A : Type*} [AddCommGroup A] (R S : A) (M : AddSubgroup A)
    (hr : R+R ∈ M) (hs : S+S ∈ M)
    (a b : ℤ) (he : (2*b+1) • R=(2*a) • S) : R ∈ M := by
  rw [add_zsmul,mul_comm 2 b,mul_zsmul,mul_comm 2 a,mul_zsmul,
      two_zsmul,two_zsmul,one_zsmul] at he
  have h := M.sub_mem (M.zsmul_mem hs a) (M.zsmul_mem hr b)
  rwa [← he,add_comm,add_sub_cancel_right] at h

theorem fourth_power_needed {body share : ℕ} (hs : 0 < share) (hb : share < body)
    (he : body%2=0) (ht : share%2=0) : 4 ≤ body := by omega

#print axioms oriented
#print axioms fourth_power_needed
#print axioms crossed
#print axioms half_double
#print axioms odd_body
#print axioms forced_product
#print axioms class_sum
#print axioms paired
#print axioms paired_body
#print axioms adjacent
#print axioms invert
#print axioms swapped
#print axioms area_triangle
#print axioms opposite
#print axioms chord
#print axioms shifted_square
#print axioms half_point
#print axioms half_parameters
#print axioms flat
#print axioms nonsingular
end Cuboid.TwinRanks
