import CuboidSignedResidual

/-! A single line section and two rational square tests for the whole
cuboid problem. The normalized slope is twice the body diagonal. -/
namespace Cuboid.QuarticLine

def Box : Prop :=
  ∃ D x y z f g h : ℚ, 0 < D ∧ 0 < x ∧ 0 < y ∧ 0 < z ∧
    x^2+y^2+z^2=D^2 ∧ x^2+f^2=D^2 ∧ y^2+g^2=D^2 ∧ z^2+h^2=D^2

def X (D B v : ℚ) : ℚ := v^2+2*D*v+B

def Vieta (D B n p q r s : ℚ) : Prop :=
  p+q+r+s=0 ∧ p*q+p*r+p*s+q*r+q*s+r*s = -4*D^2 ∧
  p*q*r+p*q*s+p*r*s+q*r*s=4*D*B ∧ p*q*r*s= -(B^2+n^2)

def Line : Prop :=
  ∃ D B n p q r s u v : ℚ, 0<D ∧ 0<n ∧ Vieta D B n p q r s ∧
    X D B p * X D B q = u^2 ∧ X D B p * X D B r = v^2

theorem factor {D B n p q r s : ℚ} (e : Vieta D B n p q r s) (w : ℚ) :
    (w-p)*(w-q)*(w-r)*(w-s)=w^4-(2*D*w+B)^2-n^2 := by
  obtain ⟨e₁,e₂,e₃,e₄⟩ := e
  linear_combination -w^3*e₁ + w^2*e₂ - w*e₃ + e₄

theorem other_pair {D B n p q r s : ℚ} (e : Vieta D B n p q r s) :
    (r-s)^2=16*D^2-3*p^2-2*p*q-3*q^2 := by
  obtain ⟨e₁,e₂,_,_⟩ := e
  linear_combination (3*p+3*q+r+s)*e₁ - 4*e₂

theorem faces {D B n f g h : ℚ} (hD : D ≠ 0) :
    Vieta D B n (f+g+h) (f-g-h) (-f+g-h) (-f-g+h) ↔
    f^2+g^2+h^2=2*D^2 ∧ D*B=2*f*g*h ∧
    4*(D^2-f^2)*(D^2-g^2)*(D^2-h^2)=D^2*n^2 := by
  constructor
  · rintro ⟨_,e₂,e₃,e₄⟩
    have A : f^2+g^2+h^2=2*D^2 := by linear_combination -e₂/2
    have C : D*B=2*f*g*h := by linear_combination -e₃/4
    refine ⟨A,C,?_⟩
    linear_combination D^2*(f^2+g^2+h^2-2*D^2)*A + (D*B+2*f*g*h)*C - D^2*e₄
  · rintro ⟨A,C,F⟩
    refine ⟨by ring,?_,?_,?_⟩
    · linear_combination -2*A
    · linear_combination -4*C
    · apply mul_left_cancel₀ (pow_ne_zero 2 hD)
      linear_combination D^2*(f^2+g^2+h^2-2*D^2)*A + (D*B+2*f*g*h)*C - F

theorem shift {D B f g h : ℚ} (A : f^2+g^2+h^2=2*D^2) (C : D*B=2*f*g*h) :
    D*X D B (f+g+h) = 2*(D+f)*(D+g)*(D+h) := by
  unfold X
  linear_combination D*A+C

theorem product {D B n f g h : ℚ} (hD : D ≠ 0) (A : f^2+g^2+h^2=2*D^2)
    (C : D*B=2*f*g*h) (F : 4*(D^2-f^2)*(D^2-g^2)*(D^2-h^2)=D^2*n^2) :
    (D^2-f^2)*(X D B (f+g+h)*X D B (f-g-h))=n^2*(D+f)^2 := by
  have m := shift (f:=f) (g:=-g) (h:=-h) (D:=D) (B:=B)
    (by simpa using A) (by simpa using C)
  rw [← sub_eq_add_neg, ← sub_eq_add_neg] at m
  apply mul_left_cancel₀ (pow_ne_zero 2 hD)
  calc
    _ = (D^2-f^2)*((D*X D B (f+g+h))*(D*X D B (f-g-h))) := by ring
    _ = _ := by rw [shift A C,m]; linear_combination (D+f)^2*F

