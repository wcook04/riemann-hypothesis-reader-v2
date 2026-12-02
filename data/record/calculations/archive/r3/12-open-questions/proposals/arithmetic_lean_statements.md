# Proposed Lean statements for OQ17 and OQ18

These declarations are **uncompiled proposals** at revision `72fead102f663d5c7a407964a13dc0cf9d977207`. The mathematical proofs are in `notes/arithmetic.md`. The workspace contains the pinned source but no Lean executable, Lake executable or compiled dependency cache. No new theorem below is represented as a kernel-checked result. Existing source statements are identified separately from the proposed names.

## 1. Unit derivatives of theta

The following statements use the conventions and imports of `grh/src/New/Derivatives/FormalGroup/Exponent.lean`. The norm formulation avoids introducing a new valuation convention. The Taylor coefficient multiplied by the factorial is the image of the derivative under the chosen embedding.

```lean
namespace New

theorem CMLattice.norm_factorial_mul_coeff_theta_succ
    {p d : ℕ} [Fact p.Prime] [PrimeSevenModEight d]
    (C : CMLattice d) [PadicPlace p]
    (hp : chiK d p = -1) :
    ‖((p + 1).factorial : ℂ_[p]) *
      PowerSeries.coeff (p + 1) (taylorVia ιₚ C.θ)‖ = 1

theorem CMLattice.norm_factorial_mul_coeff_theta_mul_succ
    {p d : ℕ} [Fact p.Prime] [PrimeSevenModEight d]
    (C : CMLattice d) [PadicPlace p]
    (hp : chiK d p = -1) {m : ℕ} (hm0 : 0 < m) (hmp : m < p) :
    ‖((m * (p + 1)).factorial : ℂ_[p]) *
      PowerSeries.coeff (m * (p + 1)) (taylorVia ιₚ C.θ)‖ = 1

end New
```

These are statement proposals, so no placeholder proof is supplied. The second statement implies the first with $m=1$. Since $d\equiv7\pmod8$ makes $2$ split, an inert prime satisfies $p>2$, and hence $v_p(c)=1/(p-1)-1<0$. Its proof needs the exact sparse exponent from lines 191–197, rather than only a congruence describing an arbitrary exponent modulo $p$.

### Existing dependencies

| Purpose | Pinned source |
| --- | --- |
| Exact support in the degrees congruent to $p+1$ modulo $p^2-1$ | `New.CMLattice.negLogThetaPart` and `New.CMLattice.exponentSeries`, `Exponent.lean:191–197` |
| Integral prefactor $W$ and exact factorisation | `New.CMLattice.exists_rescale_theta_eq_mul_expSubst`, `Exponent.lean:240–252` |
| Vanishing below $p+1$ | `New.CMLattice.coeff_exponentSeries_eq_zero_of_lt`, `Exponent.lean:392–400` |
| Unit coefficient at $p+1$ | `New.CMLattice.norm_coeff_exponentSeries_eq_one`, `Exponent.lean:566–588` |
| Existence of the exact scale | The invocation of `New.CMLattice.exists_scaled_formalParam` in `Exponent.lean:711–714` |
| Inert scale $v_p(\varpi)=1/(p^2-1)$ | `grh/src/Lib/CM/FormalGroup/PrimeNotation.lean:108–111` |
| Constant term $\theta(0)=1$ | `New.CMLattice.theta_zero`, `grh/src/Lib/CM/Sigma/ThetaSections.lean:82` |
| Derivatives and Taylor coefficients | `New.taylorAtZero` and `New.taylorVia`, `grh/src/Lib/CM/Sigma/Basic.lean:668–675` |

### Additional formal work

1. Extract the coefficient identity below degree $p(p+1)$ from the exact support definition and the exponential substitution.
2. Prove that among its summands the $j=m$ term has strictly largest norm; apply the nonarchimedean equality for a sum with a unique largest term.
3. Establish $v_p((m(p+1))!)=m$ for $1\le m<p$, using $mp\le m(p+1)<(m+1)p$ and $m(p+1)<p^2$.
4. Convert the resulting norm of the scaled Taylor coefficient to the displayed norm.

For $m=1$, only the vanishing below $p+1$ is needed. For the larger family the exact support statement is essential. The mathematical coefficient identity is

$$[z^{m(p+1)}]\theta(\varpi z)=\sum_{j=0}^m W_{(m-j)(p+1)}\frac{(c\xi)^j}{j!},\qquad c=\frac{\varpi^{p+1}}p,$$

