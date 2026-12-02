# Steps 9 and 10: mathematical and formal audit

## Result

The two-scale identity, the passage from (M) to the three-term bound for $R(x)$, and the final exponent allocation agree with the pinned statements. The square-root endgame is valid with the stated order of quantifiers. A useful simplification strengthens the exposition: **the constant $45$ follows from $h\ge0$ and the retained rank fraction. The much stronger estimate $h\ge x^4fa$ is unnecessary for it.**

Two inherited formal-comparison notes state the wrong scope of their linked declaration: the weighted ramp identity fixes one integer $n$, and the cited product formula is over $\mathbb Q$. The index note also calls both measures logarithms of squared quantities; only the covolume uses squared volume. The main text already accounts correctly for the two determinant losses.

This is source inspection at revision `72fead102f663d5c7a407964a13dc0cf9d977207`, with exact-arithmetic checks. No Lean compiler or Lake executable is available in this workspace. No new compiled formal theorem is claimed.

## A direct proof of the $45$ bound

Write $\mathcal E=faL^4$, $L=\log b$, and
\[
 I=10\log(1+2b^2)faL^3.
\]
The paper has an independent family with
\[
 (1-4/b^2)D\le n\le D,\qquad D>0,\qquad h\ge0,\qquad \delta\le DI,
\]
and the comparison
\[
 n\,m\,\mathrm{rem}\le(n-D)h+(3D+n)\mathcal E+2\delta.
\]
Set $\theta=n/D$. Dropping the nonpositive first term and dividing by $n>0$ gives
\[
 m\,\mathrm{rem}\le\left(1+\frac3\theta\right)\mathcal E+\frac{2I}{\theta}.
\]
Since
\[
 \frac{2I}{\mathcal E}
 =\frac{20\log(1+2b^2)}L
 =40+\frac{20\log(2+b^{-2})}L,
\]
this becomes
\[
 m\,\mathrm{rem}\le
 \left[1+\frac{43+20\log(2+b^{-2})/L}{\theta}\right]\mathcal E.
\]
For $L\ge45$, the inequality $e^L\ge1+L$ gives $b\ge46>20$, so $\theta\ge99/100$. Moreover $b\ge2$ gives
\[
 2+b^{-2}\le\frac94<\frac52<e,
\]
where the last strict inequality follows from the exponential series. Thus $\log(2+b^{-2})<1$ and
\[
 1+\frac{43+20\log(2+b^{-2})/L}{\theta}
 \le 1+\left(43+\frac{20}{45}\right)\frac{100}{99}
 =\frac{39991}{891}<45.
\]
Consequently
\[
 m\,\mathrm{rem}\le45faL^4\le faL^5\qquad(L\ge45).
\]
This deduction uses the same hypotheses as the sign-only comparison. It removes the need to introduce $u=D/n$, compare $h/\mathcal E$ with $L^{396}$, and prove $h\ge3\mathcal E+2I$ solely to obtain $45$.

The limiting coefficient $44$ remains visible: as $b\to\infty$, $\theta\to1$ and the coefficient tends to $1+3+40$. The explicit sufficient threshold above is chosen for a short proof, not as an optimal threshold.

**Exact check.** `calculations/retained_rank.py` verifies the fraction $39991/891$, its margin $104/891$ below $45$, the elementary rank inequalities and illustrative rational comparison ledgers. The universal proof is the algebra above. It also verifies the inherited constants $127$, $128$ and the refined integer-cutoff coefficient $1440=45\cdot2^5$.

## Formal-comparison corrections

The direct JSON replacements are in `TIE_CORRECTIONS.json`. They retain each original quote so the editor can apply them before any quote changes.

| Linked declaration | Correct scope | Evidence in pinned `grh/src` |
| --- | --- | --- |
| `New.Data.sum_aPlaces_lambdaKResidueClass_mul_posPart` | For each fixed $n$, the sum is over $\tau\in\Phi_a$, with the factor $\lambda(n)$ included. It is not a sum over all $n$. | `New/Reduction/PrimeSums.lean`, lines 114–130. |
| `New.log_product_formula` | The product formula over $\mathbb Q$, with a finite prime range above the numerator and denominator. It is not the general number-field statement. | `New/Reduction/Lattices/Heights.lean`, lines 49–69. |
| `New.Data.jetSize_mem_Icc` | The formal statement also admits order $j=0$. The displayed positive-order version is a restriction. | `New/Reduction/PrimeSums.lean`, lines 231–249. |
| `New.Data.le_mainAmount` | Its numerical inequality is correct. Any note saying it is needed for $45$ should be removed or updated after the direct proof above. | `New/Reduction/PrimeSums.lean`, lines 285–295. |

The current `CovolumeLe` comparison is faithful to the source. Its determinant is formed *after* applying $\sigma$ to the coordinates, using the fixed positive rational Gram matrix. It is not identified with $\sigma$ applied to the original Gram determinant. The latter is bounded separately using exterior Cauchy–Schwarz with $\sigma$ and $\overline{\sigma(\overline{\,\cdot\,})}$.

Evidence: `New/Reduction/Lattices/TwistedLattice.lean`, lines 262–276 (`conjCoord`, `normSqAt`, `CovolumeLe`), 280–288 (`map_inner_lift_one`), and 294–310 (`CovolumeLe.norm_map_det_gram_le`).

