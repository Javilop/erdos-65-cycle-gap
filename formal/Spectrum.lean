module
public import Seven
public import Prefix

/-! The divisor lemma for a finite simple graph, and its uses at every prefix. -/
@[expose] public section
open Finset
namespace Cycle65
set_option autoImplicit false
noncomputable section

variable {V : Type*} [Fintype V] {G : SimpleGraph V}

open scoped Classical in
/-- Each length of an injective cycle occurs exactly once. -/
noncomputable def spectrum (G : SimpleGraph V) : Finset ℕ :=
  (Finset.range (Fintype.card V+1)).filter (CycleLength G)

theorem mem_spectrum (G : SimpleGraph V) (i : ℕ) :
    i ∈ spectrum G ↔ CycleLength G i := by
  classical
  refine ⟨fun h => (Finset.mem_filter.mp h).2,fun h => Finset.mem_filter.mpr ⟨?_,h⟩⟩
  obtain ⟨n,p,_,rfl,hp,_⟩ := h
  exact Finset.mem_range.mpr (Nat.lt_succ_of_le (path_bound hp))

variable [Nonempty V] [DecidableRel G.Adj]

theorem seven_in_spectrum (hd : ∀ x, 3 ≤ G.degree x)
    (hg : ∀ i, CycleLength G i → 5 ≤ i) :
    ∃ a b c, present (spectrum G) a b c := by
  obtain ⟨p,n,a,b,c,h,hbc⟩ := fork_exists hd
  exact ⟨_,_,_,h.seven hbc (fun i => (mem_spectrum _ i).mpr)
    (fun i hi => hg i ((mem_spectrum _ i).mp hi))⟩

/-- Nondivisibility and strict rounded slack, even when the mass is exactly 1/4. -/
theorem graph_slack (hd : ∀ x, 3 ≤ G.degree x)
    (hg : ∀ i, CycleLength G i → 5 ≤ i) (hs : mass (spectrum G) ≤ 1/4) :
    (∃ i, CycleLength G i ∧ ¬ i ∣ R) ∧ price (spectrum G) < R/4 := by
  obtain ⟨a,b,c,h⟩ := seven_in_spectrum hd hg
  have hh : ∀ i ∈ spectrum G, 5 ≤ i := fun i hi => hg i ((mem_spectrum _ i).mp hi)
  obtain ⟨i,hi,hu⟩ := nondivisor h hh hs
  exact ⟨⟨i,(mem_spectrum _ i).mp hi,hu⟩,slack h hh hs⟩

/-- All prefix estimates needed for the unchanged certificate. P may be any subset. -/
theorem graph_prefix (hd : ∀ x, 3 ≤ G.degree x)
    (hg : ∀ i, CycleLength G i → 5 ≤ i) (hs : mass (spectrum G) ≤ 1/4)
    (P : Finset ℕ) (hp : P ⊆ spectrum G) :
    price (spectrum G \ P) < balance P ∧
    (∀ i ∈ spectrum G \ P, R < balance P * i) ∧
    (R : ℚ) * mass (spectrum G \ P) ≤ balance P := by
  obtain ⟨a,b,c,h⟩ := seven_in_spectrum hd hg
  have hh : ∀ i ∈ spectrum G, 5 ≤ i := fun i hi => hg i ((mem_spectrum _ i).mp hi)
  exact ⟨prefix_slack h hh hs hp,fun _ hi => next_cut h hh hs hp hi,
    tail_mass hh hs hp⟩

end
end Cycle65
