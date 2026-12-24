module
public import Mathlib.Data.Nat.Prime.Basic
public import Mathlib.Data.List.Range
public import Mathlib.Data.Rat.Cast.Order
public import Mathlib.Algebra.Order.BigOperators.Group.Finset
public import Mathlib.Tactic.NormNum

/-! A divisor test for the equality case of Erdős 65(ii). -/
@[expose] public section
open Finset
namespace Cycle65
set_option autoImplicit false
noncomputable section

/-- Integer scale used by Psykovsky's certificate. -/
def R : ℕ := 1200000000000

def divisors : List ℕ :=
  (List.range 14).flatMap fun i =>
    (List.range 2).flatMap fun j =>
      (List.range 12).map fun k => 2^i * 3^j * 5^k

theorem mem_divisors {a : ℕ} (ha : a ∣ R) : a ∈ divisors := by
  have hp : R = 2^13 * 3^1 * 5^11 := by decide
  rw [hp] at ha
  obtain ⟨x, y, hx, hy, rfl⟩ := Nat.dvd_mul.mp ha
  obtain ⟨u, v, hu, hv, rfl⟩ := Nat.dvd_mul.mp hx
  obtain ⟨i, hi, rfl⟩ := (Nat.dvd_prime_pow Nat.prime_two).mp hu
  obtain ⟨j, hj, rfl⟩ := (Nat.dvd_prime_pow Nat.prime_three).mp hv
  obtain ⟨k, hk, rfl⟩ := (Nat.dvd_prime_pow Nat.prime_five).mp hy
  exact List.mem_flatMap.mpr ⟨i, List.mem_range.mpr (by omega),
    List.mem_flatMap.mpr ⟨j, List.mem_range.mpr (by omega),
      List.mem_map.mpr ⟨k, List.mem_range.mpr (by omega), rfl⟩⟩⟩

def good (i : ℕ) : Bool := 5 ≤ i && R % i == 0

def later (a : ℕ) : List ℕ :=
  divisors.filter fun b => a < b && good (b-a+2)

def lengths (a b c : ℕ) : List ℕ := [a, b, c, b-a+2, c-a+2, c-b+4, a+c-b]

def cost (l : List ℕ) : ℕ := (l.dedup.map (fun x => R/x)).sum

def branch (a : ℕ) : Bool :=
  if a < 5 then true else
  let L := later a
  L.all fun b => L.all fun c =>
    if b < c && good (c-b+4) && good (a+c-b) then
      decide (301500000000 ≤ cost (lengths a b c))
    else true

set_option maxHeartbeats 6000000 in
set_option maxRecDepth 8192 in
theorem check_all : divisors.all branch = true := by decide +kernel

end
end Cycle65