where $W_0=1$ and $\xi$ is a unit. The final summand is uniquely of smallest valuation, since $m<p$, every $j!$ is a unit and $v_p(c)<0$.

## 2. The even exponent in the Frobenius congruence

Insert the following candidate immediately after the existing odd-case lemma in `grh/src/New/Derivatives/Field/PrimeDecomposition.lean`, retaining that file's namespace, variables, notation and imports. The proof follows the existing odd-case proof at lines 755–774. It selects the identity and the sign $1$ in the general criterion at lines 495–526.

```lean
lemma natCast_dvd_pow_sub_galOfPlaceInt_of_even
    (hp_inert : chiK P.d p = -1) {n : ℕ} (hn : Even n)
    (y : 𝓞 (P.E s)) :
    (p : 𝓞 (P.E s)) ∣
      y ^ p ^ n - galOfPlaceInt (P.placeOfInt s ((p : ℤ) ^ n)) y := by
  obtain ⟨w, hp_mem⟩ : ∃ w : FinPlace (P.E s),
      (p : 𝓞 (P.E s)) ∈ w.asIdeal :=
    FinPlace.exists_natCast_mem (P.E s) p
  let Q : Type := 𝓞 (P.E s) ⧸ Ideal.span {(p : 𝓞 (P.E s))}
  have : CharP Q p :=
    CharP.quotient _ p (coe_subset_nonunits w.isPrime.ne_top hp_mem)
  let π : 𝓞 (P.E s) →+* Q := Ideal.Quotient.mk _
  have hp_not_dvd_q₁ : ¬p ∣ P.q₁ s :=
    fun h_dvd ↦ not_dvd_q₁_mul_d_of_inert hp_inert (h_dvd.mul_right P.d)
  have h_sign : (chiK P.d p : Q) ^ n * (1 : ℤ) = 1 := by
    simp [hp_inert, hn.neg_one_pow]
  have h_frob :
      π (galOfPlaceInt (P.placeOfInt s ((p : ℤ) ^ n)) y) = π y ^ p ^ n :=
    (forall_map_galOfPlaceInt_eq_pow_iff hp_not_dvd_q₁ π n
      isIdOrConjWithSign_refl).2
        ⟨by simp, by rw [h_sign, one_mul]⟩ y
  rw [← map_pow] at h_frob
  exact Ideal.mem_span_singleton.1 (Ideal.Quotient.eq.1 h_frob.symm)
```

This candidate has been source-audited but has not been elaborated. The displayed casts and simplifications may need adjustment when compiled. Its mathematical premise is already present in the general characteristic-$p$ equivalence. The existing generation statement `New.Parameters.adjoin_betaKInE_zetaInt_eq_top` at line 232 justifies comparison on the cyclotomic and quadratic generators.

## 3. Passing a Frobenius congruence to a localisation

The following generic statement avoids treating divisibility in the ambient number field, where every nonzero rational integer is a unit. Here the target is the localisation itself.

```lean
theorem dvd_pow_sub_map_of_isLocalization
    {A R : Type*} [CommRing A] [CommRing R]
    (S : Submonoid A) [Algebra A R] [IsLocalization S R]
    (p q : ℕ) (F : A →+* A) (F' : R →+* R)
    (hcompat : F'.comp (algebraMap A R) =
      (algebraMap A R).comp F)
    (hA : ∀ a : A, (p : A) ∣ a ^ q - F a) :
    ∀ x : R, (p : R) ∣ x ^ q - F' x
```

No proof script is claimed. Express $x=a/s$ through the localisation surjectivity theorem. The images of $s$ and $F(s)$ are units, the latter because it is the image of the former under $F'$. In the numerator use

$$a^qF(s)-F(a)s^q=(a^q-F(a))F(s)+F(a)(F(s)-s^q).$$

Both summands are divisible by $p$ by the hypothesis on $A$. Division by the unit denominator $s^qF(s)$ preserves divisibility in $R$. The remaining Lean work is to choose and compile the pinned localisation API, transport the two unit statements, and package this identity as a divisibility witness. No additional number-theoretic premise is needed.

For the paper one can give an even more explicit witness. Write $\alpha=y/s$ with $y\in\mathcal O_E$, $s\in\mathbb Z$ and $p\nmid s$, and put $q=p^h$. If $y^q-F^h(y)=pu$ and $1-s^{q-1}=pv$, then

$$\alpha^q-F^h(\alpha)=p\frac{u+vF^h(y)}{s^q}\in pR_p.$$

The numerator is integral and $s$ is inverted in $R_p$. This supplies one element of $R_p$ witnessing all embedded coordinate congruences.
