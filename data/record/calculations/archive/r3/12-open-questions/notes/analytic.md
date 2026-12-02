# Analytic questions: OQ01–OQ11

This report distinguishes the paper, the pinned Lean development, calculations run for this return, and deductions from the supplied literature. The Lean source revision is `72fead102f663d5c7a407964a13dc0cf9d977207`; its Mathlib dependency is `56a005855ea17e0b0958f73ec801ae140b0a1679`. No new Lean statement in this report was compiled. The fixed modulus is $Q=18480$, with $\varphi(Q)=3840$.

## OQ09–OQ10: fixed complex twists and power heights

### What the published theorem states

Heath-Brown's Theorem 3 is stated for **real primitive characters**, not for arbitrary fixed complex twists. Its bound is

$$\sum_{\chi\in S(X)}N(\sigma,H,\chi)
\ll_\varepsilon (XH)^\varepsilon
 X^{3(1-\sigma)/(2-\sigma)}H^{(3-2\sigma)/(2-\sigma)}.$$

Here $S(X)$ denotes the real primitive characters of conductor at most $X$. Theorem 3 alone therefore does not justify applying this estimate to $\psi\chi_d$ when $\psi$ is complex. The following adaptation supplies that justification for fixed $Q$. It is a deduction from the published proof, not an assertion that Heath-Brown printed the twisted statement or that the pinned Lean source formalises it.

