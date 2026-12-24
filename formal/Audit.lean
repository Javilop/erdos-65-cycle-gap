module
public import Incidences

/-! Statements with explicit constants for the endpoint and counting arguments. -/
@[expose] public section
open Finset
namespace Cycle65
set_option autoImplicit false
noncomputable section

namespace Check

variable {V : Type*} [Fintype V] [Nonempty V] {G : SimpleGraph V} [DecidableRel G.Adj]

theorem spectrumBound (hd : ∀ x, 3 ≤ G.degree x)
    (hg : ∀ i, CycleLength G i → 5 ≤ i)
    (hs : ∑ i ∈ spectrum G, (1:ℚ)/i ≤ 1/4) :
    (∃ i, CycleLength G i ∧ ¬ i ∣ 1200000000000) ∧
    (∑ i ∈ spectrum G, 1200000000000 / i) < 300000000000 :=
  graph_slack hd hg hs

theorem everyPrefix (hd : ∀ x, 3 ≤ G.degree x)
    (hg : ∀ i, CycleLength G i → 5 ≤ i)
    (hs : ∑ i ∈ spectrum G, (1:ℚ)/i ≤ 1/4)
    (P : Finset ℕ) (hp : P ⊆ spectrum G) :
    (∑ i ∈ spectrum G \ P, 1200000000000 / i) < 300000000000 - price P ∧
    (∀ i ∈ spectrum G \ P, 1200000000000 < (300000000000 - price P) * i) ∧
    (1200000000000:ℚ) * (∑ i ∈ spectrum G \ P, (1:ℚ) / i) ≤ ↑(300000000000 - price P) :=
  graph_prefix hd hg hs P hp

theorem different (hd : ∀ x, 3 ≤ G.degree x)
    (hg : ∀ i, CycleLength G i → 5 ≤ i) :
    4 ≤ #(spectrum G) :=
  four_lengths hd hg

theorem twice (hd : ∀ x, 3 ≤ G.degree x) :
    ∃ i j, i < j ∧ CycleLength G i ∧ CycleLength G j :=
  two_lengths hd

theorem retained {W : Type*} [Fintype W] [DecidableEq W] (Z : Finset W) (f g : W → ℕ)
    (L h t : ℕ) (hn : 4 ≤ Fintype.card W)
    (he : 2*L+t = 2*Fintype.card W-4)
    (hz : #Z ≤ 2*h) (hf : ∑ x, f x = L) (hg : ∑ x, g x = 2*t)
    (hi : ∀ x ∉ Z, 3 ≤ 2*f x + g x) :
    10*(Fintype.card W - 2)+8+t ≤ 8*(L+h+t) :=
  four_cycle_deletion Z f g L h t hn he hz hf hg hi

theorem gap {S : Finset ℕ} (h : 4 ∈ S)
    (hs : ∑ i ∈ S, (1:ℚ)/i ≤ 2501/10000)
    {i : ℕ} (hi : i ∈ S) (hi' : i ≠ 4) (hp : 0 < i) :
    10000 ≤ i :=
  after_four h hs hi hi' hp

theorem arithmetic {S : Finset ℕ} {a b c : ℕ}
    (h : a < b ∧ b < c ∧
       [a,b,c,b-a+2,c-a+2,c-b+4,a+c-b].toFinset ⊆ S)
    (hg : ∀ i ∈ S, 5 ≤ i) (hd : ∀ i ∈ S, i ∣ 1200000000000) :
    301500000000 ≤ ∑ i ∈ S, 1200000000000 / i :=
  rounded_obstruction h hg hd

end Check

end
end Cycle65
