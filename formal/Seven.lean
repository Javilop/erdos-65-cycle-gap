module
public import Rotation
public import Join
public import Cost

/-! Seven lengths, with coincidences allowed. -/
@[expose] public section
open Finset
namespace Cycle65
set_option autoImplicit false
noncomputable section

variable {V : Type*} {G : SimpleGraph V} {p : ℕ → V} {n a b c : ℕ}

/-- Join the b-to-c segment to any earlier path from x to x'. -/
theorem Fork.close (h : Fork G p n a b c) (hbc : b ≤ c)
    {q : ℕ → V} {m k : ℕ} (hq : PathRep G q m)
    (hstart : q 0 = p 0) (hend : q m = p (a-1))
    (hrange : ∀ i ≤ m, ∃ t ≤ a, q i = p t)
    (hk : k = m+(c-b)+2) (hl : 3 ≤ k) : CycleLength G k := by
  refine join_cycle hq (segment h.path hbc h.upper) ?_ ?_ ?_ hk hl
  · intro i hi j hj he
    obtain ⟨t,ht,heq⟩ := hrange i hi
    have hu := h.upper
    have hab := h.lt
    rw [heq] at he
    have := h.path.inj (by omega) (by omega) he
    omega
  · rw [hstart]
    exact h.second.2.2
  · rw [hend]
    rw [Nat.add_sub_of_le hbc]; exact h.edge

theorem Fork.long (h : Fork G p n a b c) (hbc : b ≤ c) :
    CycleLength G (a+1+c-b) := by
  have ha := h.first.1
  have hhi := h.first.2.1
  exact h.close hbc (initial h.path (show a-1 ≤ n by omega)) rfl rfl
    (fun i hi => ⟨i, by omega, rfl⟩) (by omega) (by omega)

theorem Fork.short (h : Fork G p n a b c) (hbc : b ≤ c) :
    CycleLength G (c-b+4) := by
  have ha := h.first.1
  have hhi := h.first.2.1
  let f (i : ℕ) := if i=0 then 0 else if i=1 then a else a-1
  have hf (i : ℕ) : f i ≤ a := by unfold f; split_ifs <;> omega
  have ht : PathRep G (fun i => p (f i)) 2 := by
    constructor
    · intro i j hi hj he
      have hh := h.path.inj ((hf i).trans hhi) ((hf j).trans hhi) he
      unfold f at hh
      split_ifs at hh <;> omega
    · intro i hi
      rcases (by omega : i = 0 ∨ i = 1) with rfl | rfl
      · exact h.first.2.2
      · have ht := (h.path.adj (a-1) (by omega)).symm
        rw [show a-1+1=a by omega] at ht
        exact ht
  exact h.close hbc ht rfl rfl (fun i _ => ⟨_,hf i,rfl⟩) (by omega) (by omega)

theorem Fork.seven (h : Fork G p n a b c) (hbc : b ≤ c)
    {S : Finset ℕ} (hs : ∀ i, CycleLength G i → i ∈ S) (hg : ∀ i ∈ S, 5 ≤ i) :
    present S (a+1) (b+1) (c+1) := by
  have h1 := hs _ (chord_cycle h.path h.first)
  have h2 := hs _ (chord_cycle h.path h.second)
  have h3 := hs _ (chord_cycle h.swap.path h.swap.second)
  have h4 := hs _ (two_chords h.path h.first h.second h.lt)
  have h5 := hs _ (two_chords h.swap.path h.swap.first h.swap.second h.nxt)
  have h6 := hs _ (h.short hbc)
  have h7 := hs _ (h.long hbc)
  have h8 := hg _ h6
  have hab := h.lt
  refine ⟨by omega,by omega,?_⟩
  intro i hi
  simp only [lengths, List.mem_toFinset, List.mem_cons, List.not_mem_nil,
    or_false, Nat.add_sub_add_right] at hi
  rcases hi with rfl|rfl|rfl|rfl|rfl|rfl|rfl
  · exact h1
  · exact h2
  · exact h3
  · simpa only [Nat.succ_sub_succ_eq_sub] using h4
  · simpa only [Nat.succ_sub_succ_eq_sub] using h5
  · simpa only [Nat.succ_sub_succ_eq_sub] using h6
  · rw [show a+1+(c+1)-(b+1)=a+1+c-b by omega]
    exact h7

end
end Cycle65
