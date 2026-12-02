# Analytic foundations: Steps 1–3

## Verdict

The adapted proofs of Landau's lemma, the centring formula, the meromorphic continuation and the fixed-twist nonvanishing criterion are sound. The real-axis sign argument and the candidate-zero argument use different facts, and the text now keeps them separate. The upper bound is invoked after the twisting prime has been fixed. No uniform threshold in that prime is required.

The two proposed replacements strengthen the exposition rather than repair a failed proof. The first records absolute convergence of the original Mellin integral in the half-plane obtained by Landau's argument. The second states the weaker real-axis multiplicity condition that the fixed-twist argument actually uses. The one margin-note repair retains the exclusion of the principal pole at the point $1$ in the packaged formal criterion. A new elementary model explains why the conclusion is strict to the right of the left edge of the box.

This is a source-level mathematical review at the packet's pinned revision. No Lean compilation or kernel replay was performed.

## 1. The positive-transform argument

The hypothesis of Landau's lemma is sufficient. Local boundedness makes the density locally integrable. Convergence at one real point implies absolute convergence to its right. For a compact subset of that open half-plane, an exponential margin absorbs every polynomial factor introduced by differentiation. These facts justify holomorphy and the derivative formula used in the Taylor argument.

If an analytic continuation exists on a disc of radius $r$ about the finite real abscissa $\sigma_c$, the disc centred at $a=\sigma_c+r/4$ of radius $3r/4$ stays inside the continuation disc. Thus its Taylor series converges at $a-r/2<\sigma_c$. The terms there are nonnegative, and Tonelli turns the Taylor sum into the integral at that point. This contradicts the definition of the abscissa. A finite initial interval changes the transform by an entire function.

For the ordinary prime-counting error, the transform is

