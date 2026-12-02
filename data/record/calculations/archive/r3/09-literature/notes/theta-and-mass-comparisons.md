# Automorphic and hermitian sources: evidence and derivations

## Scope and access

This part of the return covers thirteen bibliography keys and fourteen citation occurrences: `cite-022` through `cite-029`, and `cite-031` through `cite-036`. The two uses of Gross, at TeX lines 766 and 826, have separate occurrence records. The source map is in `source-audits/automorphic.json`; its source locators distinguish verified passages from catalogue leads.

Six full primary PDFs were retrieved and read: Borel, Gan–Hanke–Yu, Weil 1964, Weil 1965, Rallis 1984 and Gan–Qiu–Takeda. Each matches the SHA-256 in the packet catalogue. Two further sources have inspected primary excerpts: the indexed text of Kudla's chapter, and public Springer front matter plus a two-page chapter preview for Rallis 1987. The original passages in Jacobowitz, Shimura 1964, Gross, Siegel 1935 and Kudla–Rallis 1994 were not accessible. Earlier private acquisitions described by the catalogue were not present in this packet and have not been treated as available evidence.

The scope correction concerning Kudla–Rallis has separate primary support in Gan–Qiu–Takeda's account. By contrast, the candidate original theorem numbers for Gross, and the candidate pages for the other inaccessible works, remain explicitly unverified. A correct mathematical deduction below is not a substitute for checking a source attribution.

No Lean compilation was run. The cited declarations and their surrounding definitions were read in the pinned source revision. Formula pages in Weil 1965, Gan–Hanke–Yu, Rallis 1984 and Gan–Qiu–Takeda were also inspected as rendered images. The research copies and page images should remain outside the returned ZIP.

## Primary locations

