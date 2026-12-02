import Mathlib.LinearAlgebra.Dimension.Finrank
import Mathlib.LinearAlgebra.Dimension.Subsingleton

/-!
# Nonzero common input for injective lifts

This file checks the finite-dimensional linear algebra used in the new
unnumbered nonvanishing proposition of Section 11. It does not import the
unbuilt `grh` project. The application to the pinned maps is a paper deduction
recorded in `notes/seesaw-nonvanishing.md`.
-/

noncomputable section

namespace R6Seesaw

variable {K S V W I J : Type*} [Field K]
  [AddCommGroup S] [Module K S]
  [AddCommGroup V] [Module K V]
  [AddCommGroup W] [Module K W]

/-- A positive-dimensional span of projected images forces the original map
to be nonzero. No injectivity of a projection is assumed. -/
theorem map_ne_zero_of_positive_projected_span
    (P : S →ₗ[K] V) (E : I → V →ₗ[K] W) (t : Set I)
    (hspan : 0 < Module.finrank K ↥(⨆ i ∈ t, (E i ∘ₗ P).range)) :
    P ≠ 0 := by
  intro hP
  have hz : (⨆ i ∈ t, (E i ∘ₗ P).range) = ⊥ := by
    simp [hP]
  rw [hz] at hspan
  have hbot : Module.finrank K (⊥ : Submodule K W) = 0 :=
    Module.finrank_eq_of_rank_eq (rank_bot K W)
  rw [hbot] at hspan
  exact Nat.lt_irrefl 0 hspan

/-- The same source vector survives every member of a family of injective
linear maps, even when their target spaces vary with the member. -/
theorem exists_common_nonzero_input
    {Z : J → Type*} [∀ j, AddCommGroup (Z j)] [∀ j, Module K (Z j)]
    (P : S →ₗ[K] V) (hP : P ≠ 0)
    (A : (j : J) → V →ₗ[K] Z j) (hA : ∀ j, Function.Injective (A j)) :
    ∃ x : S, P x ≠ 0 ∧ ∀ j, A j (P x) ≠ 0 := by
  classical
  have hex : ∃ x : S, P x ≠ 0 := by
    by_contra h
    apply hP
    apply LinearMap.ext
    intro x
    by_contra hx
    exact h ⟨x, hx⟩
  obtain ⟨x, hx⟩ := hex
  refine ⟨x, hx, fun j hz ↦ hx ?_⟩
  apply hA j
  simpa using hz

/-- A scalar identity transfers nonvanishing to its upper output. -/
theorem upper_output_ne_zero {Z : Type*} [AddCommGroup Z] [Module K Z]
    (u v : Z) (c : K) (h : u = c • v) (hu : u ≠ 0) : v ≠ 0 := by
  intro hv
  apply hu
  simp [h, hv]

/-- A nonzero lower output also excludes a zero unfolding scalar. -/
theorem unfolding_scalar_ne_zero {Z : Type*} [AddCommGroup Z] [Module K Z]
    (u v : Z) (c : K) (h : u = c • v) (hu : u ≠ 0) : c ≠ 0 := by
  intro hc
  apply hu
  simp [h, hc]

#print axioms map_ne_zero_of_positive_projected_span
#print axioms exists_common_nonzero_input
#print axioms upper_output_ne_zero
#print axioms unfolding_scalar_ne_zero

end R6Seesaw
