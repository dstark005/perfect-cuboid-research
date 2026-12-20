import CuboidSevenCover
import Mathlib.Data.Fintype.Pigeonhole

/-! A bound on clusters of square divisors along a diagonal.
See research/cuboid_moment_cover.md for the interval decomposition. -/
namespace Cuboid.MomentCover

open Finset

/-- Vandermonde independence by eliminating one coordinate at a time. -/
theorem moments_separate {ι : Type*} [DecidableEq ι] (s : Finset ι)
    (z : ι → ℤ) (hz : Function.Injective z) (w : ι → ℤ)
    (h : ∀ k : ℕ, k < s.card → ∑ i ∈ s, w i * z i ^ k = 0) :
    ∀ i ∈ s, w i = 0 := by
  induction s using Finset.induction_on generalizing w with
  | empty => simp
  | @insert i s hi ih =>
    have step : ∀ k : ℕ, k < s.card →
        ∑ j ∈ s, (w j * (z j - z i)) * z j ^ k = 0 := by
      intro k hk
      have a := h (k+1) (by rw [card_insert_of_notMem hi]; omega)
      have b := h k (by rw [card_insert_of_notMem hi]; omega)
      rw [sum_insert hi] at a b
      calc
        _ = (∑ j ∈ s, w j*z j^(k+1)) - z i*(∑ j ∈ s, w j*z j^k) := by
          rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
          apply sum_congr rfl
          intro j _
          ring
        _ = 0 := by linear_combination a - z i*b
    have sm : ∀ j ∈ s, w j = 0 := by
      intro j hj
      have e := ih (fun l => w l * (z l - z i)) step j hj
      exact (mul_eq_zero.mp e).resolve_right (sub_ne_zero.mpr
        (fun eq => hi (hz eq ▸ hj)))
    intro j hj
    rcases mem_insert.mp hj with eq|mem
    · subst j
      have a := h 0 (by rw [card_insert_of_notMem hi]; omega)
      rw [sum_insert hi, sum_eq_zero (by intro j h; rw [sm j h, zero_mul])] at a
      simpa using a
    · exact sm j mem

variable {n : ℕ}

def moment (z a w : Fin n → ℤ) (k : ℕ) : ℤ := ∑ i, w i * a i * z i ^ k

theorem expand_shift (z a w : Fin n → ℤ) (r : ℤ) (k : ℕ) :
    ∑ i, w i*z i^k*(a i*(r-z i)^2) =
    r^2*moment z a w k - 2*r*moment z a w (k+1) + moment z a w (k+2) := by
  unfold moment
  rw [mul_sum,mul_sum,← sum_sub_distrib,← sum_add_distrib]
  apply sum_congr rfl
  intro i _
  ring

theorem next_residue {z a b w : Fin n → ℤ} {r s d sign : ℤ}
    (hd : ∀ i, d ∣ a i*(r-z i)^2 + sign*(b i*(s-z i)^2)) (k : ℕ)
    (h1 : moment z a w k = 0) (h2 : moment z a w (k+1) = 0)
    (h3 : moment z b w k = 0) (h4 : moment z b w (k+1) = 0) :
    d ∣ moment z a w (k+2) + sign*moment z b w (k+2) := by
  have h : d ∣ ∑ i, w i*z i^k*(a i*(r-z i)^2+sign*(b i*(s-z i)^2)) :=
    Finset.dvd_sum (fun i _ => dvd_mul_of_dvd_right (hd i) _)
  have e : ∑ i, w i*z i^k*(a i*(r-z i)^2+sign*(b i*(s-z i)^2)) =
      (∑ i, w i*z i^k*(a i*(r-z i)^2)) + sign*(∑ i, w i*z i^k*(b i*(s-z i)^2)) := by
    rw [mul_sum,← sum_add_distrib]
    apply sum_congr rfl
    intro i _
    ring
  rw [e,expand_shift,expand_shift,h1,h2,h3,h4] at h
  simpa using h

