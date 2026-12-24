module
public import Cost
public import Mathlib.Algebra.BigOperators.Ring.Finset
public import Mathlib.Data.Rat.Cast.Lemmas
public import Mathlib.Tactic.Positivity
public import Mathlib.Tactic.ByContra

/-! Recovering one integer of slack for the finite certificate. -/
@[expose] public section
open Finset
namespace Cycle65
set_option autoImplicit false
noncomputable section

/-- Reciprocals count each length once. -/
def mass (S : Finset ℕ) : ℚ := ∑ i ∈ S, (1:ℚ)/i

def price (S : Finset ℕ) : ℕ := ∑ i ∈ S, R / i

theorem rounded_le {i : ℕ} (hi : 0 < i) :
    (↑(R/i) : ℚ) ≤ (R:ℚ) * (1/i) := by
  rw [← mul_div_assoc, mul_one]
  exact (le_div_iff₀ (by exact_mod_cast hi : (0:ℚ) < i)).mpr
    (by exact_mod_cast Nat.div_mul_le_self R i)

theorem rounded_lt {i : ℕ} (hi : 0 < i) (h : ¬ i ∣ R) :
    (↑(R/i) : ℚ) < (R:ℚ) * (1/i) := by
  have hx : (R/i)*i < R := by
    refine lt_of_le_of_ne (Nat.div_mul_le_self R i) ?_
    intro he
    exact h ⟨R/i, by rw [Nat.mul_comm, he]⟩
  rw [← mul_div_assoc, mul_one]
  exact (lt_div_iff₀ (by exact_mod_cast hi : (0:ℚ) < i)).mpr (by exact_mod_cast hx)

theorem price_at_most {S : Finset ℕ} (hg : ∀ i ∈ S, 5 ≤ i) :
    (price S : ℚ) ≤ R * mass S := by
  unfold mass price
  rw [Finset.mul_sum, Nat.cast_sum]
  exact Finset.sum_le_sum fun i hi => rounded_le ((by decide : 0 < 5).trans_le (hg i hi))

theorem nondivisor {S : Finset ℕ} {a b c : ℕ}
    (h : present S a b c) (hg : ∀ i ∈ S, 5 ≤ i)
    (hs : mass S ≤ 1/4) : ∃ i ∈ S, ¬ i ∣ R := by
  by_contra! hdiv
  have hz : (301500000000:ℕ) ≤ price S := rounded_obstruction h hg hdiv
  have he : (301500000000 : ℚ) ≤ R * mass S :=
    le_trans (by exact_mod_cast hz : (301500000000:ℚ) ≤ price S) (price_at_most hg)
  have he' := he.trans (mul_le_mul_of_nonneg_left hs (by positivity))
  norm_num [R] at he'

/-- The factor 1/4 need not be strict. Rounding still gives a strict integer cutoff. -/
theorem slack {S : Finset ℕ} {a b c : ℕ}
    (h : present S a b c) (hg : ∀ i ∈ S, 5 ≤ i)
    (hs : mass S ≤ 1/4) : price S < R/4 := by
  obtain ⟨j,hj,hnd⟩ := nondivisor h hg hs
  have he : (price S : ℚ) < R * mass S := by
    unfold mass price
    rw [Finset.mul_sum, Nat.cast_sum]
    exact Finset.sum_lt_sum
      (fun i hi => rounded_le ((by decide : 0 < 5).trans_le (hg i hi)))
      ⟨j, hj, rounded_lt ((by decide : 0 < 5).trans_le (hg j hj)) hnd⟩
  have he' := he.trans_le (mul_le_mul_of_nonneg_left hs (by positivity))
  have hl : (R : ℚ)*(1/4) = (↑(R/4):ℚ) := by norm_num [R]
  rw [hl] at he'
  exact_mod_cast he'

end
end Cycle65
