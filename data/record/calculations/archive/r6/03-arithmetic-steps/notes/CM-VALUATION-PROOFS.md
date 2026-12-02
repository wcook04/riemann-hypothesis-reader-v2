# CM valuations: coefficient proofs and normalisations

The valuation is normalised by $v_p(p)=1$. All coefficient arguments take place in $\mathbb C_p[[z]]$, with valuation ring $\mathcal O$. A finite sum with one term of strictly smaller valuation has the valuation of that term. This elementary rule supplies the equality in each derivative formula below.

## 1. The ordinary coefficient and the derivative

If $f(z)=\sum_n a_nz^n$ and $f(\varpi z)=\sum_n b_nz^n$, then

$$b_n=\varpi^na_n,\qquad f^{(n)}(0)=n!\,a_n,$$

and therefore

$$v_p(f^{(n)}(0))=v_p(b_n)-n\,v_p(\varpi)+v_p(n!).$$

The derivative valuation contains both the scale correction and the factorial. In particular, an integral rescaled series alone gives a lower bound. An equality requires a coefficient whose valuation is known.

For the lemniscate sine write $\operatorname{sl}(z)=\sum_{n\ge1}b_nz^n$, with $b_1=1$. Its multiplication series is

$$\operatorname{sl}(pz)=\mathcal M_p(\operatorname{sl}z),\qquad
\mathcal M_p(T)=pT+\sum_{k\ge2}c_kT^k.$$

At an inert odd prime, good reduction and formal-group height two give $c_k\in p\mathbb Z_{(p)}$ for $2\le k<p^2$ and $c_k\in\mathbb Z_{(p)}$ for all $k$. Put $\lambda=1/(p^2-1)$. Coefficient comparison gives

$$(p^n-p)b_n=\sum_{k=2}^n c_k[z^n]\operatorname{sl}(z)^k.$$

Assume the coefficient bound for indices below $n$. Every monomial in the $k$th product has $k$ positive indices with sum $n$, each below $n$, and hence valuation at least $-(n-k)\lambda$. Dividing by $p^n-p$, whose valuation is one for $n\ge2$, gives the required bound

$$v_p(b_n)\ge -(n-1)\lambda.$$

For $k<p^2$, the margin above this bound is $(k-1)\lambda\ge0$; for $k\ge p^2$, it is $(k-1)\lambda-1\ge0$. Thus $\operatorname{sl}(\varpi z)/\varpi$ is integral at $v_p(\varpi)=\lambda$.

Legendre's formula now gives

$$v_p(\operatorname{sl}^{(n)}(0))\ge
v_p(n!)-\frac{n-1}{p^2-1}
=\frac{np}{p^2-1}-\frac{s_p(n)}{p-1}+\frac1{p^2-1}.$$

This induction has a digit-sum loss. For example, at $p=3$ and $n=53$, it gives the real lower bound $33/2$, hence the integral bound $17$, while the sharp floor is $19$. The stronger estimate in the section uses Corollary Le16, Lemma Le17 and Theorem Le18 of the supplied earlier guide, pp. 240–242. Its exceptional loss at orders divisible by $p^2-1$ disappears for the odd function $\operatorname{sl}$. The exact recurrence in `calculations/cm_local_checks.py` checks this example and the parameter identities below.

## 2. The height theorem in the analytic parameter

On $y^2=1-x^4$, with $x=\operatorname{sl}(z)$ and $y=\operatorname{sl}'(z)$, set

$$U=\frac{2(1+y)}{x^2},\qquad V=\frac{4(1+y)}{x^3}.$$

Substitution gives $V^2=U^3+4U$. The discriminant is $-2^{12}$, so this Weierstrass equation has good reduction at every odd prime. At $(x,y)=(0,1)$,

$$t=-U/V=-x/2,\qquad \frac{dU}{2V}=-\frac{dz}{2}.$$

The formal parameter and invariant differential are scaled by units at odd primes. The integral Weierstrass formal group therefore supplies the multiplication series in $x$. Silverman, second edition, Example IV.2.2.3, p. 121, and Proposition IV.2.3(a), p. 122, supply this integral formal group and the linear term. Over the residue algebraic closure, a fourth-root scaling identifies the curve with the model in Example V.4.5, p. 152. Theorem V.3.1, pp. 144–145, and Proposition IV.7.2(b), p. 133, then give the asserted height and first surviving degree.

The degree $p^2$ belongs to the multiplication series. The degree $p+1$ below belongs to the selected logarithm of the theta function. Their separate roles are visible in the normal form.

## 3. Exact theta valuations on multiples of $p+1$

Fix an odd inert prime and put

$$q_p=p^2-1,\qquad \nu=p+1,\qquad
v_p(\varpi)=\frac1{q_p},\qquad c=\frac{\varpi^\nu}{p}.$$

The normal-form inputs are