For the index, the matrix has unsquared determinant valuation at most $\delta_\ell$. There are two matrices, one at $\iota$ and one at $\iota\circ\mathrm{conj}$, so the pairing costs $2\delta_\ell$. Both matrices are chosen before the allowed twist. The two valuations need not agree.

Evidence: `TwistedLattice.lean`, lines 144–164 (`integralVectors`, `IndexLe`), 412–446 (the two-matrix determinant estimate), 455–463 (the global height estimate).

Suggested margin wording: “The covolume convention is the logarithm of a Gram determinant, hence of a squared volume. The index records determinant valuations of carrying matrices. One such matrix is used in each slot of the hermitian pairing, so the comparison charges twice the index budget.”

## Checks retained without change

### The two-scale identity

The paper's identity
\[
 \mathrm{rem}=a\{B_0[R(x)-R(x_1)]+A_0R_1(x_1)\}
\]
is the pinned `New.Data.totalRemainder_eq` (`PrimeSums.lean`, lines 175–182). The average in $s_{\mathrm{main}}$ is over all $f$ places, while the remainder sums only over $\Phi_a$. The residue count is `card_filter_mem_bPlaces`, lines 101–108; the weighted one-integer version and the sum over $n$ follow in lines 114–148. Both constant cancellations in the paper are correct.

The infinite paper definition of $s_{\mathrm{fin}}(y,\tau)$ agrees with the formal finite sum on the used range $0<y\le a$: weights are at least $a/x_1$, so every $n\ge x_1$ contributes zero. Prime powers excluded by $(n,q)=1$ have zero character weight. These are range comparisons, not a global identity of functions for every $y>0$.

### Positivity of the main amount

The bounds $s_{\mathrm{fin}}(j,\tau)\le jL$ and $s_\infty(j)\ge20jL$ imply a local margin $19jL$, so the paper's direct proof of $h\ge0$ is sound. The formal derived sign is weaker in presentation: `mainAmount_nonneg` follows from `le_mainAmount`, while the underlying charge bounds are already available.

### Choosing one family

`New.star_inequality`, `New/Reduction/MainInequality.lean`, lines 91–129, chooses a basis among translated images of the same short integral source forms. It does not form arbitrary linear combinations and then reuse the length bound. Thus Theorems A, B and C apply to one family, and the paper's explanation is accurate.

The paper's $127$ calculation retains $n\mathcal E$ until division. The formal proof replaces $n(h+\mathcal E)$ by $D(h+\mathcal E)$ in lines 130–141, then uses $D\le2n$ in lines 143–156. Its $128$ allowance and the paper's $127$ allowance reach the same stated (M). The new $45$ deduction is a written refinement of the same inputs; no exact pinned counterpart was found.

### The factor of $m$

The gain identity and its rearrangement agree term by term with `New.Data.two_mul_sum_gain_mul_log` and `New.Data.mainAmount_sub_add_two_mul_sum_gain`, `New/UpperBound/Size/ArchimedeanSize.lean`, lines 146–183. The sum includes all nonsplit primes below $x_1$, including the ramified prime when in range. Its factor $2$ converts valuation gain to logarithmic squared size.

### Quantifiers and endgame

`New.eventually_exists_data`, `New/Reduction/Data/Existence.lean`, lines 898–923, chooses data at every sufficiently large integer $x$, with the least dyadic $m\ge\sqrt x$, the prescribed floor $x_1$, and the least appropriate multiple $b$. The dyadic choice does not restrict the cutoffs to a subsequence.

`New.Data.primeRemainder_le`, `New/Reduction/OneSidedBound.lean`, lines 33–67, has exactly the paper's three terms. The multiplier of $|R_1(x_1)|$ is one power of $L$, and the main term is $\varphi(Q)L^6/m$. The factor $a$ cancels before this step and the growing count $f$ reduces through $f=A_0\varphi(Q)$.

The order $\eta$, then $\varepsilon=\min(\eta/7,1/200)$, then an integer $B\ge24/\varepsilon$, then the thresholds is correct. The bound $\log x_1\ge x^{\varepsilon/12}$ yields tails at most $x^{-2}$. The integer bound has coefficient $64\varphi(Q)+3$ and exponent $-1/2+6\varepsilon$. The fixed coefficient is absorbed by the seventh $\varepsilon$.

The ceiling interpolation is a sound written improvement. It uses monotonicity of $S_d$ and only the centring difference:
\[
 R(y)\le R(\lceil y\rceil)+\frac{1}{\varphi(Q)y}.
\]
For the negative exponent $t=-1/2+6\varepsilon$, this yields coefficient $C+1/\varphi(Q)$. The formal proof instead uses the floor and its variation estimate $26/y$, with coefficient $2C+26$ (`OneSidedBound.lean`, lines 159–179 and 200–235). The text states this distinction correctly.

## Proposed whole-section revision

`edition/sec-sqrt.tex` contains three limited edits:

1. The first paragraph states the input (M) and the two-scale identity, the output one-sided theorem, and its consumer, the criterion.
2. The refined $45$ paragraph explicitly credits the retained rank and $h\ge0$.
3. The main theorem's proof ends after the ceiling interpolation. The independent floor derivation and formal comparison become the following paragraph, preserving their formulas, citation, and status marker. This lets a first reader finish the proof before reading an alternative route.

All labels, citations and existing status markers in this section are preserved. No theorem statement has changed in the proposed section. Any replacement of the optional $45$ paragraph in Section 9 should be recorded as an added justification or a removal of an unnecessary dependency, not as a newly compiled formal statement.
