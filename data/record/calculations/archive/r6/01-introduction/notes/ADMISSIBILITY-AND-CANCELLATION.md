# Admissibility and the final cancellation

Revision checked: `72fead102f663d5c7a407964a13dc0cf9d977207`. The calculations below refer to the attached round-6 edition, whose adapted TeX has SHA-256 `3235a6c73601f7fa023333db3b9291825b9a7bd2f5ddb0b02d9c819c11874f56`.

## 1. What the requested smallest admissible cutoff would require

There are three distinct thresholds: the last absorption into (M), the existence of all arithmetic data at a specified cutoff, and the eventual prime-sum estimate after the distant tails have been bounded. The inequalities `log b >= 127`, `log b >= 45` or the new `log b >= 35` concern the first of these.

Put `C=C(P)`, the parameter constant in `New.Parameters.constantBound`. The actual `New.Data` structure requires

\[
10^{12}C\le\log\log b,
\qquad 100\log\log b\le\log x.
\]

Consequently, every admissible integer cutoff satisfies

\[
x\ge \left\lceil\exp(10^{14}C)\right\rceil.
\]

This is a direct consequence of the defining inequalities, rather than an estimate from the asymptotic existence proof. The definition of the constant gives

\[
C=C_{\mathrm{vac}}+(2d+6)+Q+
\left|\gamma-\operatorname{Re}\frac{L'}L(1,\chi_d)\right|
+\sum_{\zeta\text{ primitive of order }Q}
\left|\log|\Phi_Q'(\zeta)|\right|
\ge Q+2d+6,
\]

where `C_vac` is a nonnegative integer. At `Q=18480`, `d=9239`, this yields the exact necessary bounds

\[
\log\log b\ge 36\,964\,000\,000\,000\,000,
\qquad
x\ge\left\lceil
\exp(3\,696\,400\,000\,000\,000\,000)
\right\rceil.
\]

Equivalently, the last exponent is `3.6964 * 10^18`. The exponential is to base `e`. Integer rounding is expressed by the ceiling; no attempt to print this integer is needed. The diagnostic decimal conversion gives `log_10 x >= 1.6053261229071800557... * 10^18`. The decimal conversion is not used in the proof.

**A numerical least admissible cutoff is not determined by the supplied development.** For fixed parameters and exponent it is a well-defined least natural number once the existence property has been specified. However, the supplied proof does not evaluate the constants needed to locate it:

1. `vacuumBoundConst` is chosen from an existence theorem for the integral vacuum, by `P.exists_mul_vacElem_integral_bounded.choose`; it has no numerical value or evaluated bound in this packet.
2. The prime supply for the three auxiliary primes uses `New.exists_prime_modEq_one_log_mem`. This returns an eventual statement for the scale `W`, with no numerical threshold. Its inputs include a fixed modulus and a very large exponent. The proof reduces the real characters to the fixed modulus `M^2`; one should not describe the obstruction as unavoidable Siegel ineffectivity.

The remaining explicit conditions can be laid out, and their elementary thresholds can be evaluated once those two inputs are bounded. Producing an admissible witness would establish a sufficient cutoff. Proving it least would additionally require excluding all smaller candidates. The necessary exponential above does neither of those jobs.

### Source locations

- `grh/src/New/Reduction/Data/AdmissibleData.lean`, lines 46–52: the parameter constant; lines 96–106: the five scale conditions.
- `grh/src/New/Reduction/Data/Magnitudes.lean`, lines 53–72: the proof explicitly records `Q+(2d+6) <= C`.
- `grh/src/New/Derivatives/Vacuum/IntegralVacuum.lean`, lines 277–280: the choice defining the vacuum constant.
- `grh/src/Lib/Analytic/Primes.lean`, lines 132–175 and 385–412: the fixed-modulus reduction and eventual prime-window theorem.
- `grh/src/New/Reduction/Data/Existence.lean`, lines 618–676, 729–795 and 812–924: the large-scale conditions, the pointwise constructor of all data, and the eventual wrapper.

All these files and exact excerpt ranges are hashed in `calculations/check_admissibility_and_cancellation.output.json`.

## 2. A usable sufficient threshold with its two missing constants isolated

Here is a constructive replacement for a spurious numerical minimum. Put

\[
\alpha=\varepsilon/6,\qquad y=\log x,\qquad W=e^{\alpha y},
\qquad n=\left\lfloor\frac{99Qd}{\alpha}\right\rfloor+1.
\]

Write `h_K` for the class number of `Q(sqrt(-d))`, and let `W_0>=1` be any valid threshold for the prime-window theorem with modulus `M=Qd` and exponent `n+7`. Thus, for all `W>=W_0`, each window `[U,U+W]` in the theorem contains the logarithm of a required prime, uniformly over its allowed powers `M^k`.

The formal `IsLargeScale` conditions are exactly

\[
\begin{gathered}
100(6\log W+1)\le y,\qquad10^{12}C\le\log W,\\
2\cdot10^6y\le W,\quad2h_K+2\le W,\quad0<n,\quad n+1\le W,\\
99Qdy\le n\log W,\quad(5184y)^n\le W,\quad7776yn2^n\le W.
\end{gathered}
\]

The choice of `n` supplies the penultimate linear inequality. An explicit sufficient logarithmic cutoff is the maximum of

\[
\begin{split}
Y_1&=\frac{100}{1-100\varepsilon},
&Y_2&=\frac{10^{12}C}{\alpha},\\
Y_3&=\frac2\alpha\log\frac{4\cdot10^6}{\alpha},
&Y_4&=\frac1\alpha\log(2h_K+2),\\
Y_5&=\frac1\alpha\log(n+1),
&Y_6&=\frac{2n}{\alpha}\log\frac{10368n}{\alpha},\\
Y_7&=\frac2\alpha\left(\log\frac{15552n}{\alpha}+n\log2\right),
&Y_8&=\frac1\alpha\log W_0.
\end{split}
\]

For the terms involving exponentials and polynomials, use the elementary implication

\[
B\ge1,\quad t\ge2\log(2B)
\quad\Longrightarrow\quad e^t\ge Bt.
\]

At the lower endpoint this follows from `log(2B)<=2B`; thereafter `e^t/t` is increasing. Apply it with `t=alpha y`, or `t=alpha y/n` for the degree-`n` term. The first endpoint exceeds `1`, as needed for monotonicity. Thus every integer `x>=ceil(exp(max_i Y_i))` supplies the large-scale inequalities and the prime windows, and the pinned construction supplies all remaining data. This is an explicit sufficient formula conditional on numerical bounds for `C` and `W_0`; it is not a least-cutoff formula.

### The baseline `Q=18480`, `d=9239`, `epsilon=1/200`

The class number is `139`. The supplied script verifies this twice by exact arithmetic: it enumerates all 139 reduced primitive positive binary quadratic forms of discriminant `-9239`, and independently obtains

\[
\sum_{a=1}^{9238}a\left(\frac{a}{9239}\right)=-1284221=-9239\cdot139.
\]

Every form is retained in the output. The class-number identifications use the standard reduced-form classification and the odd quadratic character class-number formula; both counts agree exactly.

Here

\[
\alpha=1/1200,
\quad n=20283522336001,
\quad M=170736720,
\quad n+7=20283522336008.
\]

For these fixed values, all elementary large-scale conditions follow from the single inequality

\[
y\ge1.2\cdot10^{15}C.
\]

The script checks this without evaluating a huge exponential. At the smallest permitted value `C=36964`, put `y_0=44356800000000000000`. The logarithms of `2*10^6*y_0`, `2h_K+2` and `n+1` are bounded respectively by `78`, `9` and `42`. The logarithms of the two sparse-set losses are bounded by `72n` and `111+n`; both are smaller than `10^12*36964`. These estimates use only `log 10<3` and `log 2<1`, each proved by a finite lower Taylor bound for the exponential. The relevant differences remain increasing for `y>=y_0`, since `y_0>1200n`.

Hence a sufficient cutoff for all canonical data, with the missing prime input isolated, is

\[
x\ge\left\lceil\exp\left(
\max\{1.2\cdot10^{15}C,\,1200\log W_0\}
\right)\right\rceil.
\]

The bound `4.43568*10^19` for the first term at the floor `C=36964` is an arithmetic comparison inside this sufficient proof. It is not a numerical sufficient cutoff, because the actual `C` and `W_0` remain unevaluated.

## 3. A finite improvement of the final cancellation

Let `L=log b`, `E=faL^4`, and let `theta=n/D` denote the retained rank fraction. Choose the translations supplied by Corollary `cor:B-sharp-rank`. That corollary gives

\[
\theta\ge1-20b^{-4},\qquad
|T|D_X\le2D\bigl(1+\log(2b^4-38)\bigr).
\]

Theorem A(b), together with `dim S<=D_X`, gives

\[
\delta\le4D\bigl(1+\log(2b^4-38)\bigr)faL^3.
\]

This uses the sharper translation count as well as the sharper rank. The value `34` would not follow by improving the rank alone while retaining the older index budget.

The detailed lower bound in the determinant section is

\[
D(h-E-2b)\le c+2\delta.
\]

It applies to this selected family: for `b>=3` the new rank bound implies the older hypothesis `n>=(1-4/b^2)D`. The `2Db` allowance consists of the chain term `Db` and completion bounded by `Db`. In the latter bound the admissible inequalities give `b>=16x_1^2` and `b^2>=8`. Theorem A gives `c=n(h-m rem+E)`. Therefore

\[
\frac{m\,\mathrm{rem}}E
\le1+\frac{1+8(1+\log(2b^4-38))/L+2/(fxL^4)}{\theta}.
\]

The discarded term is `(n-D)h<=0`, so only `h>=0` is used. The coefficient tends to `34`, since the index contribution tends to `32` and the two copies of `E` contribute `2`. This limit is already stated in the base edition's closing section; the finite coefficient below is the new deduction.

For `L>=35`, one has `b=e^L>=1+L>=36`, and hence

\[
\theta\ge1-20/36^4\ge9999/10000.
\]

Also `log(2b^4-38)<=4L+log 2<4L+1`, and `fx>=1`. It follows that

\[
\frac{m\,\mathrm{rem}}E
<1+\frac{33+16/35+2/35^4}{9999/10000}
=\frac{827313631}{24007599}
<35\le L.
\]

The strict final gap is `12952334/24007599`. Thus

\[
m\,\mathrm{rem}<35fa(\log b)^4\le fa(\log b)^5
\]

under the arithmetic admissibility conditions. This is a new finite paper-level deduction from the edition's estimates. The exact arithmetic is checked by the script; no Lean elaboration is asserted for this refinement. It also gives

\[
R(x)\le\frac{35\varphi(Q)(\log b)^5}{m}
+|R(x_1)|+(\log b)|R_1(x_1)|.
\]

The distant-tail arguments and the order of all choices remain those of Section 10. The improved finite coefficient concerns the last comparison; the construction's vastly larger scale requirements still apply.

## 4. Audit of the constants already in the edition

| Coefficient for `m rem/E` | Input retained | Conditions for this estimate | Sufficient `L` for absorption into (M) |
|---|---|---|---|
| 127 | `n>=D/2`, `h>=0`, old index budget | `b>=3` | 127 |
| 128 | Formal route first enlarges `n(h+E)` to `D(h+E)` | Actual formal admissibility | 128 as a sufficient abstract bound |
| 65 | `theta>=63/64`, old index budget | `b>=16` | 65 |
| `39991/891 <45` | Actual rank fraction and logarithmic index count | `L>=45`, `h>=0` | 45 |
| `42500/999 <43` | Keep both `Db` completion and chain terms | `L>=40`, `fx>=1` | 43 |
| `827313631/24007599 <35` | Sharp translate count, sharp rank and both `Db` terms | `L>=35`, `fx>=1` and admissibility | 35 |

The limiting coefficients `44`, `42` and `34` belong respectively to the old full index allowance with the coarsened lower bound, the old index allowance with the two `Db` terms retained, and the sharper translate budget with those two terms retained. They are compatible. The historical file contains earlier statements that derive `45` using a stronger lower bound on `h`; the current edition correctly proves its `45` bound using only `h>=0`.

## Verification scope

`calculations/check_admissibility_and_cancellation.py` uses the Python standard library. Its exact rational and integer assertions all pass. It retains the two class-number calculations, every source excerpt and digest, and the precise distinction between necessary and sufficient cutoffs. It performs no search for actual auxiliary primes and no fresh Lean compilation. The parent return may separately supply Lean checks of some algebraic bridge statements.

## 6. Stronger necessary bound for the chosen scales

The independent addendum `canonical-cutoff-addendum.md` uses the additional upper scale bound from `Existence.lean`, lines 898–906. For the edition's choice $0<\varepsilon\le1/200$ it gives $\log x\ge200(10^{12}C-1)$, hence the baseline $\log x\ge7.3928\cdot10^{18}-200$. This strengthens the necessary bound for those chosen scales; arbitrary formal data retain the universal bound of Section 1 above.
