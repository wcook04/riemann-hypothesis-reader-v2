# Independent mathematical review of the CM valuation census

**Verdict.** The selected half-period, normalized parameter, exact polynomial
identification, and local-prime calculation are sound. One substantive field
correction is necessary: the normalized invariant \(g_3\) lies in a genuine
quadratic extension of \(F=\mathbb Q(j)=\mathbb Q(U)\), and also lies outside the
maximal-order Hilbert class field in the principal embedding. The calculated
valuations remain correct when described as the common values at extensions of
each prime of \(F\). Both of the explicit local counting conventions below
recover the historically reported percentage after rounding.

Reviewed files: `build_weber_model.py`, `cm-9239-weber-model.json`,
`local_census.py`, `universal_cm_derivatives.py`,
`verify_norms_and_summarise.py`, and `complete-census.json` in `calculations/`.
This review checks the mathematical identification and interpretation. It does
not repeat the root agent's separate verification of all 84,000 finite local
valuations and 1,390 Hensel certificates, or the census agent's 1,200 exact
resultant comparisons.

## 1. The mod-2 test selects the required CM half-period

For a reduced form \((a,b,c)\) of discriminant \(-9239\), put
\(\tau=(-b+\sqrt{-9239})/(2a)\) and
\(\alpha=(1+\sqrt{-9239})/2\). On the lattice with basis \((1,\tau)\),

\[
\alpha=(b+1)/2+a\tau,\qquad
\alpha\tau=-c+(1-b)\tau/2.
\]

Consequently the code's matrix
\(M=\left(\begin{smallmatrix}(b+1)/2&-c\\a&(1-b)/2\end{smallmatrix}\right)\)
is exactly multiplication by \(\alpha\) on the 2-torsion coordinates.
Since \(9239\equiv7\pmod8\), its trace is 1 and its determinant is even.
Thus \(M^2=M\) over \(\mathbb F_2\), with one-dimensional 0- and
1-eigenspaces. There is a unique nonzero vector \(w=(r,s)\) outside both.
The tests \(Mw\ne0\) and \(Mw\ne w\) are precisely
\(\alpha t_0\notin\Lambda\) and \(\bar\alpha t_0\notin\Lambda\), where
\(t_0=(r+s\tau)/2\) and \(\bar\alpha=1-\alpha\). There is no arbitrary
choice among the three half-periods.

## 2. The direct Weierstrass formula fixes the normalization

Write \(e=\wp(t_0)\), \(B=3e^2-g_{2,\mathrm{raw}}/4\), and choose
\(c_0^4=B\). The half-period is a simple root of the nonsingular cubic, so
\(B\ne0\). Scaling the lattice by \(c_0\) gives
\(\wp''(c_0t_0)=2\). Define \(A=12e/c_0^2\) and
\(U=144e^2/B-64\). The half-period equation
\(4e^3-g_{2,\mathrm{raw}}e-g_{3,\mathrm{raw}}=0\) gives exactly

\[
A^2=U+64,\quad g_2=(U+16)/12,\quad
g_3=A(8-U)/216,\quad \Delta=U,\quad
j=(U+16)^3/U.
\]

This is an algebraic proof of the constants, including the factor 216 and the
sign of \(8-U\). The revised model script defines its analytic roots by this
direct formula. Its three eta quotients are supplementary interval checks, so
the factor-selection proof does not depend on an unproved eta branch identity.
Changing the fourth root \(c_0\) changes the relevant coefficients only by
roots of unity and does not affect their nonarchimedean valuations.

## 3. Exact composition and cofactor exclusion certify the polynomial

Rounding the interval product of 139 roots to integer coefficients merely
proposes \(H_U\). The completed certificate then verifies the exact identity

\[
H_U(X)Q(X)=X^{139}H_j((X+16)^3/X).
\]

Each selected analytic root is an exact root of the right-hand side by the
CM class-polynomial theorem and the preceding algebraic identity. The 8192-bit
interval evaluations of \(Q\) exclude zero on **every** selected root ball.
Therefore each is an exact root of \(H_U\). Pairwise disjoint root balls and
degree 139 account for the entire polynomial. This argument avoids assuming
that the proposed rounded coefficients were already known to be correct.

The corresponding \(j\)-invariant has degree 139. As \(j\in\mathbb Q(U)\)
and \(H_U\) has degree 139, \(H_U\) is irreducible and
\(F=\mathbb Q(U)=\mathbb Q(j)\). Its constant term is 1, so \(U\) is a
global algebraic unit. The calculation therefore has the required good
discriminant normalization at all sampled primes.

## 4. The invariant field requires an actual quadratic extension

The independent integer-arithmetic certificate `normalisation-field-check.json`
verifies