| Key | Checked location | Access basis |
| --- | --- | --- |
| `borel` | §5, Theorem 5.1, p. 19; Numdam PDF p. 16 | [Numdam scan](https://www.numdam.org/article/PMIHES_1963__16__5_0.pdf) |
| `GHY` | (2.2), p. 103; Proposition 2.13, p. 105; (4.1), p. 109; Propositions 4.4–4.5, p. 110 | [Author-hosted PDF](https://web.math.princeton.edu/~jonhanke/Web-02/Mass-Formula-of-Shimura/shimura-mass.pdf); these are its printed page numbers |
| `kudla` | (1.7)–(1.10), pp. 246–247; Definition 1.3 and (1.14), p. 249; caveat p. 250 | [Indexed primary chapter](https://wiki.epfl.ch/waldspurger/documents/1984%20kudla.pdf#page=3); live PDF retrieval failed |
| `weil64` | Introduction pp. 143–144; Chapter I, §10, Theorem 1, p. 157; Chapter III, §41, Theorem 6, p. 193 | [Public scan](https://webhomes.maths.ed.ac.uk/~v1ranick/papers/weil2.pdf) |
| `weil` | §52, Theorem 5, pp. 76–77, including (41) | [Public archive scan](https://archive.ymsc.tsinghua.edu.cn/pacm_download/117/5988-11511_2006_Article_BF02391774.pdf); direct download worked despite the web parser's MIME-type failure |
| `rallis` | Proposition 1.1, pp. 149–150; Remark 1.2, p. 152; Theorem 2.1 and Remark 2.2, p. 160 | [Numdam scan](https://www.numdam.org/item/CM_1984__52_2_139_0.pdf) |
| `rallisLNM` | Introduction, pp. III–VII, especially (2)–(5), pp. IV–V; Chapter 3 opening, pp. 49–50 | [Front matter](https://link.springer.com/content/pdf/bfm:978-3-540-47761-7/1) and [chapter preview](https://page-one.springer.com/pdf/preview/10.1007/BFb0077898) |
| `GQT` | §1.3, (1.1), p. 2; §1.4, p. 2; §1.7, p. 3; Theorem 1.3, pp. 6–7; §11.4, p. 53 | [Pinned arXiv v3](https://arxiv.org/pdf/1207.4709v3) |

Gan–Hanke–Yu's author-hosted file begins on printed p. 101 and ends on p. 131. The packet bibliography gives the published range 103–133. Locators above explicitly use the inspected author-hosted pagination; no bibliographic correction is inferred merely from that difference.

The public Rallis front matter has SHA-256 `885c40754e1020611810551dddf134e5d4a3d9a75daac4bf2dbfb44eeeaa69fb`; the chapter preview has SHA-256 `eec5ad69f308e4768f1446473cba83ce495ca08a3eabee29a248bf6dcf62a44f`. They are different objects from the inaccessible full-book pin.

## Adjoint convention in the seesaw

The outline's line 855 fixes a Hermitian pairing conjugate-linear in its first variable. Consider an integral operator

$$Tf(y)=\int_X K(y,x)f(x)\,dx.$$

Its adjoint is

$$T^*h(x)=\int_Y\overline{K(y,x)}h(y)\,dy.$$

Provided the double integral is integrable, direct substitution gives

$$\langle Tf,h\rangle_Y
=\iint_{Y\times X}\overline{K(y,x)}\,\overline{f(x)}h(y)\,dx\,dy
=\langle f,T^*h\rangle_X.$$

For the same unbarred kernel, the integrand $Kf\bar h$ is the conjugate of this pairing. The seesaw display can retain its form if the reverse theta arrow denotes the adjoint lift, including the conjugate datum. The prose should make that convention explicit. In dimension one the distinction is already visible: $T=i$ and $f=h=1$ give $\langle Tf,h\rangle=-i$ and $\langle f,Th\rangle=i$, while $T^*=-i$ restores the identity.

The pinned generic theorem explicitly constructs the descent as the conjugate of the transposed lift applied to the conjugate input. Its hypotheses are rapid decay of the two inputs. This is the support link added at the seesaw anchor:

- `grh/src/Lib/Weil/DualPair/ThetaLiftConvergence.lean`, [`petersson_lift_eq_petersson_descent`](#lean:New.ThetaKernel.petersson_lift_eq_petersson_descent), lines 539–545.
- The preceding [`integral_mul_lift_eq_integral_mul_lift_swap`](#lean:New.ThetaKernel.integral_mul_lift_eq_integral_mul_lift_swap), lines 521–536, records the absolute-integrability/Fubini step.
- The specialised chain identity remains [`seesaw_identity`](#lean:New.Data.seesaw_identity), `New/UpperBound/Seesaw/SeesawIdentity.lean`, lines 624–628. The revision does not change its quantifier order or fixed scalar.

## Mass, level and the ambient dimension

Let $F=E^+$, let $G$ be definite at the infinite places, and let $K$ be an open compact subgroup of $G(\mathbb A_f)$. Normalise $G(F\otimes\mathbb R)$ and $K$ to have volume one. Write

$$G(F)\backslash G(\mathbb A_f)/K=\{g_i\},\qquad
\Gamma_i=G(F)\cap g_iKg_i^{-1}.$$

The quotient volume is

$$\operatorname{mass}(K)=\sum_i\frac{1}{|\Gamma_i|}.$$

If $K^\prime\subset K$ has finite index $I$, then its volume under the old measure is $1/I$. The Haar measure normalised by $K^\prime$ is therefore $I$ times the old measure. Consequently

$$\operatorname{mass}(K^\prime)=I\operatorname{mass}(K).$$

There is also a finite orbit proof. Over a coarse class with automorphism group $\Gamma$, the refined classes are the orbits of $\Gamma$ on $K/K^\prime$ (with the appropriate conjugation of $\Gamma$). By orbit-stabiliser,

$$\sum_{O\in\Gamma\backslash(K/K^\prime)}\frac{1}{|\Gamma_x|}
=\sum_O\frac{|O|}{|\Gamma|}
=\frac{I}{|\Gamma|}.$$

The corresponding unweighted class-count identity fails. A group of order two acting on three points with orbit sizes one and two gives two refined classes, while the masses change from $1/2$ to $1/2+1=3/2$.

For a coefficient representation $V$, an algebraic modular form satisfies $f(\gamma gk)=\rho(\gamma)f(g)$. Its value at $g_i$ lies in $V^{\Gamma_i}$. Conversely, fixed vectors at the representatives extend by that equivariance; the fixed-vector condition makes the extension well-defined. Thus evaluation gives

$$M(V,K)\simeq\bigoplus_i V^{\Gamma_i}.$$

If the stabilisers at $K^\prime$ are trivial, this yields

$$\dim M(V,K^\prime)=(\dim V)[K:K^\prime]\operatorname{mass}(K).$$

This is the exact starting point for the heuristic in (8.18). The remaining problem is to estimate the sum of logarithms of the three factors as the rank, field, weight and level vary. A bound on the index alone does not settle which term dominates. The declaration [`classAut_lastResidueLevel_eq_bot`](#lean:New.Data.classAut_lastResidueLevel_eq_bot), `New/Reduction/IntegralTargetForms.lean`, lines 50–53, supplies triviality at the final level for every twist. This part of the old note is retained.

### Maximality needed for the unitary mass formula

The pinned unitary setup has an adelic orthonormal frame at the finite places. It also carries Weil data over a field unramified over its maximal real subfield at finite places; see `Lib/Weil/Construction/WeilData.lean`, lines 69–90, and the literature comparison in `Lib/SiegelWeil/Formula/WeilRange.lean`, lines 40–47. These are stronger data than a bare arbitrary hermitian lattice.

Here is the relevant local argument. Let $L=\mathcal O_{E_v}^{\,l}$ with its unimodular hermitian form, and suppose a lattice $L^\prime\supset L$ is integral for the norm. For $x\in L^\prime$, $z\in L$ and $a\in\mathcal O_{E_v}$, subtracting the norms of $x$ and $az$ from the norm of $x+az$ shows that $\operatorname{Tr}_{E_v/F_v}(a h(z,x))$ is integral. The trace pairing on an unramified quadratic extension, or on the split quadratic algebra, is perfect on the integer rings. Hence $h(z,x)$ is integral for every $z\in L$, so $x\in L^\#=L$. Thus $L$ is maximal for norm integrality. This verifies the maximality bridge in this setting; higher level structures are subsequently accounted for by the index formula.

### Normalised theta averages

The same measure calculation explains the normalisation warning at line 884. With $K$ of volume one, the finite theta integral is $\sum_i|\Gamma_i|^{-1}\theta_i$. If instead the whole quotient has volume one, the integral is

$$\frac{\sum_i|\Gamma_i|^{-1}\theta_i}{\operatorname{mass}(K)}.$$

An Eisenstein series normalised using the latter convention carries a mass factor when the former integral is used. The comparison scalar must preserve this distinction. The source audit records the original theorem's convention, rather than declaring two differently normalised expressions identical.

## Operator and determinant comparison

The detailed range comparison and the source-scope correction are given in the questions at (8.27) and the per-occurrence audit. The elementary rank calculation is $r+t=r+5r=6r>2r$. The outline's source rank $r$ should not be confused with the target Witt index denoted $r$ in Gan–Qiu–Takeda: here its $n$ is the outline's $r$, its $m$ is $r+t$, and the auxiliary target is definite, so its Witt index is zero. The pinned generic formula used here is [`inner_product_formula`](#lean:New.SiegelWeil.inner_product_formula), `Lib/SiegelWeil/RallisInner/Doubling.lean`, lines 520–535. It states both integrability and the integral formula, including the target quotient volume. Its definition of clean data is at lines 116–126: either all signs of the source agree, or a Schwartz–Bruhat factor at conjugate-disjoint places has a full-rank support condition at some finite place. This is the precise boundary-orbit hypothesis behind the reader explanation.

The one-lift series is [`exists_hasSum_inner_singleLift`](#lean:New.Data.exists_hasSum_inner_singleLift), `New/Determinant/Norms/AdjointThetaLift.lean`, lines 981–1000. Reading its Gram pairing as an operator identity gives a sum of translation operators multiplied by a nonzero twist-independent scalar and the explicit twist factor. The determinant identity additionally uses the comparison operator and compression; the existing (8.27) note already explains that factorisation and is kept.

For completeness, the trace-to-determinant implication is elementary in characteristic zero. Over an algebraic closure, triangularise a $D$-dimensional operator $A$ and call its diagonal entries $\lambda_i$, repeated with algebraic multiplicity. Then

$$\log\det(1-zA)=\sum_{i=1}^D\log(1-z\lambda_i)
=-\sum_{k\ge1}\frac{\sum_i\lambda_i^k}{k}z^k
=-\sum_{k\ge1}\frac{\operatorname{tr}(A^k)}{k}z^k.$$

This is a formal power-series identity and requires no analytic logarithm or choice of branch. Newton identities show that the first $D$ power traces suffice. In dimension two,

$$\det A=\frac{(\operatorname{tr}A)^2-\operatorname{tr}(A^2)}{2}.$$

The two matrices in the calculation output have equal first traces but different second traces and determinants. Thus the needed trace comparison concerns the Hecke action, including powers, or equivalently the eigensystems with multiplicity. For matched finite partial sums of an operator series, their characteristic polynomials agree; finite-dimensional convergence and continuity then preserve that agreement in the limit. The outline's separate comparisons of good spaces and signatures supply the setting in which this deduction is used. The source read here supporting that distinction is `Lib/Adelic/TraceFormula/CuspidalComparison.lean`, [`trace_eq_of_isCuspidalAt`](#lean:New.trace_eq_of_isCuspidalAt), lines 60–84, with its explicit parameter gaps and cuspidal test-function hypotheses.

## Calculation and validation record

`../calculations/finite_comparisons.py` checks the scalar adjoint example, the two equal-trace matrices and the finite orbit-mass example. Its exact command and output are in the same calculations directory. These checks illustrate the deductions above; they are not tests of the global proof or a Lean build.

The combined return passes the supplied checker; the final validation record is included with the calculations.

The source URLs in the table are the reusable evidence links. Original passage access and version limits remain as stated above.