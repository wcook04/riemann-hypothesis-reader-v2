# The normalised CM derivative census at discriminant −9239

## Result

The finite census is now reproducible for the normalisation specified in the edition. For

$$
t(z)=-\frac{2\wp_\Lambda(z)}{\wp_\Lambda'(z)},\qquad
\wp_\Lambda''(t_0)=2,
$$

all **84,000** finite local valuations satisfy

$$
v_{\mathfrak P}(t^{(n)}(0))\ge
b_{p,n}:=\left\lfloor\frac{np}{p^2-1}\right\rfloor.
$$

Here $p$ runs through the ten inert primes at most $71$, $\mathfrak P$ runs through all $70$ primes over $p$ in the degree-$139$ field of $j$, and $n$ runs through the $120$ nonzero odd orders at most $241$. The excluded order is $n=3$.

The **minimum** over primes above $p$ attains the floor in **1199/1200** pairs. The **residue-degree-weighted average** attains it in **926/1200** pairs. These are $99.916666\ldots\%$ and $77.166666\ldots\%$.

The same computation also recovers the rounded **96.6%** in two local populations which include the zero derivative:

$$
\frac{81808}{84700}=96.585596\ldots\%,\qquad
\frac{162476}{168190}=96.602651\ldots\%.
$$

The first counts every prime ideal once; the second counts it with its residue degree. Thus the historical percentage is compatible with the normalised model. Its rounding does not distinguish these conventions. The complete census supplies both local counts and the minimum and average counts.

The odd-order function here is $t$, the elliptic illustration. The normalised theta function in the preceding subsection is even, so all its odd derivatives vanish. This finite computation does not replace the theta normal-form theorem.

## Exact populations

Put $F_0=\mathbb Q(j)$ and normalise every valuation by $v_{\mathfrak P}(p)=1$. Each inert prime in the range has one prime of residue degree $1$ and $69$ primes of residue degree $2$ in $F_0$. Define

$$
m_{p,n}=\min_{\mathfrak P\mid p}v_{\mathfrak P}(t^{(n)}(0)),
\qquad
\bar v_{p,n}=\frac1{139}\sum_{\mathfrak P\mid p}
f_{\mathfrak P}v_{\mathfrak P}(t^{(n)}(0)).
$$

| Inert prime $p$ | Nonzero orders | $m_{p,n}=b_{p,n}$ | $\bar v_{p,n}=b_{p,n}$ | Individual prime equalities, out of 8400 |
| ---: | ---: | ---: | ---: | ---: |
| 19 | 120 | 120 | 71 | 8151 |
| 23 | 120 | 119 | 93 | 7999 |
| 29 | 120 | 120 | 97 | 8249 |
| 31 | 120 | 120 | 105 | 8208 |
| 41 | 120 | 120 | 94 | 8260 |
| 47 | 120 | 120 | 88 | 8048 |
| 59 | 120 | 120 | 82 | 8102 |
| 61 | 120 | 120 | 115 | 8369 |
| 67 | 120 | 120 | 103 | 8308 |
| 71 | 120 | 120 | 78 | 8114 |
| **Total** | **1200** | **1199** | **926** | **81808** |

| Population of $(p,n)$ | Pair count | Minimum equalities | Weighted-average equalities |
| --- | ---: | ---: | ---: |
| All nonzero odd orders $n\le241$ | 1200 | 1199 | 926 |
| Only $p\le n\le241$, $n$ odd | 991 | 991 | 840 |
| All odd orders, including the zero derivative $n=3$ | 1210 | 1199 | 926 |

In the last row $v_{\mathfrak P}(0)=+\infty$, so the ten zero pairs are not equalities with their finite floors.

For individual prime ideals the nonzero population gives $81808/84000$ equalities; residue-degree weighting gives $162476/166800$. Including $n=3$ changes the respective denominators to

$$84700=10\cdot70\cdot121,\qquad168190=10\cdot139\cdot121.$$

The numerators remain unchanged. Both percentages then round to the printed $96.6\%$. This reproduces the rounded number under explicit conventions; the earlier text supplies no evidence selecting one of them.

### Two small checks that explain the statistics

The universal derivative polynomial gives $t^{(7)}(0)=540g_3$. At $p=19$ its valuation is $0$ at one degree-$1$ prime and $45$ degree-$2$ primes, and $1$ at $24$ degree-$2$ primes. Hence

$$m_{19,7}=0=b_{19,7},\qquad\bar v_{19,7}=\frac{48}{139}>0.$$

A minimum equality can coexist with a strict average inequality.

The sole strict minimum in the entire nonzero population is $(p,n)=(23,11)$. The universal coefficient already explains the extra factor:

$$
t^{(11)}(0)=596160g_2g_3
=2^6 3^4\cdot5\cdot23\,g_2g_3.
$$

There are $38$ degree-$2$ primes of valuation $1$, $31$ degree-$2$ primes of valuation $2$, and the degree-$1$ prime also has valuation $2$. Thus

$$m_{23,11}=1>0=b_{23,11},\qquad\bar v_{23,11}=\frac{202}{139}.$$

This exception disappears when the sample is restricted to $p\le n$.

## 1. The algebraic model and its differential

Write $e=\wp_\Lambda(t_0)$, $A=12e$, and set $B=A^2-64$. The curve is

$$y^2=4x^3-g_2x-g_3,$$

with $x=\wp_\Lambda(z)$ and $y=\wp_\Lambda'(z)$, so its invariant differential is exactly $dx/y=dz$. The half-period equation and the normalisation are

$$4e^3-g_2e-g_3=0,\qquad6e^2-g_2/2=2.$$

Solving gives

$$
g_2=12e^2-4=\frac{B+16}{12},\qquad
g_3=4e-8e^3=\frac{A(8-B)}{216},
$$

and consequently

$$
g_3^2=\frac{(B+64)(8-B)^2}{46656},\qquad
\Delta:=g_2^3-27g_3^2=B,\qquad
j=\frac{(B+16)^3}{B}.
$$

The symbol $U$ in the computation files denotes this same $B$. The edition replacement uses $B$ to avoid the existing series notation $U(z^2)$.

The model is defined over $F_0(A)=F_0(\sqrt{B+64})$, and this extension is genuinely quadratic for the present discriminant. The independent exact field certificate gives

$$N_{F_0/\mathbb Q}(B+64)=9239S^2,\qquad9239\nmid S.$$

The norm has odd valuation at $9239$, so $B+64$ cannot be a square in $F_0$. The principal values of $A$ and $g_3$ are real. They also lie outside the maximal-order Hilbert class field $H=F_0(\sqrt{-9239})$, whose real fixed field in this embedding is $F_0$. No claim is made about every larger-conductor ring class field.

This distinction already occurs at discriminant $-7$: the same normalisation gives $g_2=5/4$, $g_3=\sqrt7/8$, while $j=-3375$ is rational. For the census it is enough that $g_2$ and $g_3^2$ lie in $F_0$.

Every universal derivative of odd order $n=2k+1$ is isobaric of weight $k$ when $g_2,g_3$ have weights $2,3$. All exponents of $g_3$ have the same parity $\epsilon_n\in\{0,1\}$, with $\epsilon_n\equiv k\pmod2$. Therefore

$$
t^{(n)}(0)=g_3^{\epsilon_n}P_n(B),\qquad P_n\in\mathbb Q[B],
$$

and, at any extension of a prime $\mathfrak P$ of $F_0$,

$$
v_{\mathfrak P}(t^{(n)}(0))
=v_{\mathfrak P}(P_n(B))
+\frac{\epsilon_n}{2}v_{\mathfrak P}(g_3^2).
$$

This expression is independent of the extension chosen. Every computed $v_{\mathfrak P}(g_3^2)$ is even. The substituted polynomials have denominators $1,2$, or $4$, all units at the primes in the sample.

The four choices of fourth root in normalising the lattice differ by fourth roots of unity. A lattice scaling $c$ multiplies the derivative by $c^{1-n}$, so these choices leave every finite valuation unchanged.

## 2. Recovering the correct degree-139 polynomial

The model builder enumerates all primitive reduced positive definite forms $(a,b,c)$ of discriminant $-9239$. It finds $139$. Set

$$
\tau=\frac{-b+\sqrt{-9239}}{2a},\qquad
\alpha=\frac{1+\sqrt{-9239}}2.
$$

On the basis $1,\tau$, multiplication by $\alpha$ is

$$
\begin{pmatrix}(b+1)/2&-c\\a&(1-b)/2\end{pmatrix}.
$$

Among the three nonzero vectors $(r,s)$ modulo $2$, choose the unique one whose image under this matrix is neither $0$ nor itself. The associated $t_0=(r+s\tau)/2$ has nonzero images under both $\alpha$ and $\bar\alpha$, exactly as required by the edition.

For the unscaled lattice $\mathbb Z+\mathbb Z\tau$, put $e_0=\wp(t_0)$. The direct normalised parameter is

$$B=\frac{144e_0^2}{3e_0^2-g_{2,0}/4}-64.$$

The denominator is the fourth power of the lattice scaling. The script evaluates this expression using **8192-bit complex ball arithmetic** for every form. An independent numerical check uses the corresponding Weber eta quotient. The root is defined directly from $\wp$, so an eta-branch convention does not determine the result.

The proposed monic polynomial $H_B$ has degree $139$, coefficients of at most $382$ decimal digits, and constant term $1$. Its complete coefficient list is in the model JSON.

### Certification beyond rounding

Rounding balls to integers alone would not establish the polynomial. The builder also performs the following exact and interval checks.

1. It obtains the exact Hilbert class polynomial $H_j$ for discriminant $-9239$.
2. Exact integer polynomial division establishes

   $$B^{139}H_j((B+16)^3/B)=H_B(B)Q(B).$$

3. Evaluating the exact cofactor $Q$ on each direct CM root ball gives an interval excluding $0$.
4. The $139$ selected root balls are pairwise disjoint.

The true analytic parameter is a root of the composition by the CM equation for $j$ and the algebraic identity above. Since the cofactor is nonzero there, $H_B$ vanishes there. This selects the correct factor without assuming that a rounded coefficient had to be integral. Every irreducible factor of $H_B$ has degree at least $139$, since its rational image $j=(B+16)^3/B$ has Hilbert class degree $139$. Hence $H_B$ is irreducible and $F_0=\mathbb Q(j)=\mathbb Q(B)$.

Its constant term makes $B$ an algebraic unit. At every odd prime considered here, $g_2$ and $g_3$ are integral and $\Delta=B$ is a unit, so the normalised curve has good reduction.

## 3. All the primes over each inert rational prime

The reduction of $H_B$ can have repeated factors. At $p=19$ it is

$$
(X+7)^{16}(X+1)^{27}(X+11)^{32}
(X^2+9X+11)^{32}.
$$

These factors cannot be read as the prime ideals of the maximal order without an index calculation.

The local solver instead works in an unramified quadratic local field. Choose a nonsquare $c\bmod p$, write $T^2=c$, and represent $a+bT$ by integer pairs modulo $p^N$. At a repeated residue root it substitutes $X=r+pY$, divides by the common power of $p$, and factors the new residue polynomial. Repeating this separates every root. Simple roots are lifted by Newton–Hensel iteration.

At every prime the result is $139$ distinct roots to at least $100$ $p$-adic digits. Every exported approximation $u$ is checked against the original polynomial:

$$
v_p(H_B(u))>2v_p(H_B'(u)),\qquad
v_p(H_B(u))-v_p(H_B'(u))\ge100.
$$

Hensel's lemma certifies a root within that precision. The number of distinct certified roots equals the degree, which establishes completeness.

Conjugation in the unramified quadratic field sends $(a,b)$ to $(a,-b)$. The root set has one fixed point and $69$ two-element orbits. These are the $70$ primes of $F_0$, with residue degrees $1,2,\ldots,2$. This establishes the weights used in the average without a power-basis maximal-order assumption.

The largest derivative valuation $v_p(H_B'(u))$ encountered is $32$. Every derivative in the census has a valuation strictly below the working precision; no unresolved zero modulo that precision is treated as an exact value.

## 4. Derivative calculations and independent norm checks

The supplied universal polynomials and their generator are included unchanged. They arise from

$$
\wp(z)=z^{-2}U(z^2),\qquad
t(z)=z\frac{U(z^2)}{U(z^2)-z^2U'(z^2)}.
$$

The equation $\wp''=6\wp^2-g_2/2$ generates $U$; exact formal division generates $t$; multiplication by $n!$ gives each derivative polynomial. The inherited generator uses rational arithmetic and checks its coefficient identities.

The local solver substitutes the rational expressions for $g_2$ and $g_3^2$ and evaluates at every local root. The resulting one-variable polynomials are exported for inspection. Each valuation can also be recovered directly from the original bivariate polynomial.

An independent calculation uses integer resultants. If

$$t^{(n)}(0)=g_3^{\epsilon_n}R_n(B)/D_n,$$

then

$$
2\sum_{\mathfrak P\mid p}f_{\mathfrak P}v_{\mathfrak P}(t^{(n)}(0))
=2v_p(\operatorname{Res}(H_B,R_n))-278v_p(D_n)
+\epsilon_n v_p(N_{F_0/\mathbb Q}(g_3^2)).
$$

The norm checker verifies this identity for **all 1200** nonzero pairs $(p,n)$. Every comparison passes. The exact local norm valuations, resultant bit lengths and decimal-value hashes are retained.

The main return's separate validation record reports the independent review of the root certificates and original bivariate polynomials. That review does not reuse the local splitting implementation.

## 5. Reproduction

The only external Python dependency is python-flint 0.9.0. From this directory, run:

    python3 -m pip install -r requirements.txt
    python3 build_weber_model.py
    python3 local_census.py
    python3 verify_norms_and_summarise.py
    python3 export_polynomials.py

The local census takes about one minute in the supplied environment; the independent resultants take about another minute. Sage, a PARI installation and a database of class fields are not required.

| File | Role |
| --- | --- |
| cm-9239-weber-model.json | Exact defining polynomial, Hilbert polynomial, cofactor, half-period choices and interval checks |
| local-p19.json through local-p71.json | Certified roots, Frobenius orbits and all local valuations |
| local-valuations.csv | All 84,000 finite prime/order valuations |
| minimum-and-average.csv | All 1200 minimum and weighted-average comparisons |
| complete-census.json | Exact populations, prime summaries and the sole minimum exception |
| independent-norm-checks.json | Resultant checks of every weighted sum |
| substituted-derivative-polynomials.json | Exact substituted polynomials with the parity of $g_3$ separated |
| universal_cm_derivatives.py and .json | Unchanged supplied recurrence and universal polynomials |
| normalisation-field-check.json | Independent norm certificate proving the quadratic field extension is necessary |
| calculation-provenance.json | Hashes of inherited inputs and execution details |
| census-replacement.tex | Proposed edition passage |

The command and output text files record each computational stage. The local solver's stdout was reconstructed verbatim from the ordered summary records persisted by the same completed execution; the full per-prime outputs were saved directly by that execution.

No fresh Lean build is claimed. This is a finite computation supported by exact polynomial identities, complex interval factor selection, certified local roots and independent exact norms. It verifies the stated finite census and does not claim a new uniform valuation theorem.

## Sources

- The supplied adapted edition, sec-cm, including the normalised half-period and the historical percentage.
- The supplied round-4 universal derivative generator and JSON, and the CM $-7$ model note. Exact inherited-file hashes are in the provenance JSON.
- Andreas Enge and François Morain, [Generalised Weber Functions](https://arxiv.org/abs/0905.3250), §3, for the three eta quotients and their relation with $j$.
- [Official PARI/GP documentation, weber](https://pari.math.u-bordeaux.fr/dochtml/html/Transcendental_functions.html#weber), for the eta-quotient signs and conventions.
- [FLINT documentation, complex modular functions](https://flintlib.org/doc/acb_modular/index.html), for the ball-arithmetic modular functions used in the reconstruction.
