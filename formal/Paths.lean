module
public import Mathlib.Combinatorics.SimpleGraph.Finite
public import Mathlib.Data.Nat.Find
public import Mathlib.Data.Fintype.Card

/-! Longest paths and the first two endpoint chords. -/
@[expose] public section
open Finset
namespace Cycle65
set_option autoImplicit false
noncomputable section

variable {V : Type*} {G : SimpleGraph V} {p : ℕ → V} {n a : ℕ}

/-- A path on the indices 0 through n, so that n is its number of edges. -/
structure PathRep (G : SimpleGraph V) (p : ℕ → V) (n : ℕ) : Prop where
  inj : ∀ {i j : ℕ}, i ≤ n → j ≤ n → p i = p j → i = j
  adj : ∀ i < n, G.Adj (p i) (p (i+1))

/-- The first and last vertices of an injective path are joined by a closing edge. -/
def CycleLength (G : SimpleGraph V) (k : ℕ) : Prop :=
  ∃ (m : ℕ) (p : ℕ → V), 2 ≤ m ∧ k = m+1 ∧ PathRep G p m ∧ G.Adj (p 0) (p m)

def Longest (G : SimpleGraph V) (n : ℕ) : Prop :=
  ∀ m : ℕ, ∀ q : ℕ → V, PathRep G q m → m ≤ n

def Chord (G : SimpleGraph V) (p : ℕ → V) (n a : ℕ) : Prop :=
  2 ≤ a ∧ a ≤ n ∧ G.Adj (p 0) (p a)

theorem path_bound [Fintype V] (hp : PathRep G p n) : n + 1 ≤ Fintype.card V := by
  let f : Fin (n+1) → V := fun i => p i.val
  have hf : Function.Injective f := by
    intro i j h
    exact Fin.ext (hp.inj (Nat.le_of_lt_succ i.isLt) (Nat.le_of_lt_succ j.isLt) h)
  simpa only [Fintype.card_fin] using Fintype.card_le_of_injective f hf

theorem maximal_path (G : SimpleGraph V) [Fintype V] [Nonempty V] :
    ∃ (n : ℕ) (p : ℕ → V), Longest G n ∧ PathRep G p n := by
  classical
  let P (m : ℕ) := ∃ q, PathRep G q m
  have h0 : P 0 := by
    obtain ⟨x⟩ := ‹Nonempty V›
    exact ⟨fun _ => x, fun {_ _} _ _ _ => by omega, fun _ _ => by omega⟩
  let n := Nat.findGreatest P (Fintype.card V)
  obtain ⟨p,hp⟩ := Nat.findGreatest_spec (P := P) (Nat.zero_le (Fintype.card V)) h0
  exact ⟨n, p, fun m q hq => Nat.le_findGreatest (P := P)
    (Nat.le_of_succ_le (path_bound hq)) ⟨q,hq⟩,hp⟩

theorem endpoint_neighbor (hp : PathRep G p n) (hl : Longest G n)
    {w : V} (hw : G.Adj (p 0) w) : ∃ i ≤ n, p i = w := by
  by_contra! h
  let q : ℕ → V := fun i => if i = 0 then w else p (i-1)
  have he (i : ℕ) : q (i+1) = p i := by simp [q]
  have hq : PathRep G q (n+1) := by
    constructor
    · intro i j hi hj hij
      cases i with
      | zero =>
        cases j with
        | zero => rfl
        | succ j =>
          rw [he] at hij
          exact (h j (by omega) hij.symm).elim
      | succ i =>
        rw [he] at hij
        cases j with
        | zero => exact (h i (by omega) hij).elim
        | succ j =>
          rw [he] at hij
          exact congrArg Nat.succ (hp.inj (by omega) (by omega) hij)
    · intro i hi
      cases i with
      | zero => rw [he]; exact hw.symm
      | succ i => rw [he,he]; exact hp.adj i (by omega)
  exact (Nat.not_succ_le_self n) (hl _ q hq)

theorem avoid_two [Fintype V] [DecidableRel G.Adj] {x : V}
    (hd : 3 ≤ G.degree x) (u v : V) :
    ∃ w, G.Adj x w ∧ w ≠ u ∧ w ≠ v := by
  classical
  by_contra! h
  have hs : G.neighborFinset x ⊆ insert u ({v} : Finset V) := by
    intro w hw
    rw [SimpleGraph.mem_neighborFinset] at hw
    by_cases hwu : w = u
    · simp [hwu]
    · simp [h w hw hwu]
  have ht := (Finset.card_le_card hs).trans (Finset.card_insert_le u {v})
  rw [SimpleGraph.card_neighborFinset_eq_degree, Finset.card_singleton] at ht
  omega

theorem other_chord [Fintype V] [DecidableRel G.Adj]
    (hd : ∀ x, 3 ≤ G.degree x) (hl : Longest G n)
    (hp : PathRep G p n) (u : ℕ) : ∃ b, Chord G p n b ∧ b ≠ u := by
  obtain ⟨w, hw, h1, hu⟩ := avoid_two (hd (p 0)) (p 1) (p u)
  obtain ⟨b,hb,rfl⟩ := endpoint_neighbor hp hl hw
  have h0 : b ≠ 0 := fun h => hw.ne (congrArg p h.symm)
  have h1' : b ≠ 1 := fun h => h1 (congrArg p h)
  exact ⟨b, ⟨by omega, hb, hw⟩, fun h => hu (congrArg p h)⟩

end
end Cycle65
