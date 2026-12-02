# Analytic open items: exact statements and remaining formal work

The mathematical centring identity and the fixed-prime argument admit complete proofs. Their project-level Lean exports remain unelaborated in this return. The separate source candidate `GeneralModulusCore.lean` expresses the Euler-factor calculation over the pinned Mathlib without importing the project's number-field development. Its compilation was stopped by the runtime with signal 9 before any declaration was checked. No new name from that file is registered as a pinned declaration.

## 1. The centring constant, including nonsplit moduli

Let $d$ be an odd prime, $(q,d)=1$, and let $\kappa$ be the quadratic character of conductor $d$. Put

$$P_q(s)=\prod_{p\mid q}(1-p^{-s}),\qquad P_{q,\kappa}(s)=\prod_{p\mid q}(1-\kappa(p)p^{-s}).$$

Write $E_\psi(s)=L(s,\psi)$ for nonprincipal $\psi$ and $E_{\psi_0}(s)=(s-1)L(s,\psi_0)$, with its removable value at $1$. The principal character and its twist satisfy

$$E_{\psi_0}(s)=(s-1)\zeta(s)P_q(s),\qquad E_{\psi_0\kappa}(s)=L(s,\kappa)P_{q,\kappa}(s).$$

Both Euler products are nonzero at $1$. Their logarithmic derivatives give

