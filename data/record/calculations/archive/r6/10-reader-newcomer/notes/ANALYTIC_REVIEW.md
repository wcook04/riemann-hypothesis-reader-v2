# Newcomer review: the analytic branch and the final exponent

## Verdict

The analytic sections contain substantially more of the needed mathematics than the first-reading route reveals. I checked the main definitions, the residue sign, the order of choices, the fixed-modulus estimate, the density detector, and the integer-to-real step. I did not find a new mathematical error in these arguments. The serious newcomer problem is the order in which the reader encounters their purposes and prerequisites. Most of the standard objections are already answered somewhere in the packet, often in a question rather than in the route.

There is one concrete false guide statement: the glossary says that the introduction reverses the roles of the two small exponents. The current edition uses the requested allowance $\eta$ and the construction choice $\varepsilon=\min(\eta/7,1/200)$ consistently. The returned entry corrects this. There is also a missing formal-comparison explanation in route stops 22 and 23: the general-modulus identification of the formal centring with the displayed $c_d$ is supplied by the written Euler-factor calculation. This is already a proof in the edition, and should not be reported as a new mathematical gap.

The component supplies nine critiques, five general editorial lessons, three revised base notes, a revision of the existing theta-fold question, three glossary rows, three primers, seven section aids, two quoted edition edits, one guide-correction finding, and two source comparisons. It preserves 39 checked base notes. The original analytic material should not be rewritten wholesale.

## 1. Put the analytic purpose before the CM construction

The current route begins with the smoothed sum, its residues and Landau, then moves directly to the Frobenius partner and the local theta normal form. The choice theorem and the criterion appear at stops 27 and 28. Chebyshev's elementary comparison and the ramp have no dedicated stop. A number-theory student can recognise the analytic facts but still cannot tell why the next twenty stops are needed.

The route should state the target bound and the conditional criterion before entering the arithmetic construction. A useful first-reading order is: target; sum and exact centring; the one-prime criterion; selection of the common twisting prime and order of choices; the Landau residue argument; the integer size-versus-divisibility comparison and its ramp; then the determinant construction. The parent return owns the complete route, so this component supplies no route rows.

The sentence that repairs the first interruption is:

> The arithmetic task is to prove $R_d(y)\le y^{-1/2+\eta}$ for every admissible $d$; a proposed zero then selects one such $d$ whose twists have no zero in the required box.

This preserves the quantifiers. A candidate fixes $\beta$ and $H$, the density theorem selects $d$, and only then is that prime's own eventual threshold used. Uniformity of the threshold in $d$ is unnecessary. The current edition already explains this in Section 3 and again in Section 15. The return changes its prominence.

The second interruption needs the elementary identity

$$
(a/n-w)_+=a(1/n-1/x)_+,\qquad x=a/w.
$$

The quoted addition to the opening of Section 2 explains that the smoothing was chosen to reproduce this divisibility gain. The source is the current Section 5; no new arithmetic estimate is asserted. The detailed two-prime denominator example in Section 5 is best read after the Gram determinant has acquired a meaning.

## 2. Define the positive transform in its own note

The current criterion note begins with an unexplained $F$. It contains the right residue argument, but requires the reader to recover the construction from the edition. The replacement starts with the assumed inequality and the tail transform

$$
F(s)=\int_Y^\infty(y^{\beta-1}-R(y))y^{-s}\,dy
=\frac1{s-\beta}-\Phi_d(s)+E_Y(s).
$$

Now the sign comparison is local: a genuine simple pole of $F$ at its real convergence boundary has positive residue, so $\Phi_d$ would have negative residue there; the absence of real twisted zeros makes the latter nonnegative. After convergence reaches $\operatorname{Re}s>\beta$, the candidate's residue forces its untwisted multiplicity sum to vanish.

The exact source is Montgomery and Vaughan, *Multiplicative Number Theory I*, Lemma 15.1, p. 463. The author-hosted chapter was read during this review. It assumes bounded Riemann integrability on compact intervals and eventual nonnegativity. These hypotheses cover the actual prime-sum deficit. The edition proves its broader measurable Laplace formulation directly. No extra hypothesis is required for this application. [Source](https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/19.0_pp_463_485_Oscillations_of_error_terms.pdf)

## 3. The theta fold can be written without assuming theta expertise

The most useful additional derivation is a change of normalisation between the classical theta transformation and the detector. In Montgomery and Vaughan, Theorem 10.6 and (10.16)–(10.17), pp. 331–332, for a primitive nonprincipal character $\chi$ of conductor $q$ and parity $j$,

$$
\vartheta_j(z,\chi)=\sum_{n\in\mathbb Z}n^j\chi(n)e^{-\pi n^2z/q},
\qquad
\vartheta_j(z,\chi)=\epsilon(\chi)z^{-j-1/2}
\vartheta_j(1/z,\bar\chi),
\quad |\epsilon(\chi)|=1.
$$

The detector's sum is

$$
\theta_\chi(u)=\frac12u^{j+1/2}\vartheta_j(qu^2,\chi).
$$

The factor $1/2$ is valid because the parity makes the contributions of $n$ and $-n$ equal, and the zero term vanishes. Substituting $z=qu^2$ into the transformation gives

$$
\theta_\chi(u)=\epsilon(\chi)\theta_{\bar\chi}(1/(qu)).
$$