\[
N_{F/\mathbb Q}(U+64)=-H_U(-64)=9239\,S^2,
\qquad S\in\mathbb Z,\quad9239\nmid S.
\]

The exact integer \(S\) is recorded in that file; the reproducible script
`check_normalisation_field.py` checks the identity using only Horner evaluation
and integer square root. Since the norm has odd 9239-adic valuation, \(U+64\)
is not a square in \(F\). Thus \(A\notin F\), and the nonzero rational factor
\((8-U)/216\) implies \(g_3\notin F\). The model is defined over
\(L=F(A)\), with \([L:F]=2\).

At the principal embedding, \(\tau=(-1+\sqrt{-9239})/2\), \(t_0=1/2\),
and the lattice is stable under conjugation. Thus \(U\) is real, and the
certified negative interval near zero gives \(U+64>0\). Both possible values
of \(A\), and hence \(g_3\), are real. The maximal-order Hilbert class field
is \(H=F(\sqrt{-9239})\), with \(H\cap\mathbb R=F\). Consequently these
normalized invariants do not belong to \(H\) either. No assertion is made
about larger-conductor ring class fields.

For odd \(n\), weighted homogeneity of the universal derivative gives

\[
t^{(n)}(0)=g_3^{\epsilon_n}P_n(U),\qquad
\epsilon_n\equiv(n-1)/2\pmod2,
\]

because each monomial \(g_2^a g_3^b\) satisfies
\(2a+3b=(n-1)/2\). For every prime \(\mathfrak P\) of \(F\) over \(p\)
and every extension \(\widetilde{\mathfrak P}\) to \(L\), normalize
\(v(p)=1\). Then

\[
v_{\widetilde{\mathfrak P}}(t^{(n)}(0))
=v_{\mathfrak P}(P_n(U))+
\frac{\epsilon_n}{2}v_{\mathfrak P}(g_3^2).
\]

This value is independent of the extension. Every sampled valuation of
\(g_3^2\) is even, justifying the integer halving in the code; no local square
root is needed. Minima and embedding-weighted averages agree whether taken in
\(F\) with these values or in \(L\). Unweighted prime-ideal counts must be
labelled as counts of primes of \(F\), since splitting in \(L/F\) could
change their multiplicities.

## 5. The local roots identify actual primes and have sufficient precision

For each sampled inert prime, the ring used is
\(\mathbb Z/p^N[T]/(T^2-c)\), with \(c\) a quadratic nonresidue. It is the
truncation of the unramified quadratic extension; the valuation of
\(a+bT\) is \(\min(v_p(a),v_p(b))\). Recursive residue-disc separation
handles repeated reductions of \(H_U\) without assuming a maximal power
basis.

Every one of the 139 returned approximations is tested against the original
integer polynomial. If \(r=v(H_U(x))\) and \(d=v(H_U'(x))\), the recorded
inequalities \(r>2d\) and \(r-d\ge100\) certify a unique root congruent to
\(x\pmod{p^{100}}\). The roots are distinct modulo \(p^{100}\), so all 139
roots have been found in the unramified quadratic field. Frobenius acts by
\((a,b)\mapsto(a,-b)\); its one singleton and 69 pairs identify exactly
70 primes of \(F\), with residue degrees 1 and 2. Repeated roots modulo
\(p\) do not represent unaccounted ramification.

All polynomial evaluations used for finite derivative valuations are nonzero
below precision 100, and rational denominator valuations are subtracted
explicitly. Consequently the recorded values are exact, not lower bounds.
The separate resultant comparisons check the complete residue-degree-weighted
sums as well.

## 6. Percentage statements must retain their populations

Across the ten inert primes and 120 nonzero odd orders through 241, all 84,000
local valuations satisfy the floor bound. The minimum equals the floor for
1199/1200 pairs (99.9167%); the residue-degree-weighted average equals it for
926/1200 pairs (77.1667%). The sole minimum exception is \((p,n)=(23,11)\):
floor 0, minimum 1, maximum 2, average \(202/139\). Restricting to \(p\le n\)
gives minimum equality for all 991 pairs and average equality for 840/991.

The universal zero \(n=3\) has valuation \(+\infty\), so contributes no
equalities with a finite floor. Including this order gives the following
two valid, distinct local statistics:

| Population, all 121 odd orders | Equalities / total | Percentage |
|---|---:|---:|
| Prime ideals of \(F\), equal weight | 81,808 / 84,700 | 96.585596…% |
| Local embeddings, residue-degree weight | 162,476 / 168,190 | 96.602652…% |

Both round to **96.6%**. Thus the rounded historical number is reproducible
under either stated local convention; the old text alone does not determine
which was intended. Neither number is the minimum-equality rate or the
average-equality rate. The edited prose and data tables should state those
distinctions rather than rejecting the historical number.