$$\frac{E'_{\psi_0\kappa}}{E_{\psi_0\kappa}}(1)-\frac{E'_{\psi_0}}{E_{\psi_0}}(1)
=\frac{L'}L(1,\kappa)-\gamma+\sum_{p\mid q}\left(\frac{\kappa(p)}{p-\kappa(p)}-\frac1{p-1}\right)\log p.$$

Splitting the principal term from the definition of $\varphi(q)G_q$ therefore proves the full general-modulus formula

$$G_q(1)=\frac1{\varphi(q)}\left[\frac{L'}L(1,\kappa)-\gamma-1+
\sum_{\psi\ne\psi_0}\left(\frac{L'}L(1,\psi\kappa)-\frac{L'}L(1,\psi)\right)+
\sum_{p\mid q}\left(\frac{\kappa(p)}{p-\kappa(p)}-\frac1{p-1}\right)\log p\right].$$

The last sum vanishes when every $p\mid q$ splits. For an inert prime its summand is $-2p\log p/(p^2-1)$. This gives a useful sign check on the computation and makes explicit why the splitting hypothesis matters. In the edition, $18480\mid q$ and $d\equiv q/2-1\pmod q$ give $d\equiv7\pmod8$ and $-d\equiv1\pmod p$ for every odd $p\mid q$. Quadratic reciprocity therefore supplies the required splitting, including $p=2$. Conjugating and reindexing the finite character sum shows that the displayed constant is real. Thus $\operatorname{Re}G_q(1)=c_d$ for the edition's moduli.

### Formal boundary

The exact pinned definitions are in `grh/src/Lib/General/NumberTheory/ImaginaryQuadraticField.lean`, lines 58–69, and `grh/src/New/Reduction/Zeros/PrimeError.lean`, lines 64–81. The underlying Mathlib Euler-factor identity is `DirichletCharacter.LFunction_changeLevel`, in `Mathlib/NumberTheory/LSeries/DirichletContinuation.lean`, lines 149–161. It holds at $1$ for a nonprincipal inducing character; the regularised principal function must be used for the zeta term. Applying the unregularised change-level formula at the pole would be a mistake.

`GeneralModulusCore.lean` contains a proof candidate for the split case, for any nonprincipal character of prime conductor whose twists are all nonprincipal. Its definitions are the project's two relevant definitions with the quadratic character supplied explicitly. The final project wrapper still has to identify these definitions with the pinned ones, supply the already proved nonprincipal-twist lemma and take real parts. A source-level proof without a successful elaboration is not an upgrade of the reader's `part` ties.

## 2. The fixed-prime statement with the weakest real-axis hypothesis

Fix $0<\beta<1$, $C\ge0$, and one eligible prime $d$. Suppose

$$R(y)\le Cy^{\beta-1}\quad(y\ge Y),\qquad N_d(u)\le N(u)\quad(\beta<u<1).$$

For $\operatorname{Re}s>1$, form

$$F_C(s)=\int_Y^\infty(Cy^{\beta-1}-R(y))y^{-s}\,dy
=\frac C{s-\beta}-\Phi_d(s)+E_Y(s),$$

where $E_Y$ is entire. The integrand is nonnegative. If the convergence boundary $\sigma_c$ were greater than $\beta$, Landau's theorem would force a real singularity there. The point $1$ is regular, so $\beta<\sigma_c<1$. Since all possible poles are simple, positivity would force a strictly positive residue for $F_C$ and hence a negative residue for $\Phi_d$. The residue formula gives instead

$$\operatorname{Res}_{s=u}\Phi_d(s)=\frac{N(u)-N_d(u)}{\varphi(q)u(1-u)}\ge0.$$

It follows that $\Phi_d$ is holomorphic in $\operatorname{Re}s>\beta$, and

$$N(z)=N_d(z)\qquad(\operatorname{Re}z>\beta,\ z\ne1).$$

At a candidate $\rho$ where every twisted factor is nonzero, $N_d(\rho)=0$, so all untwisted factors are nonzero. The fixed-prime criterion therefore needs only multiplicity dominance on the real segment and twist nonvanishing at the candidate. A zero-free box implies both assumptions. The proof permits $C=0$; no division by $C$ is needed.

The pinned `New.IsPolar.landau` uses coefficient $1$ and nonnegative real residues. A coefficient-$C$ wrapper can also be proved by choosing $\beta<\beta'<\operatorname{Re}\rho$ and absorbing $C$ into $y^{\beta'-\beta}$ before applying the fixed-prime proof. This removes no hypothesis at $\rho$, because real multiplicity dominance holds on the smaller segment $(\beta',1)$.

### Boundary points

For a fixed positive coefficient $C$, the real-axis argument gives $|r(\beta+it)|\le C-r(\beta)$ for $t\ne0$ and $r(\beta)\le C$. To force all boundary residues to vanish one needs the bound for every $C>0$, with an allowed $C$-dependent threshold. A single big-$O$ bound at exponent $\beta-1$ does not give this conclusion. This is the distinction retained in the edition's boundary paragraph.

## 3. What a fixed-d remainder estimate implies about GRH

The remainder transform records the difference $N(z)-N_d(z)$. A common zero with equal total multiplicity contributes no pole. Thus the residue argument proves equality of multiplicities in the half-plane before using the separate twist hypothesis. It does not establish an equivalence between the one-sided estimate for one fixed $d$ and GRH for all $7680$ factors.

For example, multiplying both products of entire factors by the same entire function leaves their logarithmic-derivative difference unchanged. The common multiplier can have zeros off the critical line. This is an analytic illustration of what the transform forgets, not a counterexample involving actual Dirichlet $L$-functions. A reverse implication for those actual factors requires a further noncancellation result or the independent zero-free twist condition.

The forward implication from GRH is straightforward. Put

$$B_d(t)=\sum_{\substack{n\le t\\n\equiv1\ (q)}}\Lambda(n)(1-\chi_d(n)),\qquad E_d(t)=B_d(t)-\frac t{\varphi(q)}.$$

Partial summation gives

$$S_d(y)-\frac{\log y}{\varphi(q)}=\int_1^y\frac{E_d(t)}{t^2}\,dt.$$

Since $R(y)\to0$, the centring constant is the limit of the integral. Consequently, whenever the tail is absolutely convergent,

$$R(y)=-\int_y^\infty\frac{E_d(t)}{t^2}\,dt.$$

GRH for the finite family gives $E_d(t)=O_{q,d}(t^{1/2}\log^2t)$ by the classical explicit formula. It follows that $R(y)=O_{q,d}(y^{-1/2}\log^2y)$ and hence the stated eventual one-sided bound for every positive exponent loss. More explicitly, if $|E_d(t)|\le K\sqrt t\log^2t$ for $t\ge Y$, then

$$|R(y)|\le2K y^{-1/2}\bigl((\log y)^2+4\log y+8\bigr)\qquad(y\ge Y).$$

This follows from the exact integral

$$\int_y^\infty t^{-3/2}(\log t)^2\,dt
=2y^{-1/2}\bigl((\log y)^2+4\log y+8\bigr).$$

An explicit threshold for $R(y)\le C y^{-1/2+\varepsilon}$ would follow from an explicit valid pair $(K,Y)$ and a solution of $2K(u^2+4u+8)\le Ce^{\varepsilon u}$. The finite values of $R$ supplied in the packet provide neither the uniform error bound nor its starting point.

## 4. Independent audit of the improved second-moment calculation

The newer explicit-prime certificate retains two separate parameters: the integer averaging cutoff $X$ and the smoothing scale $T=\sqrt{MX}$ for a primitive inducing character of conductor $M$. The source Pólya–Vinogradov estimate holds for arbitrary $X$ (`Lib/Analytic/QuadraticTwist.lean`, lines 357–369); substituting $X=T^2$ at the outset loses a conductor factor in the diagonal term.

Let $a=1/2+e$ and $s=1+e$, with $e>0$, and write $x=p^{-a}$. In the pair expansion, the condition that the odd part of $nm$ be a square has the following exact local factors:

| prime | unrestricted coefficients | coefficients multiplied by the Möbius function |
| --- | --- | --- |
| odd $p$ | $(1+x^2)/(1-x^2)^2$ | $1+x^2$ |
| $p=2$ | $(1-x)^{-2}$ | $(1+x)^2$ |

At every $p\mid M$, both characters vanish unless the corresponding exponents are zero, so the local factor is replaced by $1$. These facts give the conductor-deleted diagonal products used by the certificate. In the off-diagonal part, Pólya–Vinogradov and the Gaussian envelope produce the positive pair sum

$$\zeta_M(s)^2-2\zeta_M(s)\zeta'_M(s),\qquad
\zeta_M(s)=\zeta(s)\prod_{p\mid M}(1-p^{-s}).$$

The Gaussian envelope constant is

$$W_j(a)=\left(\frac{a+j}{2\pi\exp(1)}\right)^{a+j},$$

the square of $\sup_{t>0}t^a t^j\exp(-\pi t^2)$. Thus each theta mean square has the form

$$\sum_{v\le X}|\theta_v(u)|^2\le D X u^{-2e}+O u^{-2-2e}.$$

Minkowski's inequality in the finite-dimensional Euclidean space of the $v$-coordinates, followed by $z=1/(Tu)$, bounds each tail by

$$T^{1+e}\int_0^1z^{e-1}\sqrt{D/M+Oz^2}\,dz.$$

For $d_0,o\ge0$, the function $z\mapsto\sqrt{d_0+oz^2}$ is convex on $[0,1]$. Its endpoint chord yields

$$\int_0^1z^{e-1}\sqrt{d_0+oz^2}\,dz
\le F(d_0,o,e):=\frac{\sqrt{d_0}}e+
\frac{\sqrt{d_0+o}-\sqrt{d_0}}{1+e}.$$

Adding the two tail norms and squaring gives the certificate's constant

$$K_{M,j}(e)=\bigl(F(D/M,O,e)+F(D_\mu/M,O,e)\bigr)^2.$$

The detector also admits smaller elementary boundary constants. If $A$ and $B$ denote the two nonnegative tails, then $|\Gamma_jL|\le2A$, $|M|\le B$, and $2AB\le(A+B)^2/2$. On the right boundary, the decreasing Gaussian sum gives

$$\beta_0=\frac\pi{24},\qquad
\beta_1=\frac\pi{24\sqrt{2\pi\exp(1)}},\qquad |\Psi(2+it)|\le\frac{\beta_j}T.$$

The exact minima on $3/4\le\operatorname{Re}s\le1$, $|\operatorname{Im}s|\le1$ are

$$c_0=\frac1{4\cosh(\pi/2)},\qquad
c_1=\frac1{8\pi\sinh(\pi/2)}.$$

Since the interpolation weight is at least $1/6$ and the right boundary is smaller than the left for $T\ge1$, a zero forces

$$J^2\ge2\left[c_j^{6/5}(T/\beta_j)^{1/5}-\frac{25}4\right].$$

All inequalities in this section were independently checked against the source normalisations. The decimal existence bound is established by the separate interval certificate and its margin output. These estimates supply no explicit good prime and no individual zero count.

For the simpler independently chosen detector threshold $T^r$, any estimate $\sum J^2\le C(\varepsilon)T^{2+\varepsilon}$ gives

$$\#\{v:J_v>T^r\}\le C(\varepsilon)T^{2+\varepsilon-2r}.$$

After $T^2=MX$, the saving in the exponent of $X$ is $r-\varepsilon/2$. The exponent used for the mean square and the exponent used to detect a zero need not be equal. The analytic integrated mean-square theorem and the actual project's export of this consequence remain formal work.

## 5. The Gamma-product bridge and its exact formal inputs

Let $h=h_K$ and $w=e_K$, and put

$$S=\sum_{a=1}^{d-1}\chi_d(a)\log\Gamma(a/d).$$

Lerch's formula gives $S=L'(0,\chi_d)+L(0,\chi_d)\log d$. The class number formula gives $L(0,\chi_d)=2h/w>0$. For the odd quadratic completed function,

$$\Lambda(s)=(d/\pi)^{(s+1)/2}\Gamma((s+1)/2)L(s,\chi_d)=\Lambda(1-s).$$

Its logarithmic derivative, using $\psi(1)=-\gamma$ and $\psi(1/2)=-\gamma-2\log2$, gives

$$\frac{L'}L(0,\chi_d)+\frac{L'}L(1,\chi_d)=\gamma+\log\frac{2\pi}d.$$

It follows that

$$\frac w{2h}S=\gamma+\log(2\pi)-\frac{L'}L(1,\chi_d),$$

and exponentiating gives

$$\pi\prod_{a=1}^{d-1}\Gamma(a/d)^{w\chi_d(a)/(2h)}
=2\pi^2\exp\left(\gamma-\frac{L'}L(1,\chi_d)\right).$$

The factors are positive real numbers. For the prime discriminants in the packet, $w=2$. The remaining formal obligations are the differentiated Hurwitz-zeta formula at zero, the value $L(0)=h$, and the differentiated functional equation for this normalisation. The existing area theorem supplies the exponential side; it does not by itself establish the finite Gamma product. `AnalyticObligations.lean` records these premises without admitted theorems.

## 6. Literature checks

- NIST DLMF, equation (25.11.18), gives the differentiated Hurwitz-zeta formula used in Lerch's calculation: https://dlmf.nist.gov/25.11.E18 .
- NIST DLMF, equation (25.15.5), gives the functional equation for a primitive Dirichlet character; the Gauss-sum constant is independent of the variable: https://dlmf.nist.gov/25.15.E5 . Digamma values are (5.4.12) and (5.4.13): https://dlmf.nist.gov/5.4.E12 and https://dlmf.nist.gov/5.4.E13 .
- B. H. Gross, *On the periods of abelian varieties*, 21 January 2018, Section 3, printed p. 5, gives the class-number and logarithmic-derivative identities in the conventions $w=|\mathcal O_K^\times|$: https://people.math.harvard.edu/~gross/preprints/cs.pdf .
- M. Suzuki, *On variants of Chebyshev's conjecture*, arXiv:2411.07436v3, Section 2.4, Proposition 1, states the nonnegative Mellin-transform boundary theorem; Section 4.3 uses positivity of zero multiplicities to prevent cancellation in a sum of logarithmic derivatives: https://arxiv.org/html/2411.07436v3 . The subtraction of the twisted family in the present problem makes the additional twist condition necessary in this argument.
- Suzuki's publisher correction, published 19 December 2025, concerns production errors in the weighted sum, Theorem 7 equations (29)–(30), the notation in Theorem 8 and equation (63). It does not change Proposition 1: https://doi.org/10.1007/s11139-025-01289-y .

All web references above were opened during this return. Mathematical statements adapted from them are identified by formula, section or page; the new detector and second-moment derivations above follow from the pinned source estimates and elementary inequalities.