$$
\frac{C}{s-\theta}+\frac{\zeta'(s)}{s\zeta(s)}+\frac1{s-1}.
$$

The two apparent poles at $1$ cancel. On the real interval $(0,1)$ the paired alternating series proves that $\zeta$ has no zero. Landau therefore excludes a real convergence boundary to the right of $\theta$. A zero at $\rho$ in that open half-plane would give a nonzero residue $m_\rho/\rho$, contrary to analyticity. Reversing the prime-counting error gives the lower-bound version. The argument proves arbitrarily large excursions of both signs at every exponent strictly below the real part of a proposed zero; it does not need an isolated term of an explicit formula.

**Evidence.** Adapted TeX 334–438; original TeX 181–211. The formal positive-measure Taylor argument is [the positive-measure Taylor lemma](#lean:New.mem_integrableExpSet_of_summable_taylor); the boundary-extension lemma is in the same file, lines 160–176. Montgomery and Vaughan's [author-hosted Chapter 15](https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/19.0_pp_463_485_Oscillations_of_error_terms.pdf), Lemma 15.1, printed p. 463, gives the Mellin version. Its local Riemann-integrability hypothesis is stronger than the measurable hypothesis in the adapted statement; the proof above supplies the extension. Theorem 15.2 and its proof, printed p. 464, support the two-sign inference for $\psi(x)-x$.

## 2. Centring and the exact transform

The congruences on $d$ give $\chi_d(p)=1$ for every prime dividing $Q$. Every twist $\psi\chi_d$ is nonprincipal: the Chinese remainder theorem supplies one integer equal to $1$ modulo $Q$ and a quadratic nonresidue modulo $d$. At that integer every twist takes value $-1$.

For each fixed nonprincipal character $\xi$, the estimate

$$
T_\xi(t)=O_\xi\bigl(t\exp(-c_\xi\sqrt{\log t})\bigr)
$$

is strong enough to make $T_\xi(t)/t^2$ absolutely integrable. The substitution $u=\sqrt{\log t}$ reduces the comparison integral to $2\int u e^{-c_\xi u}\,du$. Dominated convergence then identifies the limiting smoothed sum with $-L'/L(1,\xi)$. Every modulus and character is fixed at this stage.

The principal contribution has constant

$$
-\gamma-1-\sum_{p\mid Q}\frac{\log p}{p-1}.
$$

The same finite Euler-factor sum occurs in its quadratic twist and cancels on subtraction. This gives the displayed $c_d$, including the smoothing term $-1$. Conjugate characters make the resulting constant real. The ramified contribution is also present in the original coefficients: the progression selects the powers $d^{2k}$, and their limiting contribution is $\log d/(d^2-1)$.

For $\operatorname{Re}s>1$, absolute convergence justifies integrating each ramp. Its transform is $n^{-s}/(s(s-1))$. Consequently

$$
\Phi_d(s)=\frac{A_d(s)}{s(s-1)}
-\frac1{\varphi(Q)(s-1)^2}-\frac{c_d}{s-1}
=\frac{G_Q(s)/s-G_Q(1)}{s-1}.
$$

Here $G_Q=A_d-s/(\varphi(Q)(s-1))$ and $G_Q(1)=c_d$. The removable value at $1$ is $G_Q'(1)-G_Q(1)$. No additional factor of $\varphi(Q)$ enters the change of variables from Mellin to shifted Laplace transform.

**Evidence.** Adapted TeX 442–568 and 595–626; original TeX 214–287 and 313–321. [`PrimeError.lean`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/Zeros/PrimeError.lean), lines 52–66, 260–289, 291–354 and 383–441. The formal transform identity begins in $\operatorname{Re}s>2$; the paper proves the identity on $\operatorname{Re}s>1$. Equality on the common domain fixes the same continuation. The [fixed-character PNT in Elkies' notes](https://people.math.harvard.edu/~elkies/M259.06/pnt_q.pdf), printed p. 3, equation (5), verifies the analytic input and its character-dependent constants. The calculation file checks the arithmetic examples, the ramified geometric sum and the algebraic cancellation at $1$.

## 3. The noncircularity proof

At a zero of multiplicity $m$, the logarithmic derivative has principal part $m/(s-z)$. Thus multiplicity changes the residue and leaves the pole simple. Subtraction of the two character families gives the residue

$$
\frac{N(z)-N_d(z)}{\varphi(Q)z(1-z)}.
$$

The finite initial interval in the deficit transform contributes the entire correction

$$
E_Y(s)=\frac{Y^{\beta-s}-1}{s-\beta}
+\int_1^Y R(y)y^{-s}\,dy.
$$

The first quotient has removable value $-\log Y$ at $\beta$. The shift by $y=e^v$ produces the nonnegative density $e^{\beta v}-e^vR(e^v)$ on $v\ge\log Y$.

Suppose its convergence abscissa is greater than $\beta$. It is at most $1$, because the integral converges for real $s>1$. Landau gives a singularity at that real point. Meromorphic continuation makes the singularity a simple pole, and positivity makes its residue strictly positive. The residue of $\Phi_d$ there would therefore be negative. On $(\beta,1)$, twist nonvanishing instead makes it $N(u)/(\varphi(Q)u(1-u))\ge0$. At $1$ the continuation is regular. This contradiction proves convergence to the right of $\beta$.

At a candidate $\rho\ne1$, analyticity now gives $N(\rho)=N_d(\rho)$. Twist nonvanishing at that point makes the right side zero. Since the left side is a sum of nonnegative integer orders, every untwisted function is nonzero there. There is no sign comparison of a nonreal residue.

**Evidence.** Adapted TeX 588–716. [`Criterion.lean`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/Zeros/Criterion.lean), lines 37–91, performs these steps with a universally quantified remainder hypothesis and chooses the twisting prime internally. [`Landau.lean`](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/Lib/Analytic/Landau.lean), lines 182–259, supplies the simple-pole sign argument. The fixed-$d$ paper theorem and the packaged formal theorem have different quantifiers; the latter explicitly assumes $\rho\ne1$.

## 4. Absolute convergence after the Landau step

Put $h(y)=y^{\beta-1}-R(y)\ge0$ for $y\ge Y$. The argument has proved that

$$
F(\sigma)=\int_Y^\infty h(y)y^{-\sigma}\,dy<\infty
\qquad(\sigma>\beta).
$$

Since $R=y^{\beta-1}-h$, the triangle inequality gives

$$
\int_Y^\infty |R(y)|y^{-\sigma}\,dy
\le \frac{Y^{\beta-\sigma}}{\sigma-\beta}+F(\sigma)<\infty.
$$

The bounded initial interval is harmless. The original integral defining $\Phi_d$ therefore converges absolutely throughout $\operatorname{Re}s>\beta$. Exponential domination in the logarithmic variable gives holomorphy there. This proves more than removal of the possible poles: the continued function is represented by its original Mellin integral throughout the resulting half-plane. The statement concerns a weighted integral and supplies no pointwise lower estimate for $R$.

## 5. The weaker fixed-twist hypothesis

For fixed $d$, the same proof starts from $R(y)\le C y^{\beta-1}$ eventually, with any $C\ge0$. The deficit transform contains $C/(s-\beta)$; this term has no residue at any real $u>\beta$. It is therefore enough to assume

$$
N_d(u)\le N(u)\qquad(\beta<u<1).
$$

Under that real-axis condition, the argument proves $N(z)=N_d(z)$ for every $z\ne1$ with $\operatorname{Re}z>\beta$. A point $\rho$ in that half-plane is then free of all untwisted zeros whenever $N_d(\rho)=0$. The box in the printed theorem supplies both conditions at once. The restriction $\beta>1/2$ belongs to the subsequent density theorem; the fixed-$d$ analytic argument itself works for $0<\beta<1$.

This is an added mathematical consequence of the supplied proof. It is not a declaration compiled in the supplied Lean project.

## 6. Why the left edge is excluded

Let $0<\beta<1$ and $t>0$, and consider the analytic model

$$
R_{\beta,t}(y)=y^{\beta-1}\cos(t\log y),\qquad y\ge1.
$$

It satisfies $R_{\beta,t}(y)\le y^{\beta-1}$, tends to zero and has no real transform pole to the right of $\beta$. Its Mellin transform is

$$
\Phi_{\beta,t}(s)=\frac12\left(\frac1{s-\beta-it}+\frac1{s-\beta+it}\right).
$$

The two boundary poles remain. The nonnegative deficit has a positive real pole at $\beta$, where Landau's lemma permits it. Hence the analytic argument can exclude poles only in the open half-plane $\operatorname{Re}s>\beta$. This model is not an instance of the arithmetic prime remainder.

## 7. Literature comparison

[Suzuki, *On variants of Chebyshev's conjecture*](https://link.springer.com/article/10.1007/s11139-025-01238-9), Theorem 6(1), assumes real-axis nonvanishing for the fixed character family before deriving half-plane nonvanishing from an eventual sign condition. Proposition 1 in §2.4 is the Mellin form of Landau's theorem. The supplied criterion permits untwisted real zeros because their residues have the favourable sign. The auxiliary twists supply the remaining real-axis and candidate-point conditions. These are related positivity arguments with different hypotheses and different smoothed sums.

## Coverage and validation

| Passage | Checked inference | Outcome |
| --- | --- | --- |
| Adapted TeX 347–380 | Measurability, finite abscissa, Taylor radius, Tonelli and initial interval | Valid |
| 382–438 | Deficit transform, cancellation at $1$, real-axis nonvanishing and two-sign consequence | Valid |
| 444–494 | Splitting, congruence on whole powers, inert example and ramified sum | Valid; arithmetic recomputed |
| 500–537 | Quantitative PNT, dominated convergence, nonprincipality and principal Euler factors | Valid |
| 539–561 | Integral tail, sign, centring cancellation and $G_Q(1)$ | Valid |
| 564–568 and 705–716 | Eventual threshold and order of choices | Valid |
| 575–626 | Character orthogonality, absolute interchange, continuation and residues | Valid |
| 629–643 | Heuristic explicit formula, real signs and identity class | Properly separated from the proof |
| 645–689 | Nonnegative transform, simple boundary pole and zero-order conclusion | Valid |
| 691–703 | Global multiplicity equality and obstruction model | Valid; weaker sufficient hypothesis supplied |
| Current criterion note | Formal theorem's exclusion of $\rho=1$ | Retained explicitly in the replacement |

The script `landau_criterion_calculations.py` checks the modulus factorisation and totient, primality of the two displayed primes, the order-three congruence example, the common nonprincipality witness, seven exact ramified sums, the transform normalisation, the value at the removable pole, and both rational transform models. Its output records all checks as passed.
