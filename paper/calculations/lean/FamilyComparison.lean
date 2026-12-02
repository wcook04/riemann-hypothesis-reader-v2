module
public import Lean.Elab.Tactic.Omega

public section
namespace New.RoundSix

/-- General family comparison for integer coefficients of a common
positive logarithmic unit. No rank or sign condition is needed to rearrange. -/
theorem family_comparison_rearrangement (D n h E δ R : Int)
    (hlong : D * (h - 3 * E) ≤ n * (h - R + E) + 2 * δ) :
    n * R ≤ (n - D) * h + (n + 3 * D) * E + 2 * δ := by
  simp only [Int.mul_sub, Int.mul_add, Int.sub_mul, Int.add_mul] at hlong ⊢
  rw [Int.mul_left_comm D 3 E] at hlong
  rw [Int.mul_assoc (3 : Int) D E]
  omega

/-- The sign hypotheses remove exactly the baseline contribution. -/
theorem family_comparison_baseline_removed (D n h E δ R : Int)
    (hn : n ≤ D) (hh : 0 ≤ h)
    (hlong : D * (h - 3 * E) ≤ n * (h - R + E) + 2 * δ) :
    n * R ≤ (n + 3 * D) * E + 2 * δ := by
  have hcomp := family_comparison_rearrangement D n h E δ R hlong
  have hprod : 0 ≤ (D - n) * h := Int.mul_nonneg (by omega) hh
  simp only [Int.sub_mul] at hcomp hprod
  omega

/-- Exact rearrangement for the appendix model D=4, n=3.
All quantities are integer coefficients of log 2. -/
theorem toy_rearrangement (h E δ R : Int)
    (hlong : 4 * (h - 3 * E) ≤ 3 * (h - R + E) + 2 * δ) :
    3 * R ≤ -h + 15 * E + 2 * δ := by
  omega

/-- Nonnegativity of the baseline is exactly what permits its removal. -/
theorem toy_baseline_removed (h E δ R : Int) (hh : 0 ≤ h)
    (hlong : 4 * (h - 3 * E) ≤ 3 * (h - R + E) + 2 * δ) :
    3 * R ≤ 15 * E + 2 * δ := by
  have := toy_rearrangement h E δ R hlong
  omega

/-- The lattice example attains equality before removing the baseline. -/
theorem toy_equality :
    (4 : Int) * (30 - 3 * 3) = 3 * (30 - 17 + 3) + 2 * 18 := by
  decide

/-- The discarded baseline term lowers the allowance by ten units. -/
theorem toy_gap :
    (15 : Int) * 3 + 2 * 18 - 3 * 17 = 30 := by
  decide

#print axioms family_comparison_rearrangement
#print axioms family_comparison_baseline_removed
#print axioms toy_rearrangement
#print axioms toy_baseline_removed
#print axioms toy_equality
#print axioms toy_gap
end New.RoundSix
