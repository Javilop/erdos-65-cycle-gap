module
public import Slack

/-! The next-letter and tail bounds at every prefix. -/
@[expose] public section
open Finset
namespace Cycle65
set_option autoImplicit false
noncomputable section

/-- Available integer balance after paying once for each length of P. -/
def balance (P : Finset ℕ) := R/4 - price P

theorem price_split {S P : Finset ℕ} (h : P ⊆ S) :
    price (S \ P) + price P = price S := by
  exact Finset.sum_sdiff h

/-- All future costs together fit strictly, including the last nonzero payment. -/
theorem prefix_slack {S P : Finset ℕ} {a b c : ℕ}
    (h : present S a b c) (hg : ∀ i ∈ S, 5 ≤ i)
    (hs : mass S ≤ 1/4) (hp : P ⊆ S) :
    price (S \ P) < balance P := by
  have ht := slack h hg hs
  have hu := price_split hp
  unfold balance
  omega

theorem next_cut {S P : Finset ℕ} {a b c i : ℕ}
    (h : present S a b c) (hg : ∀ j ∈ S, 5 ≤ j)
    (hs : mass S ≤ 1/4) (hp : P ⊆ S) (hi : i ∈ S \ P) :
    R < balance P * i := by
  have hlt : R / i < balance P := by
    refine lt_of_le_of_lt ?_ (prefix_slack h hg hs hp)
    exact Finset.single_le_sum (f := fun j => R/j) (fun _ _ => Nat.zero_le _) hi
  have hip := hg i (Finset.mem_sdiff.mp hi).1
  exact (Nat.div_lt_iff_lt_mul (by omega : 0 < i)).mp hlt

/-- Unrounded remaining mass, for the Cauchy estimate in the tail bound. -/
theorem tail_mass {S P : Finset ℕ} (hg : ∀ i ∈ S, 5 ≤ i)
    (hs : mass S ≤ 1/4) (hp : P ⊆ S) :
    (R : ℚ) * mass (S \ P) ≤ balance P := by
  have hi := price_at_most (S:=P) (fun i h => hg i (hp h))
  have hm : mass (S \ P) + mass P = mass S := Finset.sum_sdiff hp
  have hh : (R : ℚ) * mass (S \ P) + price P ≤ (↑(R/4):ℚ) := by
    calc
      _ ≤ (R:ℚ) * mass (S \ P) + R * mass P := add_le_add_right hi _
      _ = (R:ℚ) * mass S := by rw [← mul_add, hm]
      _ ≤ (R:ℚ) * (1/4) := mul_le_mul_of_nonneg_left hs (by positivity)
      _ = _ := by norm_num [R]
  have hx : (↑(price P) : ℚ) ≤ ↑(R/4:ℕ) := by
    refine le_trans ?_ hh
    unfold mass
    exact le_add_of_nonneg_left (by positivity)
  have hc : price P ≤ R/4 := by exact_mod_cast hx
  unfold balance
  rw [Nat.cast_sub hc]
  exact le_sub_iff_add_le.mpr hh

end
end Cycle65