**Source:** D. R. Heath-Brown, *A mean value estimate for real character sums*, Acta Arith. 72 (1995), 235–275, Theorem 3, p. 240; Corollaries 1–3, pp. 237–238; §§10–11, pp. 267–274. [Publisher record and PDF](https://www.impan.pl/en/publishing-house/journals-and-series/acta-arithmetica/all/72/3/108575/a-mean-value-estimate-for-real-character-sums), DOI `10.4064/aa-72-3-235-275`. The supplied publisher PDF was read, including the complete proofs in §§10–11.

### 1. Primitive representatives and the large sieve

Take the primitive character $\psi$ inducing a character modulo $Q$, and write $m\mid Q$ for its conductor. Restrict the real primitive family $\chi$ to conductors greater than $1$ and coprime to $Q$. Discarding conductor $1$ removes the principal exceptional term in the contour identity and loses none of the eligible primes. Every resulting product is nonprincipal. Then $\psi\chi$ is primitive of conductor $m\,\operatorname{cond}(\chi)$. The eligible primes $d\equiv9239\pmod Q$ form a subfamily, with $\chi=\chi_d$.

Heath-Brown's Corollary 1 permits arbitrary **complex** coefficients, but requires squarefree support. Replacing $a_n$ by $a_n\psi(n)$ gives

$$\sum_{\chi\in S(X)}\left|\sum_{n\le N}\mu(n)^2a_n\psi(n)\chi(n)\right|^2
\ll_\varepsilon (XN)^\varepsilon(X+N)\sum_{n\le N}\mu(n)^2|a_n|^2.$$

The restriction on conductors only decreases this nonnegative sum. For general Dirichlet polynomials the proof uses Corollary 3, obtained from Corollaries 1–2 by grouping square parts. Its coefficient bound also remains valid after multiplication by $\psi(n)$, since $|\psi(n)|\le1$. Thus one must use Corollary 3 as well as Corollary 1 when applying the result to the coefficients of $L(s,\psi\chi)^2$.

### 2. The fourth moment closes under conjugation

Let $\mathcal P$ be a fixed finite set of primitive characters of conductor dividing $Q$, closed under complex conjugation. It can be the pair $\{\psi,\overline\psi\}$, or the whole inducing family. Define the dyadic fourth moment

$$S_{\mathcal P}(X,s)=\sum_{\psi\in\mathcal P}
 \sum_{\substack{\chi\in S(2X)\setminus S(X)\\(\operatorname{cond}(\chi),Q)=1}}
 |L(s,\psi\chi)|^4.$$

In Heath-Brown's equation (26), p. 268, the smoothed series for the square of the $L$-function now has coefficients $d(n)\psi(n)\chi(n)$. Corollary 3 bounds this series with the same exponents. The functional equation replaces $\psi\chi$ by $\overline\psi\chi$. Closure of $\mathcal P$ under conjugation is the required extra step: it makes the dual fourth moment a summand of the same family. The conductor factor differs from Heath-Brown's by the fixed factor $m$, absorbed in the constant depending on $Q$.

Consequently equation (27), pp. 268–269, and its bootstrap for the infimum exponent $\nu(\sigma)$ go through unchanged. One obtains, for $1/2\le\sigma\le1$ and $T=1+|t|$,

$$S_{\mathcal P}(X,\sigma+it)
\ll_{Q,\sigma,\varepsilon}(XT)^\varepsilon
\bigl\{X+(XT)^{2-2\sigma}\bigr\}.$$

For $\sigma>1/2$, take the shifted contour at $\alpha=1-\sigma$ and the smoothing length $U=(XT)^{1+v}$, exactly as after (27). This yields
$\nu(\sigma)\le\max(v,\nu(\sigma)-(4\sigma-2)v)$, hence $\nu(\sigma)\le0$ by taking $v\downarrow0$. At $\sigma=1/2$, use $\alpha=1/2-\varepsilon$ and the already proved bound at $1/2+\varepsilon$. A polynomial initial fourth-moment bound ensures that the infimum exponent is finite. Only the upper bound in Theorem 2 transfers here; its separate asymptotic formula is not being claimed.

### 3. The detector follows the zero's height

Rename Heath-Brown's conductor parameter as $X$, his height as $H\ge2$, and his mollifier length as $U$. Use

$$M_U(s,\psi\chi)=\sum_{n\le U}\mu(n)\psi(n)\chi(n)n^{-s}.$$

Its product with $L(s,\psi\chi)$ has coefficients
$a_n(U)\psi(n)\chi(n)$, where $a_n(U)=\sum_{r\mid n,\,r\le U}\mu(r)$ and $|a_n(U)|\le d(n)$. For each square in Heath-Brown's (34), p. 272, choose at most one zero from each character that has a zero in that square. The same two cases of the detector then apply. The first case uses the fourth moment above and the second moment of $M_U$; the second uses the large sieve for $a_n(U)\psi(n)$. Equations (37)–(38), pp. 273–274, therefore give

$$N_{\rm square}\ll_{Q,\beta,\varepsilon}(XHY)^\varepsilon
\left\{Y^{(2-4\beta)/3}(XH)^{1/3}(X+U)^{2/3}
       +XU^{1-2\beta}+Y^{2-2\beta}\right\}.$$

Here $1/2<\beta<1$ is fixed, and the square begins at a real part at least $\beta$. For large $XH$, the technical condition $\beta>1/2+1/\log(XH)$ holds. Set

$$U=X,\qquad Y=(X^3H)^{1/(4-2\beta)}.$$

Then $Y\ge U$ and $Y$ is bounded by a fixed power of $XH$. The first and third terms equal, up to constants,
$(X^3H)^{(1-\beta)/(2-\beta)}$. The middle term $X^{2-2\beta}$ is smaller because $\beta>1/2$. As in (35),

$$N_{\rm square}\ll_{Q,\beta,\varepsilon}(XH)^\varepsilon
(X^3H)^{(1-\beta)/(2-\beta)}.$$

The box $\beta\le\Re s\le1$, $|\Im s|\le H$ is covered by $O(H\log^2(XH))$ such squares. The logarithms are absorbed by increasing an arbitrarily small $\varepsilon$. Counting characters with a zero is at most the sum of these local character counts, regardless of zero multiplicities. Thus the number $B_Q(X,H;\beta)$ of eligible primes $d\le X$ for which **some** character modulo $Q$ has a twisted zero in the box satisfies

$$B_Q(X,H;\beta)\ll_{Q,\beta,\varepsilon}
(XH)^\varepsilon X^{3(1-\beta)/(2-\beta)}
H^{(3-2\beta)/(2-\beta)}.$$

Call this estimate (HB-twist).

Imprimitive characters cause no additional zeros in this box: the omitted Euler factors have the form $1-\psi(p)\chi_d(p)p^{-s}$ and cannot vanish for $\Re s>0$. Summing the finitely many primitive inducing families changes the constant, which can depend on $Q$. There is no asserted uniformity as $Q$ varies.

### 4. The power-height range and the prime-density comparison

Put $H=X^\kappa$ with fixed $\kappa\ge0$. The exponent in (HB-twist), before the arbitrarily small loss, is

$$a+\kappa b,\qquad
a=\frac{3(1-\beta)}{2-\beta},\quad
b=\frac{3-2\beta}{2-\beta}.$$

It is less than $1$ precisely when

$$0\le\kappa<\frac{2\beta-1}{3-2\beta}.$$

Let $g=1-a-\kappa b>0$, and choose the large-sieve loss $\varepsilon<g/(2(1+\kappa))$. Then the bad count is $O_{Q,\beta,\kappa}(X^{1-g/2})$. The prime number theorem in the fixed invertible class gives
$P_Q(X)\sim X/(\varphi(Q)\log X)$, so

$$\frac{B_Q(X,X^\kappa;\beta)}{P_Q(X)}
\ll_{Q,\beta,\kappa}X^{-g/2}\log X\longrightarrow0.$$

For example, $\beta=3/4$ allows every $\kappa<1/3$. At $\kappa=1/4$ the exponent before the small loss is $9/10$; choosing a loss smaller than $1/10$ gives relative density one. Applying the same bound to primes in $[X/2,X]$ gives arbitrarily large good primes. A prime good for height $X^\kappa$ is good for height $d^\kappa$ when $d\le X$. This proves a power-height extension as a classical adaptation; it is not a statement in the pinned Lean development.

### 5. Why the current theta detector stops at logarithmic height

The detector in `QuadraticTwist.lean:206–296` gives, at a zero with $J\le T^{2\delta}$,

$$|\Gamma_j(\sigma+it)|^2\le C_jT^{-2\delta},\qquad
\Gamma_j(s)=\tfrac12\pi^{-(s+j)/2}\Gamma((s+j)/2).$$

The compact minimum on $1/2\le\sigma\le1$, $|t|\le H$ is bounded below, up to an absolute positive constant, by
$(1+H)^{-1/2}e^{-\pi H/2}$. This follows from the uniform gamma asymptotic, [DLMF 5.11.9](https://dlmf.nist.gov/5.11#E9). Since $T^2=QX$, detection requires a power $X^{-\delta}$ to be smaller than that exponentially decaying quantity. It works for

$$H=A\log X,\qquad A<2\delta/\pi=(2\beta-1)/(9\pi),$$

and fails to yield a contradiction for $H=X^\kappa$, $\kappa>0$. This is an obstruction to this unshifted detector, not an obstruction to the theorem. In the Heath-Brown detector the gamma factor is $\Gamma(w-\rho)$: its exponential decay is in the displacement from the selected zero, while the absolute height enters the moment estimate only polynomially. That is the specific change that permits (HB-twist).

## OQ01: the positive residue uses the simple pole

The original TeX line in the supplied file is **352**, although the Round 2 request calls it line 351. The error is local: nonnegativity does not by itself force divergence at the abscissa. For example,

$$F(s)=\int_0^\infty (1+v)^{-2}e^{-sv}\,dv$$

has abscissa $0$ and finite boundary value $F(0)=1$.

**Proposed one-sentence replacement:** “If $\sigma_c>\beta$, Landau's lemma makes $\sigma_c$ a singularity, Proposition 3.1 makes it a simple pole of $F$, and $F(\sigma)\ge0$ for real $\sigma>\sigma_c$ forces its nonzero residue to be positive, so the residue of $\Phi_d$ is negative.”

To verify the sign, write $F(s)=A/(s-\sigma_c)+O(1)$. Then
$(\sigma-\sigma_c)F(\sigma)\to A\ge0$. The singularity is a simple pole, so $A\ne0$. Thus $A>0$. This proves precisely the conclusion the subsequent contradiction requires. The existing question `sign-at-abscissa` already supplies this reasoning; the return preserves it and repairs the short note and paper wording.

Sources: paper, p. 10, TeX 338–355; `grh/src/New/Reduction/Zeros/Criterion.lean:57–90`; `grh/src/Lib/Analytic/Landau.lean`, `New.IsPolar.landau:217–220` and its supporting residue argument. The complete formal criterion chooses the prime itself, so it should not be identified with the fixed-prime printed theorem without that qualification.

## OQ02: the box's two uses have an exact countermodel

For $\beta<a<u<1$ and $t>0$, set

$$R_*(y)=y^{a-1}\cos(t\log y)-2y^{u-1},\qquad y\ge1.$$

Since $R_*(y)\le-y^{u-1}\le0$, it satisfies the required upper barrier. Its Mellin transform is

$$\Phi_*(s)=-\frac2{s-u}
 +\frac1{2(s-a-it)}+\frac1{2(s-a+it)}.$$

The nonnegative deficit has transform $1/(s-\beta)-\Phi_*(s)$ with abscissa $u$ and positive residue $2$. Landau's lemma is satisfied there; it gives no continuation as far left as $a\pm it$. The real-axis sign assumption excludes exactly this negative real residue of $\Phi_*$. Removing twist cancellation merely near $a\pm it$ does not exclude it. This model is not asserted to be an arithmetic prime remainder.

The current reader already contains the full model in `thm:criterion` / `real-axis-obstruction`. The missing deliverable is an owned mark for original TeX 355. A precise mark proposal, with the already written question to move, is in `proposals/analytic_marks.json`. No second copy of the reader question is added.

## OQ03: density, existence and the order of quantifiers

The pinned source contains both distinct statements:

| Declaration | Exact content | Source |
| --- | --- | --- |
| `New.zero_density_quadTwist` | The number of bad primes is $O(X^{1-\delta/2})$, with failure already existential over the finite character family. | `Lib/Analytic/QuadraticTwist.lean:738–785`; `New.IsBadPrime:724–725` |
| `New.exists_entireL_quadTwist_ne_zero` | For fixed $\beta>1/2$ and $H$, one prime serves all characters and all points in the closed box. | Same file, `796–838`; statement `796–800` |
| `New.LFunction_ne_zero_of_primeRemainder_le` | A bound assumed for every eligible prime implies half-plane nonvanishing; its proof chooses a suitable prime after the candidate point. | `New/Reduction/Zeros/Criterion.lean:36–90`; choice `47–55` |

The order is $\rho$, then $1/2<\beta<\Re\rho$ and $H=|\Im\rho|$, then $d$, then the limit $y\to\infty$. In the choice theorem the order is $\forall\beta,H\;\exists d\;\forall\xi\;\forall s$. It does not supply a single prime for all heights. The twist box uses $\Re s\ge\beta$; the untwisted conclusion uses the strict inequality $\Re\rho>\beta$.

With $\delta=(\beta-1/2)/9$, the saving is $\eta=\delta/2=(\beta-1/2)/18$. At $\beta=3/4$ the bad count is $O(X^{71/72})$. The existence proof compares convergence of $\sum_{d\text{ bad}}(\log d)/d$ with divergence over the full prime class. The former follows by dyadic summation from the power saving. The same argument after deleting any finite set gives infinitely many good primes. A numerical first prime does not follow from this eventual statement alone; OQ11 below supplies the thresholds by combining explicit majorants with a published progression bound. The stronger relative-density statement also uses a quantitative prime supply, for example the fixed-modulus prime number theorem.

## OQ04: the constant for $d=9239$

The computation in `calculations/analytic_constant.py` evaluates **all 3840 characters**, including all **3839 nonprincipal logarithmic-derivative differences**. Every individual term is recorded in `analytic_constant_terms.csv`. The full sum is a double-precision numerical calculation, not an interval certificate. Selected values, including the quadratic principal contribution, were checked independently by Arb ball arithmetic at 96-bit precision.

The results, rounded to avoid implying a rigorous error enclosure, are

$$\frac{L'}L(1,\chi_{9239})=-1.897026150537988865735049545\ldots,$$

$$\sum_{\psi\ne\psi_0}\left(
\frac{L'}L(1,\psi\chi_{9239})-\frac{L'}L(1,\psi)\right)
\approx-10.817428,$$

$$c_{9239}\approx-0.0037217891.$$

The first value has the Arb enclosure
`[-1.897026150537988865735049545 +/- 5.84e-28]`.
The full batch at derivative step $h=0.002$ gives $-0.003721789077374061$; at $h=0.004$ it gives $-0.0037217890784137543$. The maximum change of an individual twisted logarithmic derivative is $1.41\times10^{-11}$. Changing the Gaussian cutoff from $55$ to $40$ makes no change at the precision printed. The imaginary part of the final constant is below $3\times10^{-16}$, consistent with conjugate pairing. Five Arb spot checks, at primitive base conductors $1,3,4,5,16$, differ from the batch by at most $3.1\times10^{-12}$, including two complex examples.

### Euler factors cancel for every character

The useful simplification is broader than cancellation in the principal term. If $\psi^*$ is primitive of conductor $m\mid Q$, then

$$L(s,\psi_Q)=L(s,\psi^*)\prod_{\substack{p\mid Q\\p\nmid m}}
(1-\psi^*(p)p^{-s}).$$

Each prime dividing $Q$ splits for $d=9239$, so $\chi_{9239}(p)=1$ there. The induced twisted function has **the same factors**, so they cancel in the difference of logarithmic derivatives. Consequently the 3840 primitive characters with conductor dividing $Q$ represent the complete calculation without differentiating any missing Euler factor. The principal term is treated separately as $L'/L(1,\chi_d)-\gamma-1$.

### Numerical method and independent check

For primitive $\chi$ of conductor $q$, parity $a$, and root number $\epsilon_\chi$, the code uses the exact incomplete-gamma expansion

$$L(s,\chi)=\frac1{\Gamma((s+a)/2)}\left[
\sum_{n\ge1}\frac{\chi(n)}{n^s}\Gamma\!\left(\frac{s+a}2,\frac{\pi n^2}q\right)
+\epsilon_\chi\left(\frac q\pi\right)^{(1-2s)/2}
\sum_{n\ge1}\overline{\chi(n)}n^{s-1}\Gamma\!\left(\frac{1-s+a}2,\frac{\pi n^2}q\right)
\right].$$

This follows by splitting the completed theta integral at $1$ and applying the functional equation to its lower part. Character values and parity are obtained through FLINT's Conrey character representation. For $q=md$ with $(m,d)=1$ the Gauss-sum product gives
$\tau(\psi\chi_d)=\psi(d)\chi_d(m)\tau(\psi)i\sqrt d$.
The code sums in residue classes modulo $m$ and uses a nine-point centred finite difference for $L'(1)$. The root-number calculation and the complex conjugation in the second series were included in the Arb comparisons.

An independent sieve in `analytic_prime_sum.py` computes the original smoothed prime-power sum through $10^8$ and records $S_d(y)-\log y/3840$. It tests the limiting constant by a different representation. Its discrepancies from the constant are finite-$y$ remainders, not numerical error bounds. Both scripts retain exact commands and captured output alongside their results.

References for the functional equation and induction factors: [DLMF 25.15.4–25.15.6](https://dlmf.nist.gov/25.15); [python-flint Dirichlet character documentation](https://python-flint.readthedocs.io/en/latest/dirichlet.html). The defining expression is paper p. 7, equation `eq:cd`, and its derivation is p. 8, original TeX 263–280.

## OQ05: the Tauberian proof of the fixed-modulus remainder estimate

Let $G_q$ be the regularised mean of logarithmic derivatives in `New.logDerivMean` and put $F(s)=G_q(s)/s$. The exact identity in `PrimeNumberTheorem.lean:221–223` is

$$\frac{F(s)-F(1)}{s-1}
=\int_0^\infty R_q(e^v)e^{(1-s)v}\,dv\qquad(\Re s>2).$$

The proof supplies two hypotheses for its Tauberian theorem. First, a Chebyshev bound for the von Mangoldt sum yields slow variation:
$|R_q(e^v)-R_q(e^u)|\le26(v-u)$ when $0\le u\le v\le u+1$ (`abs_primeRemainder_exp_sub_le:137–147`). Second, for all large $\ell$, $F$ is holomorphic and $|F(s)|\le\ell^{26}$ in

$$\Re s\ge1-\ell^{-26},\qquad |s|\le e^\ell.$$

This is `eventually_norm_logDerivMean_div_le:178–210`. It comes from zero-free neighbourhoods of the line $\Re s=1$ for the finitely many fixed characters, together with logarithmic-derivative bounds $2\ell^{25}$. The exponent $26$ absorbs their constants. The principal pole is removed before taking its logarithmic derivative.

The Tauberian theorem then gives $|R_q(y)|\le(\log y)^{-B}$ for every fixed natural $B$ (`eventually_abs_primeRemainder_le:217–228`), and hence the limit (`tendsto_primeRemainder:233–237`). These are unconditional fixed-modulus inputs. They do not use the half-plane nonvanishing later deduced from the one-sided bound, and do not themselves give a power saving in $y$. The paper instead integrates the fixed-modulus prime number theorem error, reaching the same required estimate.

## OQ06: Montgomery–Vaughan checked against the printed chapter

The author-hosted copy of *Multiplicative Number Theory I*, Chapter 15, gives the cited results at the stated printed pages:

| Citation | Printed page | Verified content |
| --- | --- | --- |
| Lemma 15.1 | 463 | The Mellin transform of an eventually nonnegative, locally bounded Riemann-integrable function is analytic to the right of its convergence abscissa and singular at that real boundary. The finite initial interval contributes an entire function. |
| Theorem 15.2, (15.1)–(15.2) | 464 | If $\Theta$ is the supremum of the real parts of zeta zeros, then $\psi(x)-x=\Omega_\pm(x^{\Theta-\varepsilon})$ and $\pi(x)-\operatorname{li}(x)=\Omega_\pm(x^{\Theta-\varepsilon})$ for every $\varepsilon>0$. |

For a zero $\rho$ with $\Re\rho>\theta$, choose $\varepsilon>0$ such that $\Theta-\varepsilon>\theta$. The theorem implies that both positive and negative excursions divided by $x^\theta$ are unbounded. It does not require isolating a single oscillating term from an infinite explicit formula. This supports replacing the short intuitive note with the direct theorem citation while keeping the transform proof in the question.

Primary source: [Vaughan's chapter PDF, pp. 463–485](https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/19.0_pp_463_485_Oscillations_of_error_terms.pdf), PDF pages 1–2; DOI `10.1017/CBO9780511618314.017`.

## OQ07: marks and exact source positions

The corollary **already has** the owned mark `sec:box:corollary:1` in the supplied `CURRENT/link-targets.json` and a current note. It should be retained. Adding another corollary mark would create a duplicate. The missing paragraphs and items are proposed in `proposals/analytic_marks.json`:

| Proposed mark | Original TeX | Content |
| --- | --- | --- |
| `passage:box-two-jobs` | 355 | Real segment and candidate point; move the existing countermodel question here. |
| `passage:analytic-order-of-choices` | 364 | Choose the zero, box, prime, then the asymptotic variable. |
| `passage:density-detection` | 401–413 | A zero makes the theta integral large. |
| `passage:density-mean` | 414–417 | The theta integral is small on average. |
| `passage:density-counting` | 419 | Division by the detector threshold and weighted-prime divergence. |

These are explicit integration proposals; no reader link to a nonexistent mark is emitted. The original paper is not edited in place by this return. The proposed records include exact insertion points, short notes, and declaration links using existing catalogue names.

## OQ08: Mathlib catalogue additions at the actual dependency revision

The source archive's `grh/lake-manifest.json` pins Mathlib to `56a005855ea17e0b0958f73ec801ae140b0a1679`. The two files were retrieved at that exact revision. Their declarations provide the requested endpoint inputs:

| Declaration | File and lines | Scope |
| --- | --- | --- |
| `DirichletCharacter.LFunction_changeLevel` | `Mathlib/NumberTheory/LSeries/DirichletContinuation.lean:149–161` | For nonzero $M\mid N$, induction multiplies the $L$-function by the Euler factors at $p\mid N$. It assumes $\chi\ne1$ or $s\ne1$; primitivity is not required. |
| `DirichletCharacter.LFunctionTrivChar_residue_one` | Same file, 181–194 | The punctured limit of $(s-1)L(s,\psi_0)$ is $\prod_{p\mid N}(1-p^{-1})=\varphi(N)/N$. |
| `DirichletCharacter.LFunction_apply_one_ne_zero` | `Mathlib/NumberTheory/LSeries/Nonvanishing.lean:405–406` | $L(1,\chi)\ne0$ for every nonprincipal character, including imprimitive ones. |
| `DirichletCharacter.LFunction_ne_zero_of_one_le_re` | Same file, 397–400 | The whole closed half-plane $\Re s\ge1$, except the principal pole at $s=1$. |

`proposals/analytic_mathlib_catalogue.json` supplies exact statements, links, titles, summaries, source spans and source hashes. The files' Git blob hashes are respectively `0d4d390c33b8c9fe14f4b832459bde9a77f5e87e` and `b09e0baeef22cad009470ec88a1763b6b30d84e5`. Existing reader validation only recognises the supplied declaration list, which lacks these Mathlib names. The proposed records therefore remain outside the reader JSON until catalogue integration. No broken internal Lean link is created.

The change-of-level implication used in Section 15 is especially simple: a nonzero product forces the original $L$-value to be nonzero. The principal point $s=1$ is covered by the residue statement, and nonprincipal characters there are covered by Dirichlet's theorem. See paper p. 41, TeX 1266–1275.

## OQ11: an explicit upper bound for the first good prime

The pinned proof packages its constants existentially. Those statements alone do not give a numerical first prime. Its analytic inequalities can nevertheless be made explicit. The following deliberately generous choices follow the actual majorants in `QuadraticTwist.lean`.

Take $1/2<\beta<1$, $\delta=(\beta-1/2)/9$, $\eta=\delta/2$, and $H\ge0$. In the strip $1/2\le\Re s\le2$, $j\in\{0,1\}$,

$$|\Gamma_j(s)|\le\int_0^1u^{\Re s+j-1}\,du
+\int_1^\infty u^2e^{-\pi u^2}\,du
\le2+\frac1{4\pi}<3.$$

Hence the constant $9+G^2$ in the three-lines proof can be replaced by $18$ (`206–268`, specifically `214–217`). On the zero box put $x=(\sigma+j)/2\in[1/4,1]$ and $y=t/2$. The gamma product [DLMF 5.8.3](https://dlmf.nist.gov/5.8#E3) gives

$$\frac{|\Gamma(x+iy)|^2}{\Gamma(x)^2}
=\prod_{n\ge0}\left(1+\frac{y^2}{(x+n)^2}\right)^{-1}
\ge\exp\left(-y^2\sum_{n\ge0}(x+n)^{-2}\right)
\ge e^{-20y^2}.$$

Here $\sum(x+n)^{-2}\le x^{-2}+x^{-1}\le20$. Also $\Gamma(x)\ge1$ for $0<x\le1$: write it as the expectation of $T^{x-1}$ for a mean-one exponential random variable and apply Jensen's inequality. Thus

$$|\Gamma_j(s)|^2\ge\frac{e^{-5H^2}}{4\pi^2}.$$

One sufficient detection threshold is

$$T\ge T_0=(144\pi^2e^{5H^2})^{1/(2\delta)}.$$

It gives $18T^{-2\delta}\le e^{-5H^2}/(8\pi^2)$, strictly below the lower bound. This replaces the compactness and eventual-limit choice at `275–296` by an explicit, coarse bound.

For the mean square, the source's Gaussian majorant is $3A^Ax^{-A}$ (`389–399`). Its pair constant is $9A^{2A}$ (`404–416`). The square-pair majorant sums to at most $(1+2^{A_1})\zeta(2A_1)^3$, while the nonsquare terms have Pólya–Vinogradov factor $2(1+2/\delta)$ (`422–525`). With $A_1=1/2+\delta$ and $A_2=3/2+\delta$, one may therefore take

$$C_{\rm ms}=9A_1^{2A_1}(1+2^{A_1})\left(1+\frac1{2\delta}\right)^3
+18A_2^{2A_2}\left(1+\frac2\delta\right)^3.$$

The estimate $\zeta(1+t)\le1+1/t$ for $t>0$ was used to remove the zeta values. This constant is uniform in parity. Cauchy–Schwarz and integration give

$$\sum_{v\le T^2}J(\alpha_v,T)
\le C_J T^{2+\delta},\qquad C_J=\frac{2\sqrt{C_{\rm ms}}}{\delta},$$

as at `578–624`. Counting and taking the finite union give, for $X\ge X_{\rm det}=T_0^2/Q$,

$$B_Q(X;\beta,H)\le KX^{1-\eta},\qquad
K=\varphi(Q)C_JQ^{1-\eta}.$$

This is an explicit analytic bad-prime bound derived from the pinned proof, not a newly compiled Lean theorem.

To turn it into a bound for the **first** good prime, use Bennett, Martin, O'Bryant and Rechnitzer, *Explicit bounds for primes in arithmetic progressions*, Illinois J. Math. 62 (2018), 427–532, **Theorem 1.2, printed p. 431**, with the constants in (1.10)–(1.11). The final published [author-hosted PDF](https://personal.math.ubc.ca/~bennett/BeMaObRe-IJM-2018.pdf#page=5) was checked directly. For $Q\ge3$ and $(a,Q)=1$ it gives

$$\left|\theta(X;Q,a)-\frac{X}{\varphi(Q)}\right|
<c_0(Q)\frac{X}{\log X}\qquad(X\ge x_0(Q)),$$

where

$$c_0(Q)=\begin{cases}1/840,&3\le Q\le10^4,\\1/160,&Q>10^4,\end{cases}
\qquad
x_0(Q)=\begin{cases}8\cdot10^9,&3\le Q\le10^5,\\
\exp(0.03\sqrt Q(\log Q)^3),&Q>10^5.\end{cases}$$

Consequently an explicit prime-supply threshold is

$$X_{\rm AP}=\max\{x_0(Q),\exp(2\varphi(Q)c_0(Q))\}.$$

For $X\ge X_{\rm AP}$,

$$P_Q(X)\ge\frac{\theta(X;Q,a)}{\log X}
>\frac{X}{2\varphi(Q)\log X}.$$

This step uses only that each prime $p\le X$ contributes at most $\log X$ to $\theta$. For the actual modulus $Q=18480$, $\varphi(Q)=3840$ and $c_0(Q)=1/160$, so **$X_{\rm AP}=e^{48}$**.

Define

$$u=\max\left(1,\log\frac{4\varphi(Q)K}{\eta}\right),\qquad
X_* = \exp(2u/\eta).$$

Then $X_*^\eta>2\varphi(Q)K\log X_*$: writing $U=4\varphi(Q)K/\eta$, this is $e^{2u}>Uu$, which follows from $U\le e^u$ and $e^u>u$. The inequality persists for larger $X$, since $X^\eta/\log X$ is increasing once $\log X>1/\eta$. Thus there is a prime in the eligible class, with **all** its character twists zero-free in $\Re s\ge\beta$, $|\Im s|\le H$, satisfying

$$d\le\left\lceil\max\left\{
X_{\rm AP},\ \frac{(144\pi^2e^{5H^2})^{1/\delta}}{Q},\quad
\exp\left[\frac2\eta\max\left(1,\log\frac{4\varphi(Q)K}{\eta}\right)\right]
\right\}\right\rceil.$$

Every quantity on the right has been specified above in terms of $Q$, $\beta$ and $H$. The bound assumes the eligible invertible class used by the quadratic-twist argument, including its $7\pmod8$ condition. It is deliberately generous and is a classical derivation using a published explicit prime estimate. It is not a newly compiled theorem, and it does not identify the actual smallest good prime.

For a concrete scale, set $Q=18480$, $\beta=3/4$, so $\delta=1/36$, $\eta=1/72$. Interval arithmetic gives

$$C_{\rm ms}\approx2.5641860\cdot10^7,\qquad
C_J\approx364592.1051,\qquad K\approx2.2572554\cdot10^{13},$$

$$\log X_*\approx6431.6079343,\qquad
\log X_{\rm det}\approx251.5093862+180H^2.$$

The following rounded bounds are verified to lie strictly above all three thresholds:

| Height $H$ | One explicit upper bound for a good prime |
| --- | --- |
| $0$ or $1$ | $10^{2795}$ |
| $10$ | $10^{7928}$ |
| $100$ | $10^{781841}$ |

The logarithmic arithmetic is in `calculations/analytic_first_prime.py`, using Arb at 256 bits, with captured output and interval values in the adjoining `.out` and `_results.json` files. It verifies the rounding in this illustration; the mathematical existence bound is the formula above. The published progression estimate closes the previously missing prime-supply input, so OQ11 is resolved at the level of an explicit mathematical bound.