All powers of $q$ and $u$ have cancelled. The map $u\mapsto1/(qu)$ fixes $q^{-1/2}$ and preserves $du/u$ after reversing the limits. As the Gaussian weights are real, $|\theta_{\bar\chi}|=|\theta_\chi|$. It follows that

$$
\int_0^\infty|\theta_\chi(u)|\frac{du}{u}
=2\int_{q^{-1/2}}^\infty|\theta_\chi(u)|\frac{du}{u}.
$$

The conductor condition $q\le T^2$ now makes the right tail a subset of $[1/T,\infty)$. On the critical line the Mellin weight $u^{s-1/2}$ has modulus one. This explains the factor $2$, the fold point and the detector cutoff in one calculation. [Classical source](https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/14.0_pp_326_357_Analytic_properties_of_the_zeta_function_and_L-functions.pdf)

The pinned Lean contains the absolute-value symmetry at `grh/src/Lib/Analytic/DirichletTheta.lean:399–416` and the integral fold at `491–518`. I read these source spans. In particular the fold and its involution are already in the formal source comments; the reader needs the mathematical explanation at the point of use. The returned question revises the existing `complex-theta-fold` question instead of adding a near-duplicate.

The computation in `calculations/analytic_checks.py` compares both sides for the real primitive characters modulo 4 and 5 and the complex quartic character modulo 5, at three values of $u$ each. All nine 80-digit checks agree with residual below $10^{-70}$. These finite Gaussian sums check the new normalisation numerically. The general identity follows from the cited transformation and the displayed substitution; the numerical checks are not interval certificates or a replacement proof.

## 4. Explain why the reciprocal occurs

The detector introduces $\Psi=\Gamma_jLM-\Gamma_j^2$ without first explaining why that expression is natural. The missing step is short. The full Mellin transform of the Möbius-weighted theta series is $\Gamma_j/L$ on the absolutely convergent half-plane. The truncated integral $M$ approximates it on $\operatorname{Re}s=2$. Thus $\Psi$ measures the error in multiplying $\Gamma_jL$ by its approximation to the reciprocal factor. At a zero of $L$, the same expression is $-\Gamma_j^2$.

The edition already estimates both boundary lines correctly. The returned three-sentence quoted insertion, the base note and the new detector primer explain the design before those estimates. The exact pinned source is `grh/src/Lib/Analytic/QuadraticTwist.lean:206–268`; it defines the same auxiliary function and records the same boundary estimates. The formal exported interpolation keeps the weaker exponent $-2\delta$, while the edition retains $-2\delta-24\delta^2$. The returned note does not call those two exponents identical.

At $\beta=3/4$, the exact rational check gives $\delta=1/36$, right-boundary weight $1/6$, full interpolation exponent $-2/27$, exported weaker exponent $-1/18$, and bad-prime exponent $71/72$ in $X$. These are checks of the displayed algebra, with no new density claim.

For the primary literature context, I also checked Bennett, Martin, O'Bryant and Rechnitzer's author-hosted Theorem 1.2 and arXiv abstract. Their fixed-modulus prime-count bound supports the supply inequality used in the packet's optional explicit-prime refinement. It supplies no certification that the particular prime 9239 works for every twist. The component does not reopen the existing bound $10^{288}$ or claim to improve it. [Source](https://arxiv.org/abs/1802.00085)

## 5. Keep one cutoff argument in the first-reading route

The edition's main proof uses the ceiling $N=\lceil y\rceil$. Nonnegative weights make $S_d$ increasing, hence

$$
R(y)\le R(N)+\frac{\log(N/y)}{\varphi(Q)}
\le R(N)+\frac1{\varphi(Q)y}.
$$

The original paper's floor comparison and the pinned formal floor comparison remain correct. With $C=64\varphi(Q)+3$, their coefficients are respectively $2C+12$ and $2C+26$, while the adapted ceiling coefficient is $C+1/\varphi(Q)$. All three are absorbed into the reserved positive exponent. The replacement base note labels the three versions, and the revised section aid directs a first reader to the adapted ceiling argument. The formal source was inspected at `grh/src/New/Reduction/OneSidedBound.lean:200–235`.

The fixed-character estimate has a separate job. After $Q,d,\varepsilon,B$ have been fixed, choosing $x_1=\lfloor e^{x^{\varepsilon/6}}\rfloor$ converts the inverse-logarithm bound at $x_1$ into a power bound in $x$. It is not a uniform statement in the growing cyclotomic modulus. The new short cutoff primer makes that distinction without adding another numerical example; the existing questions already contain suitable examples.

## Scope and reproducibility

The relevant existing round-5 reports were inspected through the supplied `ROUND-5-RETURNS.zip`, including the analytic return, the twist/Chebyshev return, and the main-term-and-lifts return. Their resolved boundary argument, exact centring, explicit-prime distinction and interpolation variants were treated as established packet content rather than rediscovered defects.

This review reads pinned source declarations and selected proofs. It does not claim a fresh Lean elaboration, a kernel audit of the project, an independent proof of RH, or a new certificate for an explicit good prime. Its formal status changes concern the explanation of already recorded paper-to-Lean differences.

The component was placed over `RETURN_TEMPLATE.json` and passed the supplied `tools/check_return.py` with `0 problems`. The quote assertions also require both proposed TeX edits to occur exactly once in the pinned master. Exact rational checks and finite numerical normalisation checks have saved output. The parent return should copy `analytic_checks.py`, `analytic_checks.command.txt` and `analytic_checks.output.json` to `calculations/`, and this report to `notes/ANALYTIC_REVIEW.md`.