$$\theta(\varpi z)=W(z)\exp(c\Xi(z)),\qquad W\in\mathcal O[[z]],\quad W(0)=1,$$

$$\Xi\in z^\nu\mathcal O[[z^{q_p}]],\qquad
\xi=[z^\nu]\Xi\in\mathcal O^\times.$$

Here

$$v_p(c)=\frac1{p-1}-1=-\frac{p-2}{p-1}<0.$$

In degree $m\nu$ only exponential indices $0\le k\le m$ contribute. Every coefficient of $W\Xi^k$ is integral, and

$$[z^{m\nu}](W\Xi^m)=\xi^m.$$

The lower bound $k\,v_p(c)-v_p(k!)$ is strictly decreasing in $k$, since its next difference is $v_p(c)-v_p(k+1)<0$. The term $k=m$ attains this bound. It is therefore uniquely of least valuation, and

$$v_p([z^{m\nu}]\theta(\varpi z))=m\,v_p(c)-v_p(m!).$$

Undoing the scale and multiplying by $(m\nu)!$ gives

$$v_p(\theta^{(m(p+1))}(0))=v_p((m(p+1))!)-m-v_p(m!).$$

The elementary identity $v_p((pm)!)=m+v_p(m!)$ rewrites this as

$$v_p(m!)+v_p\binom{m(p+1)}m.$$

It vanishes exactly for $0\le m<p$. If $m\ge p$, its first term is positive. If $m<p$, then $m(p+1)<p^2$ and the original formula gives zero. For $m=p^e$, Legendre's formula gives $(p^e-1)/(p-1)$. These are all equalities at the fixed place; since the normal form applies at every place above $p$, the multiples formula has the same value at each of them.

## 4. Unit initial derivatives and residue progressions

Let $0\le r<p$ and suppose $v_p(\theta^{(r)}(0))=0$ at the chosen place. In degree $n=m\nu+r$, the last possible exponential index is again $m$. Exact support gives

$$[z^n](W\Xi^m)=\xi^m[z^r]W.$$

A higher term in one factor of $\Xi$ increases the degree by at least $q_p>r$, so cannot occur. Since $r<\nu$,

$$[z^r]W=\varpi^r\theta^{(r)}(0)/r!,\qquad
v_p([z^r]W)=r/q_p.$$

The last term has valuation

$$m\,v_p(c)-v_p(m!)+r/q_p.$$

For $m\ge1$, every previous term has valuation at least $(m-1)v_p(c)-v_p((m-1)!)$. Its excess over the displayed value is at least

$$-v_p(c)+v_p(m)-r/q_p
\ge\frac{p-2}{p-1}-\frac1{p+1}
=\frac{p^2-2p-1}{p^2-1}>0.$$

Thus the last term is again uniquely of least valuation. The ordinary coefficient satisfies

$$v_p([z^n]\theta(z))=-m-v_p(m!),$$

because the $r/q_p$ contribution cancels the remaining argument scale. Hence

$$v_p(\theta^{(m(p+1)+r)}(0))
=v_p((m(p+1)+r)!)-m-v_p(m!).$$

For $m=0$, the formula is the assumed unit condition, because $r!$ is a unit. The derivative cannot vanish at any order in the progression. The condition on the initial derivative is placewise; it must hold at each place at which the conclusion is used.

The copied recurrence program `calculations/theta_unit_residue_check.py` was rerun. Its derivative generator uses the integral CM $d=7$ equations independently of the displayed valuation formula, through order $600$. All $2857$ nontrivial progression comparisons pass; $2439$ of them have $r\ne0$. The model and the fresh complete order-$480$ calculation are described in [THETA-CENSUS.md](THETA-CENSUS.md). The previous packet already contained this model and the residue argument. The return supplies the complete corollary in the edition and fresh exact calculations.

## 5. The ordinary Taylor radius

The factorisation also gives a sharp radius in the chosen $p$-adic embedding. Since $\Xi$ has order $\nu$, a coefficient of degree $n$ uses $k\le\lfloor n/\nu\rfloor$ exponential factors. For every such $k$,

$$k\,v_p(c)-v_p(k!)
=-k+\frac{k}{p-1}-v_p(k!)\ge-k.$$

All coefficients of $W\Xi^k$ are integral, so

$$v_p([z^n]\theta(\varpi z))\ge-\lfloor n/\nu\rfloor.$$

After undoing the scale,

$$v_p([z^n]\theta(z))\ge-\frac{n}{\nu}-\frac{n}{q_p}
=-\frac{pn}{p^2-1}.$$

On the subsequence $n=m\nu$, Section 3 gives $v_p([z^n]\theta(z))=-m-v_p(m!)$. Dividing by $n$ and using $v_p(m!)/m\to1/(p-1)$ shows that the lower bound has the correct limiting slope. Consequently the radius of the ordinary Taylor series is

$$R_p=p^{-p/(p^2-1)}.$$