theorem products {D B n f g h : ℚ} (hD : D ≠ 0) (A : f^2+g^2+h^2=2*D^2)
    (C : D*B=2*f*g*h) (F : 4*(D^2-f^2)*(D^2-g^2)*(D^2-h^2)=D^2*n^2) :
    (D^2-f^2)*(X D B (f+g+h)*X D B (f-g-h))=n^2*(D+f)^2 ∧
    (D^2-g^2)*(X D B (f+g+h)*X D B (-f+g-h))=n^2*(D+g)^2 := by
  refine ⟨product hD A C F,?_⟩
  rw [add_comm f g, show -f+g-h=g-f-h by ring]
  apply product hD
  · linarith
  · linear_combination C
  · linear_combination F

theorem make_test {a w x t : ℚ} (hx : 0 < x) (ha : a=x^2) (ht : a*w=t^2) :
    w=(t/x)^2 := by
  rw [div_pow,eq_div_iff (pow_ne_zero 2 hx.ne'),mul_comm,← ha,ht]

theorem recover {D f n u : ℚ} (hn : 0 < n) (ha : D^2-f^2 ≠ 0)
    (hw : (D^2-f^2)*u^2=n^2*(D+f)^2) : ∃ x : ℚ, 0<x ∧ x^2=D^2-f^2 := by
  have hf : D+f ≠ 0 := by
    intro hh
    exact ha (by linear_combination (D-f)*hh)
  have hu : u ≠ 0 := by
    intro hu
    rw [hu,zero_pow (by decide : 2≠0),mul_zero] at hw
    exact (mul_ne_zero (pow_ne_zero 2 hn.ne') (pow_ne_zero 2 hf)) hw.symm
  refine ⟨|n*(D+f)/u|, abs_pos.mpr (div_ne_zero (mul_ne_zero hn.ne' hf) hu),?_⟩
  rw [sq_abs,div_pow,mul_pow,div_eq_iff (pow_ne_zero 2 hu),hw]

theorem box_iff_line : Box ↔ Line := by
  constructor
  · rintro ⟨D,x,y,z,f,g,h,hD,hx,hy,hz,E,E₁,E₂,E₃⟩
    let B := 2*f*g*h/D
    let n := 2*x*y*z/D
    have hn : 0<n := by unfold n; positivity
    have A : f^2+g^2+h^2=2*D^2 := by linarith
    have C : D*B=2*f*g*h := by unfold B; field_simp
    have ex : D^2-f^2=x^2 := by linarith
    have ey : D^2-g^2=y^2 := by linarith
    have ez : D^2-h^2=z^2 := by linarith
    have F : 4*(D^2-f^2)*(D^2-g^2)*(D^2-h^2)=D^2*n^2 := by
      rw [ex,ey,ez]; unfold n; field_simp; ring
    obtain ⟨a,b⟩ := products hD.ne' A C F
    refine ⟨D,B,n,f+g+h,f-g-h,-f+g-h,-f-g+h,n*(D+f)/x,n*(D+g)/y,hD,hn,
      (faces hD.ne').mpr ⟨A,C,F⟩,make_test hx ex ?_,make_test hy ey ?_⟩
    · rw [mul_pow,a]
    · rw [mul_pow,b]
  · rintro ⟨D,B,n,p,q,r,s,u,v,hD,hn,E,a,b⟩
    let f := (p+q)/2
    let g := (p+r)/2
    let h := (p+s)/2
    have e := E.1
    have ep : f+g+h=p := by unfold f g h; linarith
    have eq : f-g-h=q := by unfold f g h; linarith
    have er : -f+g-h=r := by unfold f g h; linarith
    have es : -f-g+h=s := by unfold f g h; linarith
    obtain ⟨A,C,F⟩ := (faces (B:=B) (n:=n) (f:=f) (g:=g) (h:=h) hD.ne').mp
      (by rw [ep,eq,er,es]; exact E)
    obtain ⟨i,j⟩ := products hD.ne' A C F
    rw [ep,eq,a] at i
    rw [ep,er,b] at j
    have nz : 4*(D^2-f^2)*(D^2-g^2)*(D^2-h^2) ≠ 0 := by rw [F]; positivity
    simp only [ne_eq,mul_eq_zero,not_or] at nz
    obtain ⟨x,hx,ex⟩ := recover hn nz.1.1.2 i
    obtain ⟨y,hy,ey⟩ := recover hn nz.1.2 j
    let z := D*n/(2*x*y)
    have ez : z^2=D^2-h^2 := by
      unfold z
      rw [div_pow,div_eq_iff (by positivity)]
      rw [← ex,← ey] at F
      linear_combination -F
    exact ⟨D,x,y,z,f,g,h,hD,hx,hy,by unfold z; positivity,by linarith,
      by linarith,by linarith,by linarith⟩

/-! The fourth-division test. Work on the normalized curve,
so its duplication map is independent of the twist. -/
theorem half {c d e : ℚ} (h : d^2+e^2=c^2) (he : e≠0) (hd : d≠0)
    (hp : c+d≠0) :
    let x := (c+d)/e
    (x^2+1)^2/(4*x*(x^2-1)) = c^2/(2*d*e) := by
  dsimp
  have h₁ : (c+d)^2-e^2=2*d*(c+d) := by linear_combination -h
  have h₂ : (c+d)^2+e^2=2*c*(c+d) := by linear_combination h
  rw [div_pow, div_add_one (pow_ne_zero 2 he), div_sub_one (pow_ne_zero 2 he),
    h₁,h₂]
  field_simp
  ring

theorem kummer {m n N j : ℚ} (h : m*n*(m+n)*(m-n)=N*j^2) :
    let x := N*(m+n)
    x*(m-n)*j^2 = m*n*((m+n)*(m-n))^2 ∧
    (x-N*(m-n))*(m-n)*j^2 = 2*m*(m+n)*(n*(m-n))^2 := by
  dsimp
  constructor
  · linear_combination -(m+n)*(m-n)*h
  · linear_combination -2*n*(m-n)*h

theorem odd_obstruction (m n z : ℤ) (h : (m+n)%2=1) :
    2*(m+n) ≠ z^2 := by
  have hz : z^2 % 4 = 0 ∨ z^2 % 4 = 1 := by
    have e : z^2 % 4 = (z%4)^2 % 4 := by rw [sq,sq,← Int.mul_emod]
    rw [e]
    have a := Int.emod_nonneg z (by decide : (4:ℤ)≠0)
    have b := Int.emod_lt_of_pos z (by decide : (0:ℤ)<4)
    generalize z%4 = k at *
    interval_cases k <;> norm_num
  omega

theorem quarter_size {q n A B N j L T c : ℕ}
    (h₁ : q^2+n=A^2) (h₂ : q^2=n+B^2) (h₃ : n=N*j^2)
    (hb : 0<B) (hn : 0<n) (hj : 0<j)
    (h₄ : c=(q^2)^2+n^2) (h₅ : T=L^2*(2*q^2*n)*(A*B)^2) (hl : 0<L) :
    N<q^2 ∧ q<A*B ∧ q^4<c ∧ 2*N^3<T := by
  have hq : 0<q := by by_contra! z; have := Nat.eq_zero_of_le_zero z; subst q; simp at h₂; omega
  have hn' : N<q^2 := by
    have : N ≤ N*j^2 := Nat.le_mul_of_pos_right N (by positivity)
    nlinarith
  have hab : q<A*B := by
    have : q<A := by nlinarith
    exact lt_of_lt_of_le this (Nat.le_mul_of_pos_right A hb)
  refine ⟨hn',hab,by nlinarith [sq_pos_of_pos hn],?_⟩
  have he : N ≤ n := h₃.symm ▸ Nat.le_mul_of_pos_right N (by positivity)
  have hh : N < (A*B)^2 := by nlinarith
  calc
    2*N^3 = 1*(2*N*N)*N := by ring
    _ < L^2*(2*q^2*n)*(A*B)^2 := by
      apply Nat.mul_lt_mul_of_le_of_lt
      · gcongr
        · exact Nat.one_le_iff_ne_zero.mpr (by positivity)
      · exact hh
      · positivity
    _ = T := h₅.symm

section Group
variable {G : Type*} [AddCommGroup G]

theorem choose_signs (P Q R S : G) (a b c : ℤ)
    (ha : Odd a) (hb : Odd b) (hc : Odd c) (hs : S+S=0)
    (rel : a • P + b • Q + c • R=S) :
    ∃ i j k : ℤ, (i=1 ∨ i= -1) ∧ (j=1 ∨ j= -1) ∧ (k=1 ∨ k= -1) ∧
      ∃ V : G, i • P + j • Q + k • R + S = (4:ℤ) • V := by
  have step : ∀ t : ℤ, Odd t → ∃ h u : ℤ, (h=1 ∨ h= -1) ∧ h=t+4*u := by
    rintro t ⟨w,hw⟩
    by_cases e : w%2=0
    · exact ⟨1,-(w/2),Or.inl rfl,by omega⟩
    · exact ⟨-1,-(w/2)-1,Or.inr rfl,by omega⟩
  obtain ⟨i,u,hi,ei⟩ := step a ha
  obtain ⟨j,v,hj,ej⟩ := step b hb
  obtain ⟨k,w,hk,ek⟩ := step c hc
  refine ⟨i,j,k,hi,hj,hk,u • P + v • Q + w • R,?_⟩
  rw [ei,ej,ek,add_smul,add_smul,add_smul,mul_smul,mul_smul,mul_smul,
    smul_add,smul_add]
  linear_combination (norm := abel) rel+hs

/-- The conjugate relation on a row with one irrational adjacent face.
The three infinite-order hypotheses follow from the square-X kernel
over the real quadratic field, as explained in the accompanying note. -/
theorem conjugate_independent {P Q : G} {a b : ℤ}
    (p : ∀ k : ℤ, k • P = 0 → k=0)
    (plus : ∀ k : ℤ, k • (P+Q) = 0 → k=0)
    (minus : ∀ k : ℤ, k • (P-Q) = 0 → k=0)
    (rel : a • P + b • Q=0)
    (other : a • Q + b • P=0 ∨ a • Q - b • P=0) : a=0 ∧ b=0 := by
  rcases other with same | opp
  · have l := plus (a+b) (by
      rw [add_smul,smul_add,smul_add]
      linear_combination (norm := abel) rel + same)
    have r := minus (a-b) (by
      rw [sub_smul,smul_sub,smul_sub]
      linear_combination (norm := abel) rel - same)
    omega
  · have u := congrArg (fun R : G => a • R) rel
    have v := congrArg (fun R : G => b • R) opp
    simp only [smul_add,smul_sub,smul_zero,← mul_smul] at u v
    rw [mul_comm b a] at v
    have s := p (a*a+b*b) (by
      rw [add_smul]
      linear_combination (norm := abel) u-v)
    constructor <;> nlinarith [sq_nonneg a,sq_nonneg b]

end Group

theorem conjugate_cosines {K : Type*} [CommRing K] {p q u c v t : K} (hc : c=p+q) (hv : v=p-q)
    (he : p^2-q^2=u^2) (ht : t= -p+q) :
    c*v=u^2 ∧ t= -v ∧ c*t= -u^2 := by
  rw [hc,hv,ht,← he]
  constructor
  · ring
  constructor <;> ring

theorem twist_product {K : Type*} [CommRing K] {x y z f g h : K} (hf : f^2=1-x^2)
    (hy : g^2=1-y^2) (hz : h^2=1-z^2) (hs : x^2+y^2+z^2=1) :
    2*(g*h-y*z)*(f*h+x*z)*(f*g+x*y) =
      (f*(g*h-y*z)+x*(h*y+g*z))^2 := by
  have a : (g*h-y*z)*(g*h+y*z)=x^2 := by
    linear_combination h^2*hy+(1-y^2)*hz-hs
  have b : (h*y+g*z)^2=f^2+2*y*z*(g*h-y*z) := by
    linear_combination y^2*hz+z^2*hy+hs-hf
  linear_combination f^2*a-x^2*b

theorem conjugate_shared {x t N : ℚ} (hx : x ≠ 0) (ht : t ≠ 0) (hn : N ≠ 0) :
    -N*(-1/t)= -N^2/(-N*t) ∧
    2*N^2*(-1/t)/x= -(N^2*(2*N^2*t/x)/(-N*t)^2) := by
  constructor <;> field_simp

theorem fixed_cosine {x c : ℚ} (hx : x≠0) (hc : c≠0) (e : 1+c≠0) :
    (1+(x/c)*x)/(x/c+x)=(c+x^2)/((1+c)*x) := by
  have h : x/c+x≠0 := by
    rw [show x/c+x=(1+c)*x/c by field_simp]
    exact div_ne_zero (mul_ne_zero e hx) hc
  field_simp

#print axioms twist_product
#print axioms conjugate_shared
#print axioms fixed_cosine
#print axioms conjugate_independent
#print axioms conjugate_cosines

theorem half_inverse {u v w N : ℚ} (hv : v^2=u^2-N) (hw : w^2=u^2+N) :
    let x := (u+v)*(u+w)
    let y := (u+v)*(u+w)*(v+w)
    y^2=x*(x-N)*(x+N) ∧ (x^2+N^2)^2=4*y^2*u^2 := by
  dsimp
  have e : (u+v)*(u+w)-N=(u+v)*(v+w) := by linear_combination -hv
  have f : (u+v)*(u+w)+N=(u+w)*(v+w) := by linear_combination -hw
  have g : ((u+v)*(u+w))^2+N^2=2*((u+v)*(u+w)*(v+w))*u := by
    linear_combination (w^2-u^2)*hv - N*hw
  rw [e,f,g]
  constructor <;> ring

/-- With H twice a generated point, the pole order at 2 is at
least b-a+1. This rules out the larger of the two possible gcd depths. -/
theorem generated_dyadic {a b k t : ℤ}
    (hk : k=1 ∨ k=a) (ht : t=a+b-1-2*k) (hmin : b-a+1 ≤ t) :
    k=1 ∧ t=a+b-3 := by omega

/-- The path from the signed gcd through the unsplit odd factors to
the necessary size inequality. C_odd=L_odd*q*A*B*w and h=2^(a-1). -/
theorem generated_size {R h w q A B L n C : ℕ}
    (hw : 1 ≤ w) (hl : 1 ≤ L) (hq : n<q^2) (hb : q<A*B)
    (ht : 2*n=R*(h*w)^2) (hc : C=L*q*A*B*w) :
    R*h^2 < 2*C := by
  have z : 0<q := by by_contra! e; have := Nat.eq_zero_of_le_zero e; subst q; simp at hq
  calc
    R*h^2 ≤ R*(h*w)^2 := by gcongr; exact Nat.le_mul_of_pos_right h hw
    _ = 2*n := ht.symm
    _ < 2*(q*(A*B)) := by
      rw [sq] at hq
      have u : q*q < q*(A*B) := by gcongr
      exact Nat.mul_lt_mul_of_pos_left (lt_trans hq u) (by decide)
    _ ≤ 2*(L*(q*(A*B))*w) := by
      apply Nat.mul_le_mul_left
      exact le_trans (Nat.le_mul_of_pos_left _ hl) (Nat.le_mul_of_pos_right _ hw)
    _ = 2*C := by rw [hc]; ring

/-- The signed first shift and a rational character from a single row. -/
theorem signed_shift {K : Type*} [CommRing K] {f g h x y z : K}
    (hf : x^2+f^2=1) (hg : y^2+g^2=1) (hh : z^2+h^2=1)
    (hs : x^2+y^2+z^2=1) :
    let U := (1+f)*(1+g)*(1+h)
    U*((f+g+h)^2+2*x*y*z)=(U+x*y*z)^2 := by
  dsimp
  have a : (1+f)*(1+g)*(1+h)+(1-f)*(1-g)*(1-h)=(f+g+h)^2 := by
    linear_combination hs-hf-hg-hh
  have b : (1+f)*(1+g)*(1+h)*((1-f)*(1-g)*(1-h))=(x*y*z)^2 := by
    linear_combination -(1-g^2)*(1-h^2)*hf-x^2*(1-h^2)*hg-x^2*y^2*hh
  linear_combination b-(1+f)*(1+g)*(1+h)*a

theorem rational_character {K : Type*} [CommRing K] {f g h x y z : K}
    (hf : x^2+f^2=1) (hg : y^2+g^2=1) (hh : z^2+h^2=1) :
    (4:K)*((1+f)*(1+g)*(1+h))*((1+x)*(1+(g*h+y*z))) =
      ((1+x+f)*((1+g)*(1+h)+y*z))^2 := by
  have a : 2*(1+f)*(1+x)=(1+x+f)^2 := by linear_combination -hf
  have b : 2*(1+g)*(1+h)*(1+(g*h+y*z))=((1+g)*(1+h)+y*z)^2 := by
    linear_combination -(1-h^2)*hg-y^2*hh
  linear_combination 2*(1+g)*(1+h)*(1+(g*h+y*z))*a + (1+x+f)^2*b

theorem field_square_split {a b F : ℚ} (h : 2*a*b=0) :
    a^2+b^2*F=a^2 ∨ a^2+b^2*F=b^2*F := by
  rcases mul_eq_zero.mp h with l | r
  · have : a=0 := by linarith
    right
    simp [this]
  · left
    simp [r]

#print axioms signed_shift
#print axioms rational_character
#print axioms field_square_split
#print axioms generated_dyadic
#print axioms generated_size
#print axioms half_inverse
#print axioms half
#print axioms kummer
#print axioms odd_obstruction
#print axioms quarter_size
#print axioms choose_signs
#print axioms factor
#print axioms other_pair
#print axioms faces
#print axioms products
#print axioms box_iff_line

end Cuboid.QuarticLine
