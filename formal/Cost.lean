module
public import Divisors

/-! From two endpoint chords to an obstruction for integral spectra. -/
@[expose] public section
open Finset
namespace Cycle65
set_option autoImplicit false
noncomputable section

/-- Minimal seven-length obstruction from the two endpoint chords of a longest path. -/
def present (S : Finset ℕ) (a b c : ℕ) : Prop :=
  a < b ∧ b < c ∧ (lengths a b c).toFinset ⊆ S

theorem to_cost (l : List ℕ) :
    cost l = ∑ x ∈ l.toFinset, R / x := by
  simpa only [cost, List.toFinset_dedup] using
    (List.sum_toFinset (fun x => R/x) (List.nodup_dedup l)).symm

theorem rounded_obstruction {S : Finset ℕ} {a b c : ℕ}
    (h : present S a b c) (hg : ∀ i ∈ S, 5 ≤ i)
    (hd : ∀ i ∈ S, i ∣ R) :
    301500000000 ≤ ∑ i ∈ S, R / i := by
  obtain ⟨hab, hbc, hsub⟩ := h
  have ha : a ∈ S := hsub (by simp [lengths])
  have hb : b ∈ S := hsub (by simp [lengths])
  have hc : c ∈ S := hsub (by simp [lengths])
  have hgood : ∀ i ∈ S, good i = true := by
    intro i hi
    simp [good, hg i hi, Nat.dvd_iff_mod_eq_zero.mp (hd i hi)]
  have he := List.all_eq_true.mp check_all a (mem_divisors (hd a ha))
  have hl := hg a ha
  have hab' : b ∈ later a := by
    have hu : b-a+2 ∈ S := hsub (by simp [lengths])
    simp [later, mem_divisors (hd b hb), hab, hgood _ hu]
  have hac' : c ∈ later a := by
    have hu : c-a+2 ∈ S := hsub (by simp [lengths])
    simp [later, mem_divisors (hd c hc), lt_trans hab hbc, hgood _ hu]
  unfold branch at he
  rw [ite_eq_right (by omega : ¬ a < 5)] at he
  have hz := List.all_eq_true.mp (List.all_eq_true.mp he b hab') c hac'
  have hu : c-b+4 ∈ S := hsub (by simp [lengths])
  have hv : a+c-b ∈ S := hsub (by simp [lengths])
  have hx : 301500000000 ≤ cost (lengths a b c) := by
    simpa [hbc, hgood _ hu, hgood _ hv] using hz
  rw [to_cost] at hx
  exact hx.trans (Finset.sum_le_sum_of_subset_of_nonneg hsub
    fun _ _ _ => Nat.zero_le _)

end
end Cycle65
