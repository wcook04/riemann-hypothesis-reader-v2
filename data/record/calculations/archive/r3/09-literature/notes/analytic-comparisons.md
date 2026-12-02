# Analytic sources: exact inputs and useful deductions

## 1. Three forms of Landau's principle

Landau, *Über das Product der Nullstellen der Riemann'schen Zetafunction*, printed p. 536, states the real-abscissa singularity result for generalised Dirichlet series with eventually positive coefficients. The proof on p. 537, equations (14)–(15), expands about a real point to the right of the abscissa and interchanges nonnegative terms. The digitised original was inspected on the page images.

Montgomery and Vaughan, *Multiplicative Number Theory I*, Lemma 15.1, p. 463, states the corresponding Mellin-integral result for an eventually nonnegative, locally bounded, locally Riemann-integrable function $A(x)$. Its transform is $\int_1^\infty A(x)x^{-s}\,dx$. To obtain the outline's transform $\int_0^\infty g(v)e^{-sv}\,dv$, set

$$A(x)=\frac{g(\log x)}x,\qquad x=e^v.$$

There is no shift of $s$ with this definition. Local measurability in the outline is broader than local Riemann integrability in the book. The positive-measure proof supplies that extension: write $d\mu(v)=g(v)\,dv$ after removing a bounded initial interval, which contributes an entire function. The series case has an atomic measure $\sum a_n\delta_{\lambda_n}$. At a real expansion point $a$, the terms

$$\frac{h^k}{k!}\int_0^\infty v^ke^{-av}\,d\mu(v)$$

are nonnegative. Monotone convergence identifies their sum with $\int e^{-(a-h)v}\,d\mu(v)$. If the Taylor disc crossed the abscissa, the latter would converge to its left, a contradiction. This explains both source variants and the formal positive-measure formulation at `Lib/Analytic/Landau.lean`, lines 156–176.

Theorem 15.2, p. 464, equations (15.1)–(15.2), supplies the classical two-sign oscillation comparison. It supports the current `passage:one-sided/both-signs` answer. That answer is retained.

Source: [author-hosted Chapter 15](https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/19.0_pp_463_485_Oscillations_of_error_terms.pdf); [Landau original](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0061/LOG_0053.pdf).

## 2. What the real-character sieve proves for a fixed complex twist

Heath-Brown, *A mean value estimate for real character sums*, Theorem 3, printed p. 240, is the outline's displayed zero-density estimate. Corollary 1, p. 237, gives

$$\sum_{\chi\in S(X)}\left|\sum_{n\le N}\mu^2(n)a_n\chi(n)\right|^2
\ll_\varepsilon (XN)^\varepsilon(X+N)\sum_{n\le N}\mu^2(n)|a_n|^2.$$

Here the coefficients $a_n$ may be complex. Substituting $a_n\xi(n)$ therefore gives the same inequality for the polynomials twisted by any Dirichlet character $\xi$, since $|\xi(n)|\le1$. Corollary 2, p. 238, supplies the version without the squarefree coefficient restriction, with the square-product pair sum on its right.

This elementary substitution is a rigorous comparison at the mean-value stage. Theorem 3 itself sums over real primitive characters. Its proof in §11, pp. 272–274, also uses a zero detector and the fourth-moment theorem. Consequently its displayed exponent for a general complex family $\xi\chi$ requires a separate analytic argument. The outline's formal deduction has such a separate route at a weaker exponent: `New.sum_sq_thetaSeries_jacobiSym_le`, lines 536–573, accepts arbitrary coefficients of absolute value at most one; the detector, averaging and finite-character union culminate in `New.zero_density_quadTwist`, lines 732–785, at the pinned revision. This is a citation-scope clarification, not an identified gap in that deduction.

Jutila, *On character sums and class numbers*, Theorem 2, printed p. 193, equation (6), gives the other displayed exponent for $1/2\le\alpha<1$ and $T\ge1$. Its family is defined on p. 192 and includes imprimitive discriminant characters. Restriction to fundamental discriminants gives the real primitive subfamily in the outline.

