# Appendix: proofs and the scope of the calculations

The formulas here are ordinary mathematical derivations for the notes. The finite computations check their inputs and examples. They do not supply a new Lean formalisation or a build of the full project.

## 1. The same family is needed on both sides

Let $h\ge0$, $\mathcal E=fa(\log b)^4$, $D>0$, and $D/2\le n\le D$. The upper bound supplied by short integral forms and Hadamard is

$$c=n(h-m\,\mathrm{rem}+\mathcal E).$$

The lower estimate is applied to this same family and its same index:

$$D(h-3\mathcal E)\le c+2\delta,\qquad \delta\ge0.$$

Substitution and collection of the remainder term give

$$nm\,\mathrm{rem}\le(n-D)h+(n+3D)\mathcal E+2\delta.$$

Since $(n-D)h\le0$, division by $n>0$ gives

$$m\,\mathrm{rem}\le
\left(1+\frac{3D}{n}\right)\mathcal E+\frac{2\delta}{n}
\le7\mathcal E+\frac{4\delta}{D}.$$

No numerical value of $h$ is required. Equality $n=D$ is also unnecessary. The stronger hypothesis $n\ge(1-4/b^2)D$ has already been used by the lower-bound theorem to complete the family and compare its volume with the full target space. Only half rank is needed in this last division.

Keeping $\rho=n/D$ and inserting

$$\delta\le10D\log(1+2b^2)\,fa(\log b)^3$$

gives the coefficient

$$1+\frac3\rho+
\frac{20\log(1+2b^2)}{\rho\log b}.$$

It tends to $44$ as $b\to\infty$ and $\rho\to1$. This is the consequence of the displayed $3\mathcal E$ lower bound. The sharper $42500/999$ coefficient discussed in Steps 8–9 comes from retaining stronger constants before this simplification; it should not be presented as a consequence of the already weakened inequality.

The pinned formal proof first uses $n(h+\mathcal E)\le D(h+\mathcal E)$ and obtains $8\mathcal E+4\delta/D$ at half rank. Both bounds are absorbed by the extra $\log b$ in the final allowance at the prescribed scales.

The selected vectors must remain translated images of short integral source forms. If $C$ spans the source space $S$ and $T$ is the translation set, then

$$\operatorname{span}\bigcup_{g\in T}g\mathfrak p(C)
=\sum_{g\in T}g\mathfrak p(S).$$

A basis chosen from that union retains its source integrality and individual bound at every conjugate. An arbitrary basis of the resulting span would require a fresh bound for its linear-combination coefficients. Source: adapted A.5, full TeX lines 4343–4381; pinned declaration New.star_inequality and its family selection.

## 2. The Hadamard excess has a certified visible-change scale

The exact A.4 computation supplies the derivative coefficients, the invertible first-lift matrix, and the commuting convolution matrices. In their common Fourier basis put

$$\mu_k>0,\qquad
a_{ik}=\frac16\sum_{j=0}^2
\frac{|\ell_{25+2j+2i}(k)|^2}{(25+2j)!}>0.$$

Writing $t=m-1$ and $d_i(t)=\sum_k a_{ik}\mu_k^t$, the excess is

$$L(t)=3\sum_i\log d_i(t)-\log H_1-3t\log\det\Pi.$$

For $p_{ik}(t)=a_{ik}\mu_k^t/d_i(t)$,

$$
\frac{d^2}{dt^2}\log d_i(t)
=\sum_k p_{ik}(t)(\log\mu_k)^2
-\left(\sum_kp_{ik}(t)\log\mu_k\right)^2.
$$

This is a variance. The exact computation proves that the weights are positive and that the eigenvalues are not all equal. Thus $L''(t)>0$.

To avoid subtracting huge common logarithms, the fresh script uses

$$p_{ik}=a_{ik}/\sum_j a_{ij},\qquad
\lambda_k=\log(\mu_k/\mu_0),$$

$$L(t)-L(0)=
3\sum_i\log\left(\sum_kp_{ik}e^{t\lambda_k}\right)
-3t\sum_k\lambda_k.$$

At 512-bit precision, interval arithmetic proves the following strict enclosures. The decimal summaries below have been shortened from the full ball outputs.

