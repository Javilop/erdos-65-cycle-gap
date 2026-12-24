module
public import Paths

/-! A longest path with ordered second chords. -/
@[expose] public section
open Finset
namespace Cycle65
set_option autoImplicit false
noncomputable section

variable {V : Type*} {G : SimpleGraph V} {p : ℕ → V} {n a b c : ℕ}

/-- Reversing the part before the first chord leaves the rest in place. -/
def rev (p : ℕ → V) (a i : ℕ) : V :=
  if i < a then p (a-1-i) else p i

theorem rev_zero (p : ℕ → V) (ha : 2 ≤ a) : rev p a 0 = p (a-1) := by
  simp [rev, show 0 < a by omega]

theorem rev_end (p : ℕ → V) (ha : 2 ≤ a) : rev p a (a-1) = p 0 := by
  simp [rev, show a-1 < a by omega]

theorem rev_tail (p : ℕ → V) (ha : a ≤ b) : rev p a b = p b := by
  simp [rev, not_lt.mpr ha]

theorem rotated (hp : PathRep G p n) (ha : Chord G p n a) :
    PathRep G (rev p a) n := by
  obtain ⟨hl,hu,he⟩ := ha
  constructor
  · intro i j hi hj hij
    unfold rev at hij
    split at hij <;> split at hij <;>
      have ht := hp.inj (by omega) (by omega) hij <;> omega
  · intro i hi
    by_cases h : i+1 < a
    · have h' : i < a := by omega
      simp only [rev, ite_eq_left h, ite_eq_left h']
      have hx := (hp.adj (a-1-(i+1)) (by omega)).symm
      rw [show a-1-(i+1)+1 = a-1-i by omega] at hx
      exact hx
    by_cases h' : i < a
    · have het : i = a-1 := by omega
      rw [rev_tail p (show a ≤ i+1 by omega), show i+1 = a by omega, het, rev_end _ hl]
      exact he
    rw [rev_tail p (not_lt.mp h'), rev_tail p (not_lt.mp h)]
    exact hp.adj i hi

theorem rev_chord (hp : PathRep G p n) (ha : Chord G p n a) :
    Chord G (rev p a) n a := by
  refine ⟨ha.1,ha.2.1,?_⟩
  rw [rev_zero p ha.1, rev_tail p le_rfl]
  obtain ⟨hl,hu,_⟩ := ha
  have ht := hp.adj (a-1) (by omega)
  rwa [show a-1+1 = a by omega] at ht

structure Fork (G : SimpleGraph V) (p : ℕ → V) (n a b c : ℕ) : Prop where
  path : PathRep G p n
  first : Chord G p n a
  second : Chord G p n b
  lt : a < b
  nxt : a < c
  upper : c ≤ n
  edge : G.Adj (p (a-1)) (p c)

theorem Fork.swap (h : Fork G p n a b c) : Fork G (rev p a) n a c b := by
  refine ⟨rotated h.path h.first, rev_chord h.path h.first,
    ⟨h.first.1.trans h.nxt.le,h.upper,?_⟩, h.nxt, h.lt, h.second.2.1, ?_⟩
  · rw [rev_zero p h.first.1, rev_tail p h.nxt.le]
    exact h.edge
  · rw [rev_end p h.first.1, rev_tail p h.lt.le]
    exact h.second.2.2

theorem fork_exists [Fintype V] [Nonempty V] [DecidableRel G.Adj]
    (hd : ∀ x, 3 ≤ G.degree x) :
    ∃ (p : ℕ → V) (n a b c : ℕ), Fork G p n a b c ∧ b ≤ c := by
  classical
  obtain ⟨n,q,hl,hq⟩ := maximal_path G
  let P (i : ℕ) := ∃ p, PathRep G p n ∧ Chord G p n i
  have hex : ∃ i, P i := by
    obtain ⟨i,hi,_⟩ := other_chord hd hl hq 1
    exact ⟨i,q,hq,hi⟩
  let a := Nat.find hex
  obtain ⟨p,hp,ha⟩ := Nat.find_spec hex
  have key (u : ℕ → V) (hu : PathRep G u n) : ∃ j, a < j ∧ Chord G u n j := by
    obtain ⟨j,hj,hne⟩ := other_chord hd hl hu a
    have le : a ≤ j := Nat.find_min' hex ⟨u,hu,hj⟩
    exact ⟨j, lt_of_le_of_ne le hne.symm, hj⟩
  obtain ⟨b,hab,hb⟩ := key p hp
  obtain ⟨c,hac,hc⟩ := key _ (rotated hp ha)
  have he := hc.2.2
  rw [rev_zero p ha.1, rev_tail p hac.le] at he
  have h : Fork G p n a b c := ⟨hp,ha,hb,hab,hac,hc.2.1,he⟩
  rcases le_total b c with hbc|hcb
  · exact ⟨p,n,a,b,c,h,hbc⟩
  · exact ⟨_,n,a,c,b,h.swap,hcb⟩

end
end Cycle65
