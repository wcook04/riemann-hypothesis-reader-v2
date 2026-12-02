# Exact obligations for a formal Gamma bridge

For a prime $d\equiv7\pmod8$, write $h=h_K$ and let $\chi_d$ be the primitive quadratic character modulo $d$. All Gamma arguments below are positive. Define the positive real number

$$
P_d=\pi\exp\left(\frac1h\sum_{a=1}^{d-1}\chi_d(a)\log\Gamma(a/d)\right).
$$

The target is

$$
P_d=2\pi^2\exp\left(\gamma-\operatorname{Re}\frac{L'}L(1,\chi_d)\right).
$$

Since $e_K=2$, $P_d$ is the square of the finite Gamma representative in `eq:CS`. Defining it first with real logarithms and the exponential avoids branch choices and separates the analytic identity from the routine conversion to a product of real powers.

## Three analytic inputs

1. **Lerch finite sum.** With $S=\sum_{a=1}^{d-1}\chi_d(a)\log\Gamma(a/d)$, prove
   $$S=L'(0,\chi_d)+L(0,\chi_d)\log d.$$
   This requires the finite Hurwitz decomposition, differentiability at zero and Lerch's derivative formula. The conductor factor must be differentiated. A single theorem about the finite weighted sum would make the later proof short.
2. **Value at zero and nonvanishing.** Prove $L(0,\chi_d)=h>0$. The finite Bernoulli expression gives $L(0)=-d^{-1}\sum a\chi_d(a)$; the class-number identity supplies $h$. Alternatively, use the class-number formula at one and the functional equation. The final bridge also requires nonvanishing at one.
3. **Differentiated odd quadratic functional equation.** Prove
   $$\frac{L'}L(0,\chi_d)+\frac{L'}L(1,\chi_d)=-\log(d/\pi)+\gamma+\log2.$$
   Differentiate the completed function $(d/\pi)^{(s+1)/2}\Gamma((s+1)/2)L(s,\chi_d)$, then use $\psi(1)=-\gamma$ and $\psi(1/2)=-\gamma-2\log2$. A constant root-number factor disappears on logarithmic differentiation. The real quadratic character makes the values and logarithmic derivatives at these real points real.

## Remaining algebra

Let $\ell_j=L'/L(j,\chi_d)$. Dividing the first input by the second gives $S/h=\ell_0+\log d$. The third input gives

$$
\log P_d=\log\pi+S/h
=\log\pi+\gamma+\log2-\log(d/\pi)-\ell_1+\log d
=\log(2\pi^2)+\gamma-\ell_1.
$$

Real exponential and logarithm identities now prove the target. Positivity of $d$, $h$, $\pi$ and all Gamma arguments must accompany the log simplifications. The general-discriminant version replaces $1/h$ by $e_K/(2h)$; the cases $d=3,4$ therefore require their larger unit groups.

## Connection with the existing area theorem

The pinned source `grh/src/Lib/CM/ChowlaSelberg.lean` contains:

- `New.CMLattice.sum_kronecker_terms`, lines 581–628: the sum of the logarithmic area-discriminant terms, with $k=2/\sqrt d$.
- `New.CMLattice.chowla_selberg`, lines 696–755: one finite-prime unit $u$ such that all conjugate lattices satisfy $A_\sigma|\sigma u|^2=2\pi^2\exp(\gamma-\operatorname{Re}\ell_1)/\sqrt d$.

Once the target identity is exported, rewriting its right side gives $A_\sigma|\sigma u|^2=P_d/\sqrt d$. The principal lattice then yields $|\omega u|^2=2P_d/d$, and the existing jet-scale identity yields $\Omega=P_d/(\pi\,\mathrm{rd}_E)$. These are consequences of the same analytic bridge, requiring no replacement of the arithmetic unit construction.

## Verification boundary

A search of the supplied `grh/src` and `grh-compact/src` found the area statements but no exported Lerch derivative or finite Gamma-product identity. The supplied source tree refers to external analytic dependencies, so this search is not evidence that every relevant library lemma is absent. The attached environment check reports that neither `lean` nor `lake` was available. No candidate declaration was presented as compiled, and no formal tie was upgraded on the strength of an uncompiled file.

The classical proof and the interval certificates are complete for their stated purposes. Completing this formal task requires the pinned Lean toolchain and its dependency cache, together with an implementation or identification of the three analytic interfaces above.