| Quantity | Certified consequence |
| --- | --- |
| $L'(0)$ | Positive; approximately $1.65836115914812\cdot10^{-46}$ |
| $L(2)-2L(1)+L(0)$ | Between $2.74\cdot10^{-44}$ and $2.75\cdot10^{-44}$ |
| $L(10^{21})-L(0)$ | Between $0.01383$ and $0.01384$ |
| $L(2\cdot10^{21})-L(0)$ | Between $0.05573$ and $0.05574$ |
| Limiting slope | Approximately $6.72802685726596419\cdot10^{-22}$ |

The positive initial derivative and strict convexity imply that $L$ is increasing for $t\ge0$. The first increase by $0.05$ therefore occurs between $10^{21}$ and $2\cdot10^{21}$ further lifts. This also bounds the first integer lift at which that threshold is exceeded, using the same two integer endpoints. The limiting slope alone would not justify this timescale: early change is governed by the small variance.

Every $a_{ik}>0$ also gives $\log d_i(t)=t\log\mu_{\max}+O(1)$, hence the limiting slope

$$3\log(\mu_{\max}^3/\det\Pi)>0.$$

Source and executable evidence: calculations/appendix/a3a4/a4_chain.py and a4_chain.json; calculations/appendix/appendix_extra_checks.py and its text/JSON outputs. The latter uses the exact coefficient output of the independently rerun former calculation and records its SHA-256.

## 3. The class weight occurs at two distinct operations

For the diagnostic derivative order one, $\tau_1(c)=1$ in each of the three classes, so $M_1=\frac12J$. For $e_0=(1,0,0)$,

$$
e_0\longmapsto(1/2,1/2,1/2)
\longmapsto(3/4,3/4,3/4).
$$

The terminal class norm is $\frac12\sum_c|u(c)|^2$. Its values are $1/2$, $3/8$ and $27/32$. Each matrix multiplication includes the convolution's class weight. The terminal norm includes its own factor only once. This example lies outside the retained derivative orders $25,27$ used by A.4.

All columns of $M_1$ coincide, so its rank is one. Positive vector norms do not supply independence of a family. For the actual A.4 construction, invertibility of the square first-lift matrix gives

$$
G_m=X^*\operatorname{diag}(\Pi^{m-1},\Pi^{m-1},\Pi^{m-1})X,
\qquad
H_m=H_1(\det\Pi)^{3(m-1)}.
$$

The terminal factor $1/2$ is absorbed into the initial row scaling $(2d!)^{-1/2}$. Reapplying it as an extra factor at every lift would change this determinant identity.

## 4. Eta products and the complete class average

For a shape $\tau$ with $y=\operatorname{Im}\tau>0$, put $r=e^{-2\pi y}$. After retaining $N$ product factors,

$$
\left|\sum_{n>N}\log|1-e^{2\pi in\tau}|\right|
\le\sum_{n>N}\sum_{j\ge1}\frac{r^{nj}}j
\le\frac{r^{N+1}}{(1-r)(1-r^{N+1})}.
$$

The first inequality follows from the absolutely convergent logarithm series. The second uses $1/j\le1$, sums in $j$, and then bounds $1-r^n$ below by $1-r^{N+1}$ before summing in $n$.

The three reduced shapes for discriminant $-23$ have $(a,b)=(1,1),(2,1),(2,-1)$ and $y=\sqrt{23}/(2a)$. With $K_c=\log(\sqrt{y_c}|\eta(\tau_c)|^2)$, the complete class sum gives

