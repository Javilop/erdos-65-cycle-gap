module
public import Spectrum

/-! Minimum degree three forces at least four distinct lengths at girth five or more. -/
@[expose] public section
open Finset
namespace Cycle65
set_option autoImplicit false
noncomputable section

/-- A spectrum containing the seven marks must have at least four distinct lengths. -/
theorem four_letters {S : Finset ℕ} {a b c : ℕ}
    (h : present S a b c) (hg : ∀ i ∈ S, 5 ≤ i) :
    4 ≤ #S := by
  obtain ⟨hab,hbc,hd⟩ := h
  have ha : a ∈ S := hd (by simp [lengths])
  have hb : b ∈ S := hd (by simp [lengths])
  have hc : c ∈ S := hd (by simp [lengths])
  have hu : b-a+2 ∈ S := hd (by simp [lengths])
  have hv : c-a+2 ∈ S := hd (by simp [lengths])
  have hw : c-b+4 ∈ S := hd (by simp [lengths])
  have h5 := hg a ha
  by_contra! hsmall
  have hs : ({a,b,c}:Finset ℕ) = S := by
    refine Finset.eq_of_subset_of_card_le ?_ ?_
    · simpa only [Finset.insert_subset_iff, Finset.singleton_subset_iff] using
        (show a ∈ S ∧ b ∈ S ∧ c ∈ S from ⟨ha,hb,hc⟩)
    · have hsize : #({a,b,c}:Finset ℕ) = 3 := by
        simp [hab.ne, (hab.trans hbc).ne, hbc.ne]
      omega
  rw [← hs] at hu hv hw
  simp only [Finset.mem_insert, Finset.mem_singleton] at hu hv hw
  omega

variable {V : Type*} [Fintype V] [Nonempty V] {G : SimpleGraph V} [DecidableRel G.Adj]

theorem four_lengths (hd : ∀ x, 3 ≤ G.degree x)
    (hg : ∀ i, CycleLength G i → 5 ≤ i) :
    4 ≤ #(spectrum G) := by
  obtain ⟨a,b,c,h⟩ := seven_in_spectrum hd hg
  exact four_letters h (fun i hi => hg i ((mem_spectrum _ i).mp hi))

end
end Cycle65
