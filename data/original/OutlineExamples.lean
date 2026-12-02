import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Data.Nat.Factorial.Basic
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

open scoped BigOperators Matrix

namespace RHOutline

/-- The numerator and denominator of the triplication formula in Step 6 after
clearing the denominator of the doubling formula and using y² = 1 - x⁴. -/
theorem lemniscateTriplicationAlgebra {R : Type*} [CommRing R]
    (x y : R) (h : y ^ 2 = 1 - x ^ 4) :
    2 * x * y ^ 2 * (1 + x ^ 4) + x * (1 - 6 * x ^ 4 + x ^ 8) =
        x * (3 - 6 * x ^ 4 - x ^ 8) ∧
      (1 + x ^ 4) ^ 2 + 4 * x ^ 4 * y ^ 2 = 1 + 6 * x ^ 4 - 3 * x ^ 8 := by
  rw [h]
  constructor <;> ring

/-- The squared norm calculation used in A.1, given the factorial weight of the monomial. -/
theorem oneVectorSquaredNorm (A : ℚ) (n : ℕ) :
    (A / (n.factorial : ℚ)) ^ 2 * n.factorial = A ^ 2 / (n.factorial : ℚ) := by
  have h : (n.factorial : ℚ) ≠ 0 := by exact_mod_cast Nat.factorial_ne_zero n
  rw [div_pow, pow_two (n.factorial : ℚ), ← div_div, div_mul_cancel₀ _ h]

/-- Rubinstein's Appendix A.2, the exact Gaussian-weighted Gram determinant
formula for the eight vectors, with their coefficients supplied by X. -/
theorem gramDeterminant (X : Matrix (Fin 8) (Fin 8) ℚ) (n : Fin 8 → ℕ) :
    (X * Matrix.diagonal (fun j => ((n j).factorial : ℚ)⁻¹) * X.transpose).det =
      X.det ^ 2 / ∏ j, ((n j).factorial : ℚ) := by
  rw [Matrix.det_mul, Matrix.det_mul, Matrix.det_diagonal, Matrix.det_transpose,
      Finset.prod_inv_distrib, div_eq_mul_inv]
  ring