Sources: [Heath-Brown original](https://matwbn.icm.edu.pl/ksiazki/aa/aa72/aa7234.pdf); [Jutila original](https://matwbn.icm.edu.pl/ksiazki/aa/aa27/aa27116.pdf). Both original sources were supplied in the packet and inspected, including the image-only Jutila theorem.

## 3. Polynomial height for the classical real family

This deduction compares the published estimates. It makes no claim that the formal fixed-height theorem already has a variable-height parameter.

Fix $1/2<\beta<1$, let $H=X^a$ with $a\ge0$, and take the epsilon in the cited estimates sufficiently small. Heath-Brown's exponent of $X$, before that epsilon, is

$$E_H=\frac{3(1-\beta)+a(3-2\beta)}{2-\beta},\qquad
1-E_H=\frac{2\beta-1-a(3-2\beta)}{2-\beta}.$$

Jutila's is

$$E_J=\frac{(1+a)(7-6\beta)}{6-4\beta},\qquad
1-E_J=\frac{2\beta-1-a(7-6\beta)}{6-4\beta}.$$

Thus the respective strict conditions for a power saving, and hence an exceptional count $o(X/\log X)$, are

$$a<\frac{2\beta-1}{3-2\beta}\quad\hbox{and}\quad
a<\frac{2\beta-1}{7-6\beta}.$$

For $\beta=3/4$ these become $a<1/3$ and $a<1/5$. At fixed height the two exponents are $3/5$ and $5/6$, against the outline's elementary $71/72$. At $H=X^{1/4}$ they are $9/10$ and $25/24$, so only the first comparison still supplies a power saving. A fixed finite set of real twists can be accommodated by bounded conductor changes; extending these exact classical rates to all complex twists has not been established here. This is compatible with the existing question deriving a logarithmic-height allowance from the formal detector.

## 4. An explicit Chebyshev constant, with no hidden asymptotic cutoff

Montgomery and Vaughan, Theorem 2.4, p. 46, proves $\psi(x)\asymp x$; the displayed proof on p. 48 has upper bound $2(\log2)x+O((\log x)^2)$. This source does not print the precise all-$x$ constant $6$ used at TeX line 1055. An elementary all-$x$ derivation supplies it.

For every positive integer $n$, Legendre's formula gives

$$v_p\binom{2n}{n}=\sum_{j\ge1}\left(\left\lfloor\frac{2n}{p^j}\right\rfloor-2\left\lfloor\frac n{p^j}\right\rfloor\right).$$

Each summand is nonnegative, and it equals one whenever $n<p^j\le2n$. Hence

$$\psi(2n)-\psi(n)\le\log\binom{2n}{n}\le2n\log2.$$

Summing over $n=1,2,\ldots,2^{k-1}$ restricted to powers of two gives

$$\psi(2^k)\le(2^{k+1}-2)\log2.$$

For $2^{k-1}<x\le2^k$, monotonicity yields $\psi(x)<4(\log2)x<6x$. The endpoint $x=1$ is immediate. This proves the outline's numerical input for all real $x\ge1$. In its one-sided interpolation calculation, $\lambda\le2\Lambda$ even gives $R(y)\le R(\lfloor y\rfloor)+8\log2/y$ for $y\ge2$.

Erdős, *Beweis eines Satzes von Tschebyschef*, §§1–2, pp. 194–195, supplies the prime-product/divisibility model; §3, p. 196, adds the cancellation needed for the full Bertrand argument. The outline needs the initial binomial comparison. The lift to algebraic norms and Gram determinants is its own subsequent argument.

Sources: [author-hosted Chapter 2](https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/06.0_pp_35_75_The_elementary_theory_of_arithmetic_functions.pdf); [Erdős original](https://acta.bibl.u-szeged.hu/13396/1/math_005_194-198.pdf).

## 5. The constant in the weighted prime ramp

Theorem 2.7(a), p. 50, in Montgomery and Vaughan gives only $\sum_{n\le y}\Lambda(n)/n=\log y+O(1)$. The coefficient of $n$ in the appendix needs the limiting constant as well. The fixed-modulus prime number theorem supplies a convergent error integral. Partial summation then establishes existence of the constants in

$$\sum_{n\le y}\frac{\Lambda(n)}n-\log y\longrightarrow C_0,
\qquad
\sum_{n\le y}\frac{\chi_4(n)\Lambda(n)}n\longrightarrow C_4.$$

For $s>0$, Abelian passage to $s\downarrow0$ and the Euler-product logarithmic derivatives identify

$$-\frac{\zeta'}\zeta(1+s)=\frac1s-\gamma+O(s),\qquad
-\frac{L'}L(1+s,\chi_4)\longrightarrow-\frac{L'}L(1,\chi_4),$$

so $C_0=-\gamma$ and $C_4=-L'(1,\chi_4)/L(1,\chi_4)$. Therefore, for $\lambda=\Lambda(1-\chi_4)$,

$$B(y)=\sum_{n\le y}\frac{\lambda(n)}n
=\log y-\gamma+\frac{L'}L(1,\chi_4)+o(1).$$

Combining $\sum_{n\le y}\lambda(n)=y+o(y)$ with the exact identity $\mathrm{ramp}(n)=nB(n)-\sum_{k\le n}\lambda(k)$ gives the printed linear coefficient, including its $-1$. This supplies the detailed bridge omitted by the unspecific Davenport citation at TeX line 1302.

For the needed fixed-modulus count estimates, the verified source is Montgomery and Vaughan, Theorem 11.16, p. 378, equations (11.23)–(11.24), and Corollaries 11.18–11.19, pp. 380–381. The latter also give the stronger Siegel–Walfisz uniformity. The outline fixes its moduli; a fixed exceptional zero can be kept separately, since its tail is a constant times $y^{\beta_1-1}$ and beats every inverse logarithm.

Source: [author-hosted Chapter 11](https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/15.0_pp_358_396_Primes_in_arithmetic_progressions_II.pdf).

## 6. Two limits of the evidence

The third edition of Davenport was not obtained in full. The cited chapter/equation labels are retained as printed and marked unverified at the edition level. Primary Springer metadata distinguishes the 2000 third edition, ISBN 9780387950976, from the commonly retrieved 1980 second edition. Checked alternative results are supplied where available; they do not certify the printed third-edition page numbers.

At fixed height, the usual zero-counting formula with error $O(\log(qH))$ supports an $O_H(\log q)$ count. The displayed main term and error have the same order as $q$ grows with $H$ fixed. Accordingly, the current annotation's assertion that the count grows like $\log d$ is stronger than this citation establishes. Its replacement uses the upper bound and lets the zero-density estimate carry the existence argument. Montgomery and Vaughan, Theorem 10.17, p. 351, independently provides the required unit-height upper bound. The original outline already qualifies the first fixed-height assertion as an expectation, although its later sentence uses stronger growth language.

Source: [author-hosted Chapter 10](https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/14.0_pp_326_357_Analytic_properties_of_the_zeta_function_and_L-functions.pdf).

## Reproduction

Run `python calculations/analytic_checks.py`. Its stored output gives exact rational exponent comparisons and finite integer checks of the binomial valuation argument for $1\le n\le512$. The arguments above establish the all-parameter claims. The calculations do not compile or replay Lean.