/-- Recover every higher moment by the two opposite congruences.
Neither modulus needs to be prime. -/
theorem propagate {z a b w : Fin n → ℤ} {r s d e : ℤ}
    (hd : ∀ i, d ∣ a i*(r-z i)^2 + b i*(s-z i)^2)
    (he : ∀ i, e ∣ a i*(r-z i)^2 - b i*(s-z i)^2)
    (bd : ∀ k < n, |moment z a w k| + |moment z b w k| < min d e)
    (a0 : moment z a w 0 = 0) (a1 : moment z a w 1 = 0)
    (b0 : moment z b w 0 = 0) (b1 : moment z b w 1 = 0) :
    ∀ k < n, moment z a w k = 0 ∧ moment z b w k = 0 := by
  intro k
  induction k using Nat.strong_induction_on with
  | h k ih =>
    intro hk
    match k with
    | 0 => exact ⟨a0,b0⟩
    | 1 => exact ⟨a1,b1⟩
    | k+2 =>
      obtain ⟨h0,g0⟩ := ih k (by omega) (by omega)
      obtain ⟨h1,g1⟩ := ih (k+1) (by omega) (by omega)
      have p := next_residue (sign:=1) (r:=r) (s:=s) (d:=d)
        (by intro i; simpa using hd i) k h0 h1 g0 g1
      have q := next_residue (sign:= -1) (r:=r) (s:=s) (d:=e)
        (by intro i; simpa [sub_eq_add_neg] using he i) k h0 h1 g0 g1
      rw [one_mul] at p
      rw [neg_one_mul,← sub_eq_add_neg] at q
      have y := (abs_add_le (moment z a w (k+2)) (moment z b w (k+2))).trans_lt (bd _ hk)
      have z' := (abs_sub (moment z a w (k+2)) (moment z b w (k+2))).trans_lt (bd _ hk)
      rw [lt_min_iff] at y z'
      have hp := Int.eq_zero_of_dvd_of_natAbs_lt_natAbs p (by have := abs_lt.mp y.1; omega)
      have hq := Int.eq_zero_of_dvd_of_natAbs_lt_natAbs q (by have := abs_lt.mp z'.2; omega)
      omega

theorem moment_le {z a w : Fin n → ℤ} {C M K : ℕ}
    (hz : ∀ i, |z i| ≤ K) (ha : ∀ i, |a i| ≤ M)
    (hw : ∀ i, |w i| ≤ C) (k : ℕ) :
    |moment z a w k| ≤ (n:ℤ)*C*M*(K:ℤ)^k := by
  unfold moment
  apply (abs_sum_le_sum_abs _ _).trans
  calc
    _ ≤ ∑ _i : Fin n, (C:ℤ)*M*(K:ℤ)^k := by
      apply sum_le_sum
      intro i _
      rw [abs_mul,abs_mul,abs_pow]
      exact mul_le_mul (mul_le_mul (hw i) (ha i) (abs_nonneg _) (by positivity))
        (pow_le_pow_left₀ (abs_nonneg _) (hz i) k) (by positivity) (by positivity)
    _ = _ := by simp; ring

def digit {C : ℕ} (p : Fin n → Fin C) (i : Fin n) : ℤ := (p i).val

theorem diff_moment {C : ℕ} (p q : Fin n → Fin C) (z a : Fin n → ℤ) (k : ℕ) :
    moment z a (fun i => digit p i - digit q i) k =
    moment z a (digit p) k - moment z a (digit q) k := by
  unfold moment
  rw [← sum_sub_distrib]
  apply sum_congr rfl
  intro i _
  ring

theorem encode {z a : Fin n → ℤ} {C M K : ℕ}
    (hz : ∀ i, |z i| ≤ K) (ha : ∀ i, |a i| ≤ M) (hK : 1 ≤ K)
    (p : Fin n → Fin C) (k : ℕ) (hk : k ≤ 1) :
    |moment z a (digit p) k| ≤ (n:ℤ)*C*M*K := by
  have hw : ∀ i, |digit p i| ≤ C := by
    intro i; unfold digit; have := (p i).isLt; rw [abs_le]; omega
  have e := moment_le hz ha hw k
  have g : (K:ℤ)^k ≤ (K:ℤ) := by
    have y := Nat.pow_le_pow_right hK hk
    rw [pow_one] at y
    exact_mod_cast y
  exact e.trans (mul_le_mul_of_nonneg_left g (by positivity))

/-- The four low moments separate all digit vectors. A cluster long
enough for the cardinality inequality therefore cannot exist. -/
theorem no_cluster {z a b : Fin n → ℤ} {r s d e : ℤ} {C M K : ℕ}
    (inj : Function.Injective z) (nz : ∀ i, a i ≠ 0)
    (hz : ∀ i, |z i| ≤ K) (ha : ∀ i, |a i| ≤ M) (hb : ∀ i, |b i| ≤ M)
    (hK : 1 ≤ K)
    (hd : ∀ i, d ∣ a i*(r-z i)^2 + b i*(s-z i)^2)
    (he : ∀ i, e ∣ a i*(r-z i)^2 - b i*(s-z i)^2)
    (room : 2*(n:ℤ)*C*M*(K:ℤ)^(n-1) < min d e)
    (many : (2*n*C*M*K+1)^4 < C^n) : False := by
  let R := n*C*M*K
  let code (x : ℤ) (h : |x| ≤ (n:ℤ)*C*M*K) : Fin (2*R+1) :=
    ⟨(x+R).toNat, by have : (R:ℤ)=(n:ℤ)*C*M*K := by simp [R]
                     rw [abs_le] at h
                     omega⟩
  have code_inj : ∀ x y hx hy, code x hx = code y hy → x=y := by
    intro x y hx hy e
    have h := congrArg Fin.val e
    dsimp [code] at h
    have : (R:ℤ)=(n:ℤ)*C*M*K := by simp [R]
    rw [abs_le] at hx hy
    omega
  let f := fun p : Fin n → Fin C =>
    (code _ (encode hz ha hK p 0 (by decide)), code _ (encode hz ha hK p 1 (by decide)),
     code _ (encode hz hb hK p 0 (by decide)), code _ (encode hz hb hK p 1 (by decide)))
  obtain ⟨p,q,hpq,hf⟩ := Fintype.exists_ne_map_eq_of_card_lt f (by
    simp only [Fintype.card_prod,Fintype.card_fin,Fintype.card_fun]
    rw [show (2*R+1)*((2*R+1)*((2*R+1)*(2*R+1)))=(2*n*C*M*K+1)^4 by unfold R; ring]
    exact many)
  simp only [f,Prod.mk.injEq] at hf
  let w := fun i => digit p i - digit q i
  have eqs : ∀ k < n, moment z a w k = 0 ∧ moment z b w k = 0 := by
    apply propagate hd he
    · intro k hk
      have hw : ∀ i, |w i| ≤ C := by
        intro i
        have hp := (p i).isLt
        have hq := (q i).isLt
        unfold w digit
        rw [abs_le]
        omega
      have pow : (K:ℤ)^k ≤ (K:ℤ)^(n-1) := by
        exact_mod_cast Nat.pow_le_pow_right hK (by omega : k ≤ n-1)
      have u := mul_le_mul_of_nonneg_left pow (by positivity : 0 ≤ (n:ℤ)*C*M)
      linarith [moment_le hz ha hw k,moment_le hz hb hw k]
    · exact (diff_moment p q z a 0).trans (sub_eq_zero.mpr (code_inj _ _
        (encode hz ha hK p 0 (by decide)) (encode hz ha hK q 0 (by decide)) hf.1))
    · exact (diff_moment p q z a 1).trans (sub_eq_zero.mpr (code_inj _ _
        (encode hz ha hK p 1 (by decide)) (encode hz ha hK q 1 (by decide)) hf.2.1))
    · exact (diff_moment p q z b 0).trans (sub_eq_zero.mpr (code_inj _ _
        (encode hz hb hK p 0 (by decide)) (encode hz hb hK q 0 (by decide)) hf.2.2.1))
    · exact (diff_moment p q z b 1).trans (sub_eq_zero.mpr (code_inj _ _
        (encode hz hb hK p 1 (by decide)) (encode hz hb hK q 1 (by decide)) hf.2.2.2))
  have allzero := moments_separate univ z inj (fun i => w i*a i) (by
    intro k hk
    simp only [card_univ,Fintype.card_fin] at hk
    exact (eqs k hk).1)
  apply hpq
  funext i
  have e := (mul_eq_zero.mp (allzero i (mem_univ _))).resolve_right (nz i)
  apply Fin.ext
  unfold w digit at e
  omega

abbrev Key := ℤ × ℤ × ℤ × ℤ

def slide (p : Key) (t : ℕ) : Key := (p.1+t,p.2.1+t,p.2.2.1,p.2.2.2)

/-- The output coordinates store the two shifted divisors and the
two fixed divisors. Each output has multiplicity at most n-1. -/
theorem shift_count {ι : Type*} (data : Finset ι) (out : Finset Key)
    (key : ι → Key) (a b : ι → ℤ) {C M K L : ℕ}
    (hk : Set.InjOn key data)
    (nz : ∀ i ∈ data, a i ≠ 0)
    (ha : ∀ i ∈ data, |a i| ≤ M) (hb : ∀ i ∈ data, |b i| ≤ M)
    (hd : ∀ i ∈ data, (key i).2.2.1^2 ∣ a i*(key i).1^2+b i*(key i).2.1^2)
    (he : ∀ i ∈ data, (key i).2.2.2^2 ∣ a i*(key i).1^2-b i*(key i).2.1^2)
    (hK : 1 ≤ K) (hL : L ≤ K+1)
    (room : ∀ i ∈ data, 2*(n:ℤ)*C*M*(K:ℤ)^(n-1) <
      min ((key i).2.2.1^2) ((key i).2.2.2^2))
    (many : (2*n*C*M*K+1)^4 < C^n) (hn : 0 < n)
    (target : ∀ i ∈ data, ∀ t < L, slide (key i) t ∈ out) :
    data.card * L ≤ (n-1)*out.card := by
  let f := fun p : ι × ℕ => slide (key p.1) p.2
  rw [← card_range L, ← card_product]
  apply card_le_mul_card_image_of_maps_to (f:=f)
  · intro p hp
    obtain ⟨hi,ht⟩ := mem_product.mp hp
    exact target _ hi _ (mem_range.mp ht)
  intro q _
  let F := (data ×ˢ range L).filter (fun p => f p=q)
  change F.card ≤ n-1
  by_contra! bad
  obtain ⟨g⟩ := Function.Embedding.nonempty_of_card_le (α:=Fin n) (β:=↥F) (by
    rw [Fintype.card_fin,Fintype.card_coe]; omega)
  let x := fun i => (g i).val.1
  let z := fun i => ((g i).val.2:ℤ)
  have mem : ∀ i, x i ∈ data := fun i =>
    (mem_product.mp (mem_filter.mp (g i).property).1).1
  have zlim : ∀ i, |z i| ≤ K := by
    intro i
    have := mem_range.mp (mem_product.mp (mem_filter.mp (g i).property).1).2
    unfold z
    rw [abs_le]
    omega
  have hq (i : Fin n) : key (x i) = (q.1-z i,q.2.1-z i,q.2.2.1,q.2.2.2) := by
    have t : slide (key (x i)) (g i).val.2=q := (mem_filter.mp (g i).property).2
    rw [← t]
    simp [slide,z]
  have inj : Function.Injective z := by
    intro i j h
    have e : x i = x j := hk (mem i) (mem j) (by rw [hq,hq,h])
    apply g.injective
    apply Subtype.ext
    apply Prod.ext e
    unfold z at h
    exact_mod_cast h
  apply no_cluster (z:=z) (a:=fun i => a (x i)) (b:=fun i => b (x i))
    (r:=q.1) (s:=q.2.1) (d:=q.2.2.1^2) (e:=q.2.2.2^2) inj
    (fun i => nz _ (mem i)) zlim (fun i => ha _ (mem i)) (fun i => hb _ (mem i)) hK _ _ _ many
  · intro i
    have p := hd _ (mem i)
    rw [hq] at p
    exact p
  · intro i
    have p := he _ (mem i)
    rw [hq] at p
    exact p
  · have p := room _ (mem ⟨0,hn⟩)
    rw [hq] at p
    exact p

/-- T=H^(1/6300). C is rounded up, M and K are rounded down. -/
theorem sizes {T C M K : ℝ} (hT : 2 ≤ T) (hc : T^197 ≤ C) (hc' : C ≤ 2*T^197)
    (hm : M ≤ T^1362) (hk : K ≤ T^7) (hM : 0 ≤ M) (hK : 0 ≤ K) :
    (2*32*C*M*K+1)^4 < C^32 ∧ 2*32*C*M*K^31 < 16*T^1788 := by
  have ht : 0 < T := by linarith
  have cp : 0 ≤ C := le_trans (by positivity) hc
  have h1 : 1 ≤ T := by linarith
  constructor
  · calc
      _ ≤ (129*T^1566)^4 := by
        apply pow_le_pow_left₀ (by positivity)
        calc
          _ ≤ 2*32*(2*T^197)*T^1362*T^7+T^1566 := by
            have g : 1 ≤ T^1566 := one_le_pow₀ h1
            gcongr
          _ = _ := by ring
      _ = 129^4*T^6264 := by ring
      _ < T^40*T^6264 := by
        apply mul_lt_mul_of_pos_right _ (by positivity)
        exact lt_of_lt_of_le (by norm_num : (129:ℝ)^4 < 2^40)
          (pow_le_pow_left₀ (by norm_num) hT 40)
      _ = (T^197)^32 := by ring
      _ ≤ C^32 := pow_le_pow_left₀ (by positivity) hc _
  · calc
      _ ≤ 2*32*(2*T^197)*T^1362*(T^7)^31 := by gcongr
      _ = 128*T^1776 := by ring
      _ < (16*T^12)*T^1776 := by
        apply mul_lt_mul_of_pos_right _ (by positivity)
        linarith only [pow_le_pow_left₀ (by norm_num : (0:ℝ) ≤ 2) hT 12]
      _ = _ := by ring

/-- Sorted logs of the four square divisors, with t = log₂(T). -/
theorem hard_window {a b c d t : ℝ} (hab : b ≤ a) (hbc : c ≤ b) (hcd : d ≤ c)
    (big : 2+3597*t < a+b+c+d) (small : a+b+c < 2703*t) :
    2+894*t < d ∧ a+b+c+d ≤ 3604*t ∧ 1+3150*t-2*d ≤ 1362*t := by
  constructor
  · linarith
  constructor <;> linarith

theorem triple_size {a b c t u v w : ℝ} (ha : c ≤ a) (hb : c ≤ b)
    (hi : 3597*t ≤ a+b+c) (hu : u+2*a ≤ 2+3150*t)
    (hv : v+2*b ≤ 2+3150*t) (hw : w+2*c ≤ 2+3150*t) :
    u+v+w+c ≤ 6+3455*t := by linarith

theorem either_label {H N x y z : ℕ} (cost : N*x*y*z ≤ H^4) :
    N ≤ H ∨ x ≤ H ∨ y ≤ H ∨ z ≤ H := by
  by_contra! bad
  obtain ⟨a,b,c,d⟩ := bad
  have h := (Nat.mul_lt_mul_of_lt_of_lt
    (Nat.mul_lt_mul_of_lt_of_lt (Nat.mul_lt_mul_of_lt_of_lt a b) c) d).trans_le cost
  rw [show H*H*H*H=H^4 by ring] at h
  exact (lt_irrefl _) h

theorem shared_height {C H m a b : ℕ} (hm : H < m) (ha : m*a^2=C)
    (hc : C ≤ H^2) (hb : b ≤ a) : b^2 ≤ H := by
  by_contra! bad
  have q := bad.trans_le (Nat.pow_le_pow_left hb 2)
  have r := (Nat.mul_lt_mul_of_lt_of_lt hm q).trans_le (ha.le.trans hc)
  rw [sq] at r
  exact (lt_irrefl _) r

theorem all_records {k v R z p L : ℝ} (hr : 1 ≤ R)
    (u : k ≤ 16*R) (w : k*v ≤ 16*R)
    (labels : z ≤ 1199*L/2100 + 80*R) (packing : p ≤ 3+4*k*(3+v)) :
    z+2*p+2 ≤ 1199*L/2100+600*R := by linarith

#print axioms no_cluster
#print axioms shift_count
#print axioms sizes
#print axioms hard_window
#print axioms triple_size
#print axioms either_label
#print axioms shared_height
#print axioms all_records
end Cuboid.MomentCover