/-- The determinant expansion in A.2 preserves any common lower bound on the
exponent of p in the permutation products, given the entrywise divisibility. -/
theorem determinantDivisibility (X : Matrix (Fin 8) (Fin 8) ℤ) (e : Fin 8 → Fin 8 → ℕ)
    (p : ℤ) (m : ℕ) (hEntry : ∀ i j, p ^ e i j ∣ X i j)
    (hSum : ∀ σ : Equiv.Perm (Fin 8), m ≤ ∑ i, e (σ i) i) : p ^ m ∣ X.det := by
  rw [Matrix.det_apply']
  apply Finset.dvd_sum
  intro σ _
  apply dvd_mul_of_dvd_right _ _
  refine dvd_trans (pow_dvd_pow p (hSum σ)) ?_
  rw [← Finset.prod_pow_eq_pow_sum]
  exact Finset.prod_dvd_prod_of_dvd _ _ fun i _ => hEntry (σ i) i

/-- Multiplication by a + bα + cα² in the basis (1, α, α²), using α³ = α + 1. -/
def cubicMultiplication (a b c : ℤ) : Matrix (Fin 3) (Fin 3) ℤ :=
  !![a, c, b; b, a + c, b + c; c, b, a + c]

/-- The exact norm calculation for the supplied τ₅ polynomial in A.3. -/
theorem tauFiveNorm :
    (cubicMultiplication 63452160 111144960 83877120).det =
      2 ^ 24 * 3 ^ 12 * 5 ^ 3 * 11 * 17 * 23 := by
  norm_num [cubicMultiplication, Matrix.det_fin_three]

private abbrev CubicCoefficients := ℤ × ℤ × ℤ

private def cubicProduct (x y : CubicCoefficients) : CubicCoefficients :=
  let (a, b, c) := x
  let (d, e, f) := y
  let degreeThree := b * f + c * e
  let degreeFour := c * f
  (a * d + degreeThree, a * e + b * d + degreeThree + degreeFour,
    a * f + b * e + c * d + degreeFour)

private def cubicAdd (x y : CubicCoefficients) : CubicCoefficients :=
  (x.1 + y.1, x.2.1 + y.2.1, x.2.2 + y.2.2)

private def cubicScale (k : ℤ) (x : CubicCoefficients) : CubicCoefficients :=
  (k * x.1, k * x.2.1, k * x.2.2)

private def curveACubed : CubicCoefficients :=
  let a : CubicCoefficients := (-1321920, -2315520, -1747440)
  cubicProduct (cubicProduct a a) a

private def curveDenominator : CubicCoefficients :=
  let b : CubicCoefficients := (1387435392, 2434707072, 1837866240)
  cubicAdd (cubicScale 4 curveACubed) (cubicScale 27 (cubicProduct b b))

/-- Substituting the displayed curve's j-invariant into the polynomial in A.3,
after clearing denominators in the cubic coefficient arithmetic. -/
theorem threeClassCurveJRelation :
    let n := cubicScale 6912 curveACubed
    let d := curveDenominator
    let n₂ := cubicProduct n n
    let d₂ := cubicProduct d d
    d ≠ (0, 0, 0) ∧
      cubicAdd (cubicProduct n₂ n)
        (cubicAdd (cubicScale 3491750 (cubicProduct n₂ d))
          (cubicAdd (cubicScale (-5151296875) (cubicProduct n d₂))
            (cubicScale 12771880859375 (cubicProduct d₂ d)))) = (0, 0, 0) := by
  decide

/-- The multiplication determinant for Δ = -16(4A³ + 27B²) from A.3. -/
theorem threeClassCurveDiscriminantNorm :
    let Δ := cubicScale (-16) curveDenominator
    (cubicMultiplication Δ.1 Δ.2.1 Δ.2.2).det = -(2 ^ 72 * 3 ^ 36 * 23 ^ 3) := by
  norm_num [cubicScale, curveDenominator, cubicAdd, cubicProduct, curveACubed,
    cubicMultiplication, Matrix.det_fin_three]

/-- The real-log simplification of E in A.3 with the three imaginary parts
and absolute discriminant norm substituted. -/
theorem threeClassScaleConstant :
    Real.log 2 - 2 * Real.log Real.pi + (1 / 2 : ℝ) * Real.log 23 +
        (Real.log (Real.sqrt 23 / 2) + Real.log (Real.sqrt 23 / 4) +
          Real.log (Real.sqrt 23 / 4)) / 3 +
        Real.log ((2 : ℝ) ^ 72 * 3 ^ 36 * 23 ^ 3) / 18 =
      (10 / 3 : ℝ) * Real.log 2 + 2 * Real.log 3 - 2 * Real.log Real.pi +
        (7 / 6 : ℝ) * Real.log 23 := by
  have hsqrt : Real.sqrt 23 ≠ 0 := (Real.sqrt_pos.2 (by norm_num)).ne'
  have hfour : Real.log 4 = 2 * Real.log 2 := by
    convert Real.log_pow (2 : ℝ) 2 using 1
    norm_num
  have htwo : (2 : ℝ) ^ 72 ≠ 0 := pow_ne_zero _ two_ne_zero
  have hthree : (3 : ℝ) ^ 36 ≠ 0 := pow_ne_zero _ (by norm_num)
  have hdisc : (23 : ℝ) ^ 3 ≠ 0 := pow_ne_zero _ (by norm_num)
  rw [Real.log_div hsqrt (by norm_num : (2 : ℝ) ≠ 0),
    Real.log_div hsqrt (by norm_num : (4 : ℝ) ≠ 0), hfour,
    Real.log_sqrt (by norm_num : 0 ≤ (23 : ℝ)), Real.log_mul (mul_ne_zero htwo hthree) hdisc,
    Real.log_mul htwo hthree, Real.log_pow, Real.log_pow, Real.log_pow]
  norm_num
  ring

/-- The determinant step of A.4 under the three-block Gram model. Here k counts
the lifts after the first one, and P is the one-step Gram matrix. -/
theorem chainGramDet {R : Type*} [CommRing R] [Star R]
    (X : Matrix (Fin 3 × Fin 3) (Fin 3 × Fin 3) R) (P : Matrix (Fin 3) (Fin 3) R) (k : ℕ) :
    (X.conjTranspose * Matrix.blockDiagonal (fun _ : Fin 3 => P ^ k) * X).det =
      (X.conjTranspose * X).det * P.det ^ (3 * k) := by
  simp [Matrix.det_mul, Matrix.det_pow, ← pow_mul, mul_assoc, mul_comm]

end RHOutline

#print axioms RHOutline.lemniscateTriplicationAlgebra
#print axioms RHOutline.oneVectorSquaredNorm
#print axioms RHOutline.gramDeterminant
#print axioms RHOutline.determinantDivisibility
#print axioms RHOutline.tauFiveNorm
#print axioms RHOutline.threeClassCurveJRelation
#print axioms RHOutline.threeClassCurveDiscriminantNorm
#print axioms RHOutline.threeClassScaleConstant
#print axioms RHOutline.chainGramDet
