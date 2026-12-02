module
public import Mathlib.LinearAlgebra.Matrix.Determinant.Basic

public section

noncomputable section
open scoped Matrix
namespace New.RoundSix
variable {R : Type*} [CommRing R] [StarRing R]
variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- Three identical degree blocks. Indices are (class, degree). -/
theorem squareBlockDiagonal_det
    (X : Matrix (ι × Fin 3) (ι × Fin 3) R)
    (P : Matrix ι ι R) (t : ℕ) :
    Matrix.det (Xᴴ * Matrix.blockDiagonal (fun _ : Fin 3 => P ^ t) * X) =
      (star (Matrix.det X) * Matrix.det X) * Matrix.det P ^ (3 * t) := by
  simp only [Matrix.det_mul, Matrix.det_conjTranspose, Matrix.det_blockDiagonal,
    Matrix.det_pow, Finset.prod_const, Finset.card_univ, Fintype.card_fin]
  rw [← pow_mul, Nat.mul_comm t 3]
  ac_rfl

/-- H_m = H_1 det(P)^(3(m-1)) with t=m-1. -/
theorem squareBlockDiagonal_gram_det
    (X : Matrix (ι × Fin 3) (ι × Fin 3) R)
    (P : Matrix ι ι R) (t : ℕ) :
    Matrix.det (Xᴴ * Matrix.blockDiagonal (fun _ : Fin 3 => P ^ t) * X) =
      Matrix.det (Xᴴ * X) * Matrix.det P ^ (3 * t) := by
  rw [squareBlockDiagonal_det, Matrix.det_mul, Matrix.det_conjTranspose]

#print axioms squareBlockDiagonal_det
#print axioms squareBlockDiagonal_gram_det
end New.RoundSix
