import Main

open Filter Finset Module New Real Submodule
open scoped Topology

set_option autoImplicit false

namespace RHOutline

/-- Rubinstein §3, using the statement of ordinary RH in Mathlib. -/
theorem ordinaryRH : RiemannHypothesis := riemannHypothesis

/-- Rubinstein §2: the smoothed prime-power sum is centered by its main terms. -/
theorem centeredRemainder {d q : ℕ} [Fact d.Prime] [NeZero q]
    (hd : d ≠ 2) (hq : q.Coprime d) :
    Tendsto (primeRemainder d q) atTop (𝓝 0) :=
  tendsto_primeRemainder hd hq

/-- Rubinstein §10: the two fixed moduli, for all positive real exponents. -/
theorem fixedModulusError {d q : ℕ} [Fact d.Prime] [NeZero q]
    (hd : d ≠ 2) (hq : q.Coprime d) (B : ℝ) :
    ∀ᶠ y : ℝ in atTop, |primeRemainder d q y| ≤ 1 / log y ^ B ∧
      |primeRemainder d 1 y| ≤ 1 / log y ^ B := by
  have hq' := eventually_abs_primeRemainder_le hd hq ⌈B⌉₊
  have h1 := eventually_abs_primeRemainder_le (q := 1) hd (by simp) ⌈B⌉₊
  have hlog : ∀ᶠ y : ℝ in atTop, 1 ≤ log y :=
    tendsto_log_atTop.eventually (eventually_ge_atTop 1)
  filter_upwards [hq', h1, hlog] with y hyq hy1 hy
  have hpow : log y ^ B ≤ log y ^ ⌈B⌉₊ := by
    rw [← Real.rpow_natCast]
    exact rpow_le_rpow_of_exponent_le hy (Nat.le_ceil B)
  have hle := one_div_le_one_div_of_le (rpow_pos_of_pos (by linarith) B) hpow
  exact ⟨hyq.trans hle, hy1.trans hle⟩

/-- Rubinstein §6, with splitting expressed by the quadratic character. -/
theorem primesSplit (P : Parameters) {p s : ℕ}
    (hp : p.Prime) (hq : p ∣ P.q₁ s) : chiK P.d p = 1 :=
  P.chiK_eq_one_of_dvd hp hq

/-- Rubinstein §2 and §10. The paper writes the normalized remainder as R. -/
theorem oneSided {q : ℕ} [NeZero q] (hq : 18480 ∣ q)
    {d : ℕ} [Fact d.Prime] (hd : d ≡ q / 2 - 1 [MOD q])
    {ε : ℝ} (hε : 0 < ε) :
    ∀ᶠ y : ℝ in atTop, primeRemainder d q y ≤ y ^ (-1 / 2 + ε) :=
  eventually_primeRemainder_le_rpow hq hd hε

/-- Rubinstein §9 (M), with the construction's parameters in D. -/
theorem mainInequality {P : Parameters} (D : Data P) :
    D.m * D.totalRemainder ≤ D.f * D.a * D.logB ^ 5 :=
  star_inequality D

/-- Rubinstein §9, the two-scale identity. -/
theorem twoScales {P : Parameters} (D : Data P) :
    D.totalRemainder =
      D.a * (#D.bPlaces * (primeRemainder P.d P.q₀ D.x - primeRemainder P.d P.q₀ D.x₁) +
        #D.aPlaces * primeRemainder P.d 1 D.x₁) :=
  D.totalRemainder_eq

/-- Rubinstein §10, dividing (M) and applying the bound on the two sets of places. -/
theorem divideMain {P : Parameters} (D : Data P) :
    primeRemainder P.d P.q₀ D.x ≤ P.q₀.totient * D.logB ^ 6 / D.m +
      |primeRemainder P.d P.q₀ D.x₁| + D.logB * |primeRemainder P.d 1 D.x₁| :=
  D.primeRemainder_le

/-- Rubinstein §13, Theorem B. -/
theorem enoughForms {P : Parameters} (D : Data P) :
    0 < D.targetDim ∧
    ∃ t : Finset D.chosenGL,
      #t * finrank ℂ D.ramifiedSourceForms ≤ 5 * D.targetDim * log (1 + 2 * D.b ^ 2) ∧
      (1 - 4 / D.b ^ 2) * D.targetDim ≤ finrank ℂ ↥(⨆ s ∈ t, (D.normalizedPoincare s).range) :=
  D.enough_forms

/-- Rubinstein §12, the spanning estimate and the index bound of Theorem A. -/
theorem shortForms {P : Parameters} (D : Data P) :
    (span ℂ {φ ∈ D.integralRamified | ∀ (s : D.chosenGL) (σ : ℂ ≃+* ℂ),
      (D.Θ 1 (D.normalizedPoincare s φ)).normSqAt σ ≤
        exp (D.mainAmount - D.m * D.totalRemainder + D.f * D.a * D.logB ^ 4)} = ⊤) ∧
    (∀ (t : Finset D.chosenGL) (n : ℕ) (y : Fin n → D.targetForms),
      (∀ i : Fin n, ∃ s ∈ t, y i ∈ D.normalizedPoincare s '' D.integralRamified) →
      D.targetLattice.IndexLe y (#t * finrank ℂ D.ramifiedSourceForms * (2 * D.errorUnit))) :=
  ⟨D.span_short_integralRamified_eq_top, fun t _ _ hy => D.indexLe_normalizedPoincare t hy⟩

/-- Rubinstein §8 and §14, the covolume and index bound of Theorem C. -/
theorem integralFormsLong {P : Parameters} (D : Data P) {n : ℕ}
    {y : Fin n → D.targetForms} {δ c : ℝ}
    (hy : LinearIndependent ℂ y) (hn : (1 - 4 / D.b ^ 2) * D.targetDim ≤ n)
    (hδ : D.targetLattice.IndexLe y δ) (hc : D.targetLattice.CovolumeLe y c) :
    D.targetDim * (D.mainAmount - 3 * (D.f * D.a * D.logB ^ 4)) ≤ c + 2 * δ :=
  D.integral_forms_long hy hn hδ hc

/-- Rubinstein §15: nonvanishing away from the principal-character pole,
and a nonzero residue at the pole. -/
theorem dirichletOutline (q : ℕ) [NeZero q] :
    (∀ (χ : DirichletCharacter ℂ q) (s : ℂ),
      1 / 2 < s.re → (χ ≠ 1 ∨ s ≠ 1) → DirichletCharacter.LFunction χ s ≠ 0) ∧
    ∃ residue : ℂ, residue ≠ 0 ∧
      Tendsto (fun s : ℂ => (s - 1) * DirichletCharacter.LFunctionTrivChar q s)
        (𝓝[≠] 1) (𝓝 residue) := by
  refine ⟨LFunction_ne_zero_of_half_lt_re q, DirichletCharacter.LFunctionTrivChar₁ q 1,
    DirichletCharacter.LFunctionTrivChar₁_apply_one_ne_zero q, ?_⟩
  simpa only [DirichletCharacter.LFunctionTrivChar₁, Function.update_self] using
    (DirichletCharacter.LFunctionTrivChar_residue_one (N := q))

end RHOutline

#print axioms RHOutline.ordinaryRH
#print axioms RHOutline.centeredRemainder
#print axioms RHOutline.fixedModulusError
#print axioms RHOutline.primesSplit
#print axioms RHOutline.oneSided
#print axioms RHOutline.mainInequality
#print axioms RHOutline.twoScales
#print axioms RHOutline.divideMain
#print axioms RHOutline.enoughForms
#print axioms RHOutline.shortForms
#print axioms RHOutline.integralFormsLong
#print axioms RHOutline.dirichletOutline
