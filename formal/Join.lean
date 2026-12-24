module
public import Paths

/-! Simple cycles from two disjoint paths. -/
@[expose] public section
open Finset
namespace Cycle65
set_option autoImplicit false
noncomputable section

variable {V : Type*} {G : SimpleGraph V} {p : ℕ → V} {n a b c : ℕ}

/-- Join two disjoint paths at both ends by two edges. A path may be a singleton. -/
theorem join_cycle {q : ℕ → V} {m k : ℕ}
    (hp : PathRep G p n) (hq : PathRep G q m)
    (hd : ∀ i ≤ n, ∀ j ≤ m, p i ≠ q j)
    (h0 : G.Adj (p 0) (q 0)) (h1 : G.Adj (p n) (q m))
    (hk : k = n+m+2) (hl : 3 ≤ k) : CycleLength G k := by
  let f (i : ℕ) := if i ≤ n then p i else q (n+m+1-i)
  have f1 (i) (hi : i ≤ n) : f i = p i := by simp [f, hi]
  have f2 (i) (hi : n < i) : f i = q (n+m+1-i) := by simp [f, not_le.mpr hi]
  refine ⟨n+m+1, f, by omega, by omega, ⟨?_,?_⟩, ?_⟩
  · intro i j hi hj he
    by_cases h : i ≤ n
    · rw [f1 i h] at he
      by_cases h' : j ≤ n
      · rw [f1 j h'] at he
        exact hp.inj h h' he
      rw [f2 j (by omega)] at he
      exact (hd i h _ (by omega) he).elim
    rw [f2 i (by omega)] at he
    by_cases h' : j ≤ n
    · rw [f1 j h'] at he
      exact (hd j h' _ (by omega) he.symm).elim
    rw [f2 j (by omega)] at he
    have := hq.inj (by omega) (by omega) he
    omega
  · intro i hi
    by_cases h : i < n
    · rw [f1 _ h.le, f1 _ (by omega)]
      exact hp.adj i h
    by_cases h' : i = n
    · subst i
      rw [f1 _ le_rfl, f2 _ (by omega), show n+m+1-(n+1)=m by omega]
      exact h1
    rw [f2 i (by omega), f2 (i+1) (by omega)]
    have hx := (hq.adj (n+m+1-(i+1)) (by omega)).symm
    rw [show n+m+1-(i+1)+1 = n+m+1-i by omega] at hx
    exact hx
  · rw [f1 _ (by omega), f2 _ (by omega), Nat.sub_self]
    exact h0

theorem initial (hp : PathRep G p n) (ha : a ≤ n) : PathRep G p a :=
  ⟨fun hi hj => hp.inj (hi.trans ha) (hj.trans ha),
    fun i hi => hp.adj i (hi.trans_le ha)⟩

theorem segment (hp : PathRep G p n) (hab : a ≤ b) (hb : b ≤ n) :
    PathRep G (fun i => p (a+i)) (b-a) := by
  constructor
  · intro i j hi hj he
    have := hp.inj (by omega) (by omega) he
    omega
  · intro i hi
    exact hp.adj (a+i) (by omega)

theorem chord_cycle (hp : PathRep G p n) (ha : Chord G p n a) :
    CycleLength G (a+1) :=
  ⟨a,p,ha.1,rfl,initial hp ha.2.1,ha.2.2⟩

theorem two_chords (hp : PathRep G p n) (ha : Chord G p n a) (hb : Chord G p n b)
    (hab : a < b) : CycleLength G (b-a+2) := by
  have he : G.Adj (p 0) (p (a+(b-a))) := by
    rw [Nat.add_sub_of_le hab.le]
    exact hb.2.2
  refine join_cycle (initial hp (Nat.zero_le n)) (segment hp hab.le hb.2.1)
    ?_ ha.2.2 he (by omega) (by omega)
  intro i hi j hj hij
  have hz := ha.1
  have ht := hb.2.1
  have := hp.inj (by omega) (by omega) hij
  omega

end
end Cycle65