$$
\frac{L'}{L}(1,\chi_{23})
=\gamma-\log2-\frac12\log23-\frac23\sum_cK_c.
$$

The independent Gamma expression is

$$
\gamma+\log(2\pi)-\frac13
\sum_{a=1}^{22}\chi_{23}(a)\log\Gamma(a/23).
$$

The fresh calculation encloses both at 512-bit precision, using 60 eta factors and the explicit tail bound. Both lie inside

$$
-0.42212094803844732551171339319209
<L'/L(1,\chi_{23})<
-0.42212094803844732551171339319208.
$$

Replacing the average by the principal class changes the expression for the logarithmic derivative by $0.3749327658\ldots$. Changing the size observable to the principal embedding changes its slope from $5.8763319928\ldots$ to $8.5577680844\ldots$. These are different operations and are reported separately.

The general limit formula was checked in C. L. Siegel, On Advanced Analytic Number Theory, Chapter I, §1, Theorem 1, printed p.13; see the [TIFR primary text](https://mathweb.tifr.res.in/Documents/Publications/Lectures/tifr23.pdf). The precise three-class substitution is the derivation of the supplied appendix, checked here with independent interval evaluations.

## 5. Factorial denominators in the first-shift determinant

For a matrix of size $s\ge1$, the path product simplifies to

$$
\det(A_{5+4i+4j})_{i,j<s}
=(-1)^s\prod_{i=0}^{s-1}(4i+2)!(4i+3)!.
$$

Its squared Gaussian determinant is the square of this product divided by $\prod_{i=0}^{s-1}(4i+5)!$. For $s\ge2$, cancellation of the earlier denominator factorials leaves an integer times

$$
\frac{(4s-2)(4s-2)!(4s-1)!}{(4s)(4s+1)}.
$$

Every composite integer $n\ge6$ divides $(n-2)!$: for unequal proper factors, both occur in the factorial; for $n=t^2$, $t\ge3$, use the distinct factors $t$ and $2t$. Thus $4s$ cancels. A composite $4s+1$ also cancels. If $4s+1$ is prime, no numerator factor contains it. Since $H_1=6/5$, the reduced denominator is $4s+1$ when this number is prime, and one otherwise. Exact fraction arithmetic independently checks sizes one through one hundred.

## 6. Provenance of the all-shift argument that follows

The following full argument is retained from the supplied round-4 appendix return, notes/A2-TWO-ADIC.md, and has been reviewed against the exact recurrence and modular reductions. This return reruns its 56 finite size/shift checks. The all-size proof, rather than those finite cases, justifies the universal statement. Its general Hankel/orthogonal-polynomial method is compared with Krattenthaler's Theorems 11–13, pp.20–21.


---

# Every shifted lemniscatic Hankel determinant: its exact power of 2

Let $A_n=\operatorname{sl}^{(n)}(0)$, with $\operatorname{sl}''=-2\operatorname{sl}^3$, $\operatorname{sl}(0)=0$ and $\operatorname{sl}'(0)=1$. For $s\ge1$ and $\ell\ge0$, put

$$
D_{s,\ell}=\det(A_{4\ell+1+4i+4j})_{0\le i,j<s}.
$$

The finite path calculation in A.2 shows that this determinant is nonzero and has sign $(-1)^{s\ell}$. We prove

$$
v_2(D_{s,\ell})
=2s\ell+3s(s-1)+2\sum_{j=1}^{s-1}(s-j)v_2(j),
$$

and, for this exponent $e$,

$$
\frac{D_{s,\ell}}{2^e}\equiv1\pmod4.
$$

The second congruence uses the signed determinant. It concerns an odd integer, which may be negative. These are deductions from the recurrence, with no novelty claim and no new Lean formalisation.

## 1. Integral moments after dividing by $4^k$

Write

$$
\mu_k=(-1)^kA_{4k+1},\qquad
\nu_k=\frac{\mu_k}{4^k},\qquad
\gamma_h=h^2(4h^2-1),\quad \gamma_0=0.
$$

Each Dyck path of length $2k$ has $k$ descents. Dividing its weights $\alpha_h=4\gamma_h$ by 4 at every descent shows that $\nu_k$ is an integer, equal to the Dyck-path moment with descent weight $\gamma_h$.

Pair consecutive steps. At height $2j$, an up-down pair has weight $\gamma_{2j+1}$, a down-up pair has weight $\gamma_{2j}$, two up-steps have weight 1, and two down-steps have weight $\gamma_{2j}\gamma_{2j-1}$. The paired paths give an integral tridiagonal matrix $T$, indexed from zero, with

$$
b_j=T_{j,j}=\gamma_{2j}+\gamma_{2j+1},\qquad
T_{j+1,j}=1,\qquad
T_{j-1,j}=\lambda_j=\gamma_{2j-1}\gamma_{2j}.
$$

Every power applied to a finitely supported vector remains finitely supported, and the path expansion gives $\nu_k=(T^k)_{0,0}$.

## 2. The shifted block identity

Set $h_0=1$ and $h_j=\lambda_1\cdots\lambda_j$. On finitely supported vectors use the pairing

$$
\langle e_i,e_j\rangle=\delta_{ij}h_i.
$$

It makes $T$ symmetric, since $h_j=\lambda_jh_{j-1}$. Define the monic polynomials

$$
P_0=1,\qquad P_1=x-b_0,\qquad
P_{j+1}=(x-b_j)P_j-\lambda_jP_{j-1}.
$$

Induction gives $P_j(T)e_0=e_j$. For the linear functional $\mathcal L(x^k)=\nu_k$, symmetry gives

$$
\mathcal L(x^\ell P_iP_j)
=\langle e_i,T^\ell e_j\rangle
=h_i(T^\ell)_{i,j}.
$$

Changing from monomials to the monic basis $P_0,\ldots,P_{s-1}$ has determinant 1. Thus

$$
\det(\nu_{\ell+i+j})_{i,j<s}
=\left(\prod_{j=1}^{s-1}\lambda_j^{\,s-j}\right)
  \det\bigl((T^\ell)_{i,j}\bigr)_{i,j<s}.
$$

This is an integer identity for every shift. The matrix on the right is the leading block of the power of the full tridiagonal matrix; it is generally different from the power of its leading block. A finite truncation of size $s+\ell$ suffices to compute that block.

## 3. Reduction modulo 2 and modulo 4

For odd $h$, $\gamma_h\equiv3\pmod4$. For even $h$, $\gamma_h\equiv0\pmod4$. Hence $b_j\equiv3\pmod4$ and every superdiagonal coefficient $\lambda_j$ is divisible by 4. If $S$ is the lower shift matrix, then

$$
T\equiv3I+S\pmod4.
$$

Its $\ell$-th power is lower triangular modulo 4 with diagonal entries $3^\ell$. Consequently

$$
\det\bigl((T^\ell)_{i,j}\bigr)_{i,j<s}\equiv3^{s\ell}\pmod4.
$$

In particular, this determinant is odd. Also

$$
v_2(\lambda_j)=2+2v_2(j).
$$

Removing the factors $4^{\ell+i+j}$ from the rows and columns of the moment matrix gives

$$
\det(\mu_{\ell+i+j})_{i,j<s}
=4^{s\ell+s(s-1)}\det(\nu_{\ell+i+j})_{i,j<s}.
$$

Its valuation is therefore

$$
2s\ell+2s(s-1)
 +\sum_{j=1}^{s-1}(s-j)\bigl(2+2v_2(j)\bigr),
$$

which is the asserted formula.

For the odd-part congruence, write $j=2^r j_0$, with $j_0$ odd. The odd part of $\gamma_{2j}$ is

$$
\frac{\gamma_{2j}}{2^{2+2r}}=j_0^2(16j^2-1)\equiv3\pmod4.
$$

The other factor $\gamma_{2j-1}$ is also 3 modulo 4. Thus the odd part of each $\lambda_j$ is 1 modulo 4. The shifted block identity shows that the odd part of the positive determinant $\det(\mu_{\ell+i+j})$ is $3^{s\ell}$ modulo 4. Finally

$$
D_{s,\ell}=(-1)^{s\ell}\det(\mu_{\ell+i+j})_{i,j<s},
$$

so its signed odd part is $(-3)^{s\ell}\equiv1\pmod4$, as required.

## 4. The eight-row examples

For $s=8$,

$$
\sum_{j=1}^{7}(8-j)v_2(j)=16,\qquad
v_2(D_{8,\ell})=16\ell+200.
$$

The shifts $\ell=1,25,125$, corresponding to $a=5,101,501$, give exponents 216, 600 and 2200. These account for the three prime-2 entries of the logarithmic table, each equal to $2v_2(\det X)\log2$. The exact residuals after extracting all primes at most 3000 are recorded separately in the certificate; their residue 3 modulo 4 identifies an inert prime divisor beyond that cutoff in each of the two larger-shift examples.

The supplementary computation checks the formula and odd-part congruence for $1\le s\le8$ and $\ell\in\{0,1,2,3,5,25,125\}$. The proof above applies to all $s\ge1$ and $\ell\ge0$.

For the general Hankel and monic-polynomial method, see C. Krattenthaler, *Advanced determinant calculus*, §2.7, Theorems 11–13, pp. 20–21, [primary text](https://www.mat.univie.ac.at/~slc/s/s42kratt.pdf). The special coefficients and modular reductions here were derived explicitly above.
