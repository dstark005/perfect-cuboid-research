import CuboidGridCover
import Mathlib.LinearAlgebra.Matrix.Block

/-! Higher powers in the two successive moving-coordinate determinants.
See research/cuboid_power_grid.md for the arithmetic argument. -/
namespace Cuboid.PowerGrid
open Finset Matrix

section Weighted
variable {ι : Type*} [Fintype ι] [LinearOrder ι] [DecidableEq ι]

/-- Earlier columns may be added simultaneously to each column. -/
theorem triangular_step (M V : Matrix ι ι ℤ)
    (step : ∀ j, (∀ i, V i j = M i j) ∨
      ∃ a b c : ι, ∃ u v w : ℤ, a<j ∧ b<j ∧ c<j ∧
         ∀ i, V i j = M i j + M i a*u + M i b*v + M i c*w) :
    V.det=M.det := by
  classical
  have col (j : ι) : ∃ f : ι → ℤ, f j=1 ∧ (∀ i, j < i → f i=0) ∧
      ∀ i, V i j=∑ r, M i r * f r := by
    rcases step j with h | ⟨a,b,c,u,v,w,ha,hb,hc,h⟩
    · refine ⟨fun r => if r=j then 1 else 0, by simp, ?_, ?_⟩
      · intro i hi
        simp [hi.ne']
      · intro i
        simp [h]
    · refine ⟨fun r => (if r=j then 1 else 0) + (if r=a then u else 0) +
          (if r=b then v else 0) + (if r=c then w else 0), ?_, ?_, ?_⟩
      · simp [ha.ne',hb.ne',hc.ne']
      · intro i hi
        simp [hi.ne',(ha.trans hi).ne',(hb.trans hi).ne',(hc.trans hi).ne']
      · intro i
        simp [mul_add,sum_add_distrib,mul_ite,h]
  choose f hf hlt he using col
  let T : Matrix ι ι ℤ := Matrix.of fun i j => f j i
  have ht : T.BlockTriangular id := by intro i j h; exact hlt j i h
  have d : T.det=1 := by rw [Matrix.det_of_upperTriangular ht]; simp [T,hf]
  have hv : V=M*T := by ext i j; exact he j i
  rw [hv,det_mul,d,mul_one]

/-- Monomials x^j y^(l-j) t^i in order of increasing j and then i.
Whenever the current power of the quadratic can be increased, all
three lower terms have indices strictly earlier in the matrix. -/
def Shape (l : ℕ) (j i : ι → ℕ) : Prop :=
  (∀ a, j a≤l) ∧ ∀ a, 0<j a → 2 ≤ i a → ∃ b c d : ι, b<a ∧ c<a ∧ d<a ∧
    j b=j a ∧ i b=i a-1 ∧ j c=j a ∧ i c=i a-2 ∧ j d=j a-1 ∧ i d=i a-2

def mult (r j i : ℕ) := min r (min j (i/2))
def entry (l j i r : ℕ) (x y t P C : ℤ) : ℤ :=
  let s := mult r j i
  x^(j-s)*y^(l-j)*t^(i-2*s)*(x*(P-t)^2+C*y)^s

theorem shift_entry {l j i r : ℕ} (hl : j≤l) (hj : r<j) (hi : 2*r+2 ≤ i)
    (x y t P C : ℤ) :
    entry l j i (r+1) x y t P C =
    entry l j i r x y t P C +
    entry l j (i-1) r x y t P C * (-2*P) +
    entry l j (i-2) r x y t P C * P^2 +
    entry l (j-1) (i-2) r x y t P C * C := by
  have a : mult (r+1) j i=r+1 := by unfold mult; omega
  have b : mult r j i=r := by unfold mult; omega
  have c : mult r j (i-1)=r := by unfold mult; omega
  have d : mult r j (i-2)=r := by unfold mult; omega
  have e : mult r (j-1) (i-2)=r := by unfold mult; omega
  simp only [entry,a,b,c,d,e]
  rw [show j-1-r=j-(r+1) by omega, show j-r=j-(r+1)+1 by omega,
      show l-(j-1)=l-j+1 by omega,
      show i-2*r=i-2*(r+1)+2 by omega,
      show i-1-2*r=i-2*(r+1)+1 by omega,
      show i-2-2*r=i-2*(r+1) by omega]
  simp only [pow_add,pow_one]
  ring

theorem modulus_power {l : ℕ} {j i : ι → ℕ} (shape : Shape l j i)
    (x y t : ι → ℤ) (P C m : ℤ)
    (cond : ∀ a, m ∣ x a*(P-t a)^2+C*y a) :
    m^(∑ a, min (j a) (i a/2)) ∣
      (Matrix.of fun a b => (x a)^(j b)*(y a)^(l-j b)*(t a)^(i b)).det := by
  let M (r : ℕ) : Matrix ι ι ℤ :=
    Matrix.of fun a b => entry l (j b) (i b) r (x a) (y a) (t a) P C
  have eq (r : ℕ) : (M r).det=(M 0).det := by
    induction r with
    | zero => rfl
    | succ r ih =>
      refine Eq.trans (triangular_step _ _ ?_) ih
      intro b
      by_cases h : r<j b ∧ 2*r+2 ≤ i b
      · obtain ⟨u,v,w,hu,hv,hw,ju,iu,jv,iv,jw,iw⟩ := shape.2 b (by omega) (by omega)
        refine Or.inr ⟨u,v,w,-2*P,P^2,C,hu,hv,hw,?_⟩
        intro a
        simp only [M,of_apply,ju,iu,jv,iv,jw,iw]
        exact shift_entry (shape.1 b) h.1 h.2 _ _ _ _ _
      · left
        intro a
        have he : mult (r+1) (j b) (i b)=mult r (j b) (i b) := by unfold mult; omega
        simp only [M,of_apply,entry,he]
  have start : M 0=Matrix.of fun a b => (x a)^(j b)*(y a)^(l-j b)*(t a)^(i b) := by
    ext a b
    simp [M,entry,mult]
  rw [← start,← eq l]
  let k := fun b => min (j b) (i b/2)
  have dv (a b : ι) : m^(k b) ∣ M l a b := by
    have h : mult l (j b) (i b) = k b := by
      have := shape.1 b
      unfold mult k
      omega
    simp only [M,of_apply,entry,h]
    exact dvd_mul_of_dvd_right (pow_dvd_pow_of_dvd (cond a) (k b)) _
  choose B hB using dv
  have be : M l = Matrix.of fun a b => m^(k b)*Matrix.of B a b := by
    ext a b
    exact hB a b
  rw [be,Matrix.det_mul_row,← Finset.prod_pow_eq_pow_sum]
  exact dvd_mul_right _ _

theorem vanish {l : ℕ} {j i : ι → ℕ} (shape : Shape l j i)
    {x y t : ι → ℤ} {P C d e X Y S : ℤ}
    (hx : ∀ a, |x a| ≤ X) (hy : ∀ a, |y a| ≤ Y) (ht : ∀ a, |t a| ≤ S)
    (plus : ∀ a, d ∣ x a*(P-t a)^2+C*y a)
    (minus : ∀ a, e ∣ x a*(P-t a)^2-C*y a) (cop : IsCoprime d e)
    (small : (Nat.factorial (Fintype.card ι) : ℤ) *
      (X^(∑ b, j b)*Y^(∑ b, (l-j b))*S^(∑ b, i b)) <
      (d*e)^(∑ b, min (j b) (i b/2))) :
    (Matrix.of fun a b => (x a)^(j b)*(y a)^(l-j b)*(t a)^(i b)).det=0 := by
  let M : Matrix ι ι ℤ := Matrix.of fun a b => (x a)^(j b)*(y a)^(l-j b)*(t a)^(i b)
  have dvd : (d*e)^(∑ b, min (j b) (i b/2)) ∣ M.det := by
    rw [mul_pow]
    apply cop.pow.mul_dvd
    · exact modulus_power shape x y t P C d plus
    · exact modulus_power shape x y t P (-C) e (by simpa [sub_eq_add_neg] using minus)
  have size : |M.det| ≤ (Nat.factorial (Fintype.card ι) : ℤ) *
      (X^(∑ b, j b)*Y^(∑ b, (l-j b))*S^(∑ b, i b)) := by
    rw [Matrix.det_apply]
    apply (abs_sum_le_sum_abs _ _).trans
    calc
      _ ≤ ∑ _σ : Equiv.Perm ι, X^(∑ b, j b)*Y^(∑ b, (l-j b))*S^(∑ b, i b) := by
        apply sum_le_sum
        intro σ _
        rw [Units.smul_def,smul_eq_mul,abs_mul,
          show |(↑(Equiv.Perm.sign σ):ℤ)|=1 by
            rcases Int.units_eq_one_or (Equiv.Perm.sign σ) with f|f <;> simp [f],
          one_mul,Finset.abs_prod]
        calc
          _ ≤ ∏ b, X^(j b)*Y^(l-j b)*S^(i b) := by
            apply prod_le_prod (fun _ _ => abs_nonneg _)
            intro b _
            simp only [M,of_apply,abs_mul,abs_pow]
            have hX := hx (σ b)
            have hY := hy (σ b)
            have hS := ht (σ b)
            have nx := le_trans (abs_nonneg _) hX
            have ny := le_trans (abs_nonneg _) hY
            have ns := le_trans (abs_nonneg _) hS
            gcongr
          _ = _ := by simp only [prod_mul_distrib,prod_pow_eq_pow_sum]
      _ = _ := by simp [Fintype.card_perm]
  change M.det=0
  by_contra hn
  have da : (d*e)^(∑ b, min (j b) (i b/2)) ∣ |M.det| := by
    rcases le_total 0 M.det with h|h
    · rwa [abs_of_nonneg h]
    · rwa [abs_of_nonpos h,dvd_neg]
  exact (not_lt_of_ge (Int.le_of_dvd (abs_pos.mpr hn) da)) (lt_of_le_of_lt size small)

end Weighted

def cols (j : ℕ) := 62+2*j

theorem profile :
    (∑ j ∈ range 31, cols j)=2852 ∧
    (∑ j ∈ range 31, j*cols j)=47740 ∧
    (∑ j ∈ range 31, (30-j)*cols j)=37820 ∧
    (∑ j ∈ range 31, (cols j-1)*cols j/2)=134726 ∧
    (∑ j ∈ range 31, j*(61+j))=37820 := by
  decide +kernel

theorem det_gap {U v w : ℝ} (hw : 2 ≤ w) (hv : 16881*v ≤ 185*U) :
    34224 + 85560*(1+(1/2-2*751/5627)*U-2*v+128*w) +
    37820*2*v + 134726*2*(v-256*w) <
    37820*(4*751/5627*U+4*v) := by linarith

theorem terminal_gap {U v w : ℝ} (hw : 2 ≤ w) (hu : 10^6*w ≤ U) (hv : 0 ≤ v) :
    3 + (1/2-2*751/5627)*U+256*w < 2*751/5627*U+2*v := by linarith

theorem ceiling : (3189:ℚ)/5627 + 172000/(10^10) < 56675/100000 := by norm_num

section Local
variable {ι : Type*} [Fintype ι] [DecidableEq ι]

theorem sum_distinct (s : Finset ℕ) :
    s.card*(s.card-1) ≤ 2*∑ i ∈ s, i := by
  induction s using Finset.induction_on_max with
  | empty => simp
  | insert a s h ih =>
    have ha : a ∉ s := fun he => (lt_irrefl a) (h a he)
    have hs : s ⊆ range a := fun i hi => mem_range.mpr (h i hi)
    have hh := card_le_card hs
    rw [card_range] at hh
    rw [card_insert_of_notMem ha,sum_insert ha]
    have he : s.card*(s.card-1)+s.card=s.card*s.card := by
      rw [Nat.mul_sub_left_distrib,mul_one,Nat.sub_add_cancel (by nlinarith)]
    rw [Nat.add_sub_cancel]
    nlinarith

/-- Columns are integer polynomials in a variable divisible by m.
The product of the first n powers of m divides the determinant. -/
theorem local_det {r : ℕ} (u : ι → ℤ) (c : ι → Fin r → ℤ) (m : ℤ) :
    m^(Fintype.card ι*(Fintype.card ι-1)/2) ∣
      (Matrix.of fun a b => ∑ k : Fin r, (m*u a)^k.val*c b k).det := by
  classical
  let V (p : ι → Fin r) : Matrix ι ι ℤ :=
    Matrix.of fun a b => (m*u a)^(p b).val*c b (p b)
  have ex : (Matrix.of fun a b => ∑ k : Fin r, (m*u a)^k.val*c b k).det =
      ∑ p : ι → Fin r, (V p).det := by
    simp only [V,det_apply',of_apply,prod_univ_sum,mul_sum,Fintype.piFinset_univ]
    rw [Finset.sum_comm]
  rw [ex]
  apply Finset.dvd_sum
  intro p _
  let k : ι → ℕ := fun a => (p a).val
  let U : Matrix ι ι ℤ := Matrix.of fun a b => u a^(k b)
  have hv : V p=Matrix.of fun a b => (m^(k b)*c b (p b))*U a b := by
    ext a b
    simp only [V,U,k,of_apply,mul_pow]
    ring
  rw [hv,Matrix.det_mul_row]
  by_cases hk : Function.Injective k
  · have h := sum_distinct (univ.image k)
    rw [card_image_of_injective _ hk,card_univ,sum_image hk.injOn] at h
    rw [Finset.prod_mul_distrib,Finset.prod_pow_eq_pow_sum]
    apply dvd_mul_of_dvd_left
    apply dvd_mul_of_dvd_left
    exact pow_dvd_pow m (by omega)
  · unfold Function.Injective at hk
    push Not at hk
    obtain ⟨a,b,he,ha⟩ := hk
    have hzero : U.det=0 := Matrix.det_zero_of_column_eq ha (by intro i; simp [U,he])
    rw [hzero,mul_zero]
    exact dvd_zero _

end Local

theorem local_gap {U w v I e : ℝ} (hu : 0<U) (hw : 0<w)
    (hi : U ≤ I*w) (he : 2≤e) (hl : 100 ≤ I) (hv : 0≤v) :
    2*(w+(I-1)*v+(e-1)*U) < (I*e-1)*(v+4*w) := by
  have h : 2*I-2 ≤ I*e-1 := by nlinarith
  have g := mul_le_mul_of_nonneg_right h hv
  have h' : 2*((e-1)*U+w) < (I*e-1)*(4*w) := by
    nlinarith [mul_pos (show 0 < I*e+I-3 by nlinarith) hw,
      mul_le_mul_of_nonneg_left hi (show 0 ≤ e-1 by linarith)]
  linarith

theorem ramsey_loss {k n b : ℝ} (hk : 1≤k) (hk' : k≤123)
    (hb : 10^6 ≤ b) (hn : 16000*b ≤ n) :
    k*(n-1)/(n-k) ≤ k+1/b := by
  have hp : 0<n-k := by linarith
  rw [div_le_iff₀ hp,add_mul,div_mul_eq_mul_div,one_mul,← sub_le_iff_le_add']
  rw [le_div_iff₀ (by linarith : 0<b)]
  have h : k*(n-1)-k*(n-k) ≤ 15006 := by nlinarith
  linarith [mul_le_mul_of_nonneg_right h (show 0 ≤ b by linarith)]

theorem diameter {k U w l : ℝ} (hk : k ≤ 123)
    (hw : 0 ≤ w) (hu : 0 < U) (hl : l+w ≤ U) :
    (k+w/U)*(l+w) ≤ k*l+124*w := by
  have h := mul_le_mul_of_nonneg_left hl (show 0 ≤ w/U by positivity)
  rw [div_mul_cancel₀ _ hu.ne'] at h
  nlinarith [mul_le_mul_of_nonneg_right hk hw]

theorem window {U j t v : ℝ} (ht : j-t < 2438*U/5627)
    (hv : 3189*U/5627+v≤j) (h : t ≤ j/4) :
    16881*v ≤ 185*U ∧ 751*U/5627+v < t := by constructor <;> linarith

theorem graph_height {U v w : ℝ} (hw : 2≤w) (hu : 10^6*w ≤ U)
    (hv : 16881*v ≤ 185*U) :
    243*(8+U/4+121*v) < 400*U ∧ 242*(8+400*U) < 97000*U := by
  constructor <;> linarith

theorem record_bound {v z p L : ℝ} (hv : 1 ≤ v)
    (labels : z ≤ 3189*L/5627 + 171400*v) (packing : p ≤ 259*v) :
    z+2*p+2 ≤ 3189*L/5627+172000*v := by linarith

theorem improvement {ell : ℝ} (he : 10^10 ≤ ell) :
    3189/5627 + 172000/ell + 75/100000 < 248/437 + 850/ell := by
  have h : 0 < ell := by linarith
  field_simp
  linarith

/-- If no subproduct lies in [lo,hi], all factors below lo together
still have product below lo. Applied to the small prime factors. -/
theorem small_factors (lo hi : ℝ) (hlo : 1<lo) (hs : lo^2 ≤ hi)
    (s : List ℝ) (hp : ∀ p ∈ s, 0<p ∧ p<lo)
    (gap : ∀ t : List ℝ, t.Sublist s → t.prod < lo ∨ hi < t.prod) :
    s.prod < lo := by
  induction s with
  | nil => simpa using hlo
  | cons a s ih =>
    have ha := hp a (by simp)
    have ht : s.prod < lo := by
      apply ih
      · intro p h
        exact hp p (by simp [h])
      · intro t h
        exact gap t (List.Sublist.cons a h)
    rcases gap (a::s) (List.Sublist.refl _) with h|h
    · exact h
    rw [List.prod_cons] at h
    nlinarith [mul_lt_mul_of_pos_left ht ha.1,
      mul_lt_mul_of_pos_right ha.2 (show 0<lo by linarith)]

theorem rough_window {j b w q p : ℝ} (hp : j-2438*b/5627 < p)
    (h : 3189*b/5627 < j) (h' : 3*j < 4*(2438*b/5627))
    (hw : w < j-3189*b/5627) (hq : w < j-4*(j-2438*b/5627))
    (hd : q+2*(j-2438*b/5627) < 2438*b/5627) :
    2*(j-3189*b/5627) < j-2438*b/5627 ∧
    751*b/5627 < p ∧ 22508*w < 185*b ∧ q<936*b/5627 := by
  constructor
  · linarith
  constructor
  · linarith
  constructor <;> linarith

#print axioms small_factors
#print axioms rough_window

#print axioms improvement
#print axioms vanish
#print axioms local_det
#print axioms local_gap
#print axioms ramsey_loss
#print axioms diameter
#print axioms window
#print axioms graph_height
#print axioms record_bound
#print axioms triangular_step
#print axioms shift_entry
#print axioms modulus_power
#print axioms profile
#print axioms det_gap
#print axioms terminal_gap
#print axioms ceiling

end Cuboid.PowerGrid