This concerns the $p$-adic Taylor series in one embedding. Complex entire growth and the global use of derivative combinations are separate assertions.

## 6. Simultaneous Frobenius and the single quotient

Let $E=\mathbb Q(\sqrt{-d},\zeta_q)$ and $R_p=\mathbb Z_{(p)}[\sqrt{-d},\zeta_q]$, with $p\nmid dq$ and $p$ inert in $\mathbb Q(\sqrt{-d})$. The coprime discriminants and linear disjointness give

$$\mathcal O_E=\mathbb Z[(1+\sqrt{-d})/2,\zeta_q],\qquad
R_p=\mathbb Z_{(p)}\otimes_{\mathbb Z}\mathcal O_E.$$

The integral-basis assertion is the $g=1$ case of Milne's Lemma 6.5, printed p. 100. Because $p$ is odd, the two quadratic generators give the same localisation. Thus $R_p$ is the intersection of the valuation rings at all primes above $p$ inside $E$.

The automorphism $F_p$ sends $\zeta_q$ to $\zeta_q^p$ and $\sqrt{-d}$ to $-\sqrt{-d}$. In $R_p/pR_p$, Frobenius agrees with $F_p$ on the coefficient ring and these two generators. It agrees on every element. Iteration gives

$$\forall\alpha\in R_p\quad\forall h\ge1\quad
\beta=\frac{\alpha^{p^h}-F_p^h(\alpha)}p\in R_p.$$

After this single $\beta$ is defined, every complex coordinate satisfies the claimed identity. For odd $h$, the coordinate of $F_p^h(\alpha)$ at $\tau$ is $\overline{\alpha(-p^h\tau)}$. For even $h$, it is $\alpha(p^h\tau)$.

The generator criterion in the pinned source fixes a characteristic-$p$ ring map $\phi$ and asserts an equivalence for an equality holding for **every** integral $x$. Its two tests concern $\zeta_q$ and $(1+\sqrt{-d})/2$. To get simultaneous congruences, take $\phi$ to be the quotient map to $\mathcal O_E/p\mathcal O_E$. A single residue-field map would only assert divisibility at one prime. The quotient ring may be a product of fields; the generator argument requires only a commutative ring of characteristic $p$.

For denominators, write $\alpha=y/n$ with $y\in\mathcal O_E$ and $p\nmid n$. Then

$$\alpha^{p^h}-F_p^h(\alpha)
=\frac{y^{p^h}-n^{p^h-1}F_p^h(y)}{n^{p^h}}.$$

Fermat's theorem makes $n^{p^h-1}\equiv1\pmod p$, and the denominator is a unit in $R_p$. This proves the localised statement. The quantifier order is $\forall\alpha\,\forall h\,\exists\beta\,\forall\tau$, with $\beta$ uniquely determined in $E$.

## 7. Exact formal input and remaining export

All paths here are relative to the supplied pinned proof root, revision `72fead102f663d5c7a407964a13dc0cf9d977207`.

| Input | Source locator | Role |
| --- | --- | --- |
| Canonical congruence support | `grh/src/New/Derivatives/FormalGroup/Exponent.lean`, lines 188–197, definitions `negLogThetaPart` and `exponentSeries` | Selects degrees $p+1$ modulo $p^2-1$ at an inert prime. |
| Integral factorisation | Same file, lines 240–252, `exists_rescale_theta_eq_mul_expSubst` | Supplies $W$ with integral coefficients. |
| Exact initial order | Same file, lines 392–400, `coeff_exponentSeries_eq_zero_of_lt` | Eliminates all degrees below $p+1$. |
| Integral canonical exponent | Same file, lines 420–439, `exists_seriesToCp_eq_exponentSeries_of_inert` | Supplies the integral lift of the selected exponent. |
| Unit initial coefficient | Same file, lines 566–588, `norm_coeff_exponentSeries_eq_one` | Gives $v_p(\xi)=0$. |
| Sparse reduction with one unit | Same file, lines 624–654, `exists_eq_exponentSeries_dvd_sub_tsum_of_inert` | Identifies the reduction used by the couplings. |
| Ring generated by two integral elements | `grh/src/New/Derivatives/Field/PrimeDecomposition.lean`, line 232, `adjoin_betaKInE_zetaInt_eq_top` | Identifies the full integer ring. |
| Universal generator criterion | Same file, lines 486–530, `forall_map_galOfPlaceInt_eq_pow_iff` | Tests equality of ring maps on all integers. |
| Odd-power integral congruence | Same file, lines 751–774, `natCast_dvd_pow_sub_galOfPlaceInt_star` | Gives divisibility by the rational integer $p$. |

The two exact derivative formulas and the simultaneous localised lemma are written consequences of these statements. No single declaration at the pinned revision states the complete formulas above. No new Lean elaboration or kernel check was available for this return, and the adapted ties retain their input or partial verdicts.
