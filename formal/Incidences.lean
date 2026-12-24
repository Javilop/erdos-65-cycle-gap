module
public import Four
public import Mathlib.Tactic.Linarith

/-! The four-cycle case of the gap estimate. -/
@[expose] public section
open Finset
namespace Cycle65
set_option autoImplicit false
noncomputable section

variable {V : Type*} [Fintype V]

/-- At girth four the first two chords already give two distinct cycle lengths. -/
theorem two_lengths [Nonempty V] {G : SimpleGraph V} [DecidableRel G.Adj]
    (hd : ∀ x, 3 ≤ G.degree x) :
    ∃ i j, i < j ∧ CycleLength G i ∧ CycleLength G j := by
  obtain ⟨p,n,a,b,c,h,_⟩ := fork_exists hd
  exact ⟨a+1,b+1,Nat.succ_lt_succ h.lt,chord_cycle h.path h.first,
    chord_cycle h.path h.second⟩

/-- Count leaf and free-edge incidences away from the set of chosen centres.
No disjointness of the vertex sets of the four-cycle classes is required. -/
theorem incidences [DecidableEq V] (Z : Finset V) (f g : V → ℕ)
    (hi : ∀ x ∉ Z, 3 ≤ 2*f x + g x) :
    2 * Fintype.card V ≤ 2 * #Z + ∑ x, f x + ∑ x, g x := by
  have hx : (∑ _x : V, (2:ℕ)) ≤
      ∑ x : V, ((if x ∈ Z then 2 else 0)+ f x + g x) := by
    refine Finset.sum_le_sum fun x _ => ?_
    by_cases h : x ∈ Z
    · rw [ite_eq_left h]
      omega
    · have h' := hi x h
      rw [ite_eq_right h]
      omega
  rw [Finset.sum_add_distrib, Finset.sum_add_distrib, ← Finset.sum_filter] at hx
  simpa [Finset.sum_const, mul_comm 2] using hx

/-- After replacing each K(2,r) by a spanning tree we retain L+h+t edges. -/
theorem four_cycle_deletion [DecidableEq V] (Z : Finset V) (f g : V → ℕ)
    (L h t : ℕ) (hn : 4 ≤ Fintype.card V)
    (he : 2*L+t = 2*Fintype.card V-4)
    (hz : #Z ≤ 2*h) (hf : ∑ x, f x = L) (hg : ∑ x, g x = 2*t)
    (hi : ∀ x ∉ Z, 3 ≤ 2*f x + g x) :
    10*(Fintype.card V - 2)+8+t ≤ 8*(L+h+t) := by
  have hcount := incidences Z f g hi
  omega

/-- If the exact reciprocal budget is 2501/10000, a four-cycle forces
every other length to be at least 10000. -/
theorem after_four {S : Finset ℕ} (h : 4 ∈ S) (hs : mass S ≤ 2501/10000)
    {i : ℕ} (hi : i ∈ S) (hi' : i ≠ 4) (hp : 0 < i) : 10000 ≤ i := by
  have hu : ({i,4}:Finset ℕ) ⊆ S := by
    simpa only [Finset.insert_subset_iff, Finset.singleton_subset_iff] using And.intro hi h
  have hv : mass {i,4} ≤ mass S :=
    Finset.sum_le_sum_of_subset_of_nonneg hu (fun _ _ _ => by positivity)
  have ht := hv.trans hs
  unfold mass at ht
  rw [Finset.sum_insert (by simpa using hi'), Finset.sum_singleton] at ht
  have he : 1/(i:ℚ) ≤ 1/10000 := by
    norm_num at ht ⊢
    linarith
  have hh := (div_le_iff₀ (by exact_mod_cast hp : (0:ℚ) < i)).mp he
  exact_mod_cast (show (10000:ℚ) ≤ i by linarith)

end
end Cycle65
