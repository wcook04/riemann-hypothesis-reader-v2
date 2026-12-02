# Optimally weighted theta tails and a prime below $10^{206}$

## Statement and scope

There is a prime $d\equiv9239\pmod{18480}$, $d<10^{206}$, such that

$$L(s,\xi\chi_d)\ne0\qquad(\operatorname{Re}s\ge3/4,\ |\operatorname{Im}s|\le1)$$

for every one of the $3840$ characters $\xi$ modulo $18480$. The proof uses an explicit theta detector, elementary Pólya–Vinogradov estimates and the prime supply of Bennett, Martin, O'Bryant and Rechnitzer. It is a bound obtained by the density method. A separate interval contour certificate identifies $d=9239$ as good for this same box; `calculations/numerical/replay_theta_family.output.json` records its successful 256-bit replay. The individual-prime computation is not used below.

The final refinement normalises the two tails by reciprocal positive weights. For fixed $e$, let

$$J_\ell=\ell A+\ell^{-1}B,\qquad
\ell=\left(\frac{C_B(e)}{C_A(e)}\right)^{1/4}>0.$$

The inequality $2AB\le J_\ell^2/2$ preserves the left detector coefficient $51/100$. Separate weighted Cauchy–Schwarz gives the smaller mean constant $4\sqrt{C_A(e)C_B(e)}/e^2$. The weight is fixed once $e$ is chosen, before $T$ or any conductor scale varies. The original pinned quantity remains $J=A+B$; $J_\ell$ is a new auxiliary quantity introduced only in this paper deduction.

The script `density_certificate_206.py` uses Arb ball arithmetic at 300 bits. It certifies the witness at $X=10^{206}$ and a continuous-parameter envelope excluding every exponent $n\le205$ for the fixed strip $B=128$, the stated exact mean majorants, common parameters $0<e<\min(r,1/10)$ and every positive normalised tail weight. This exclusion allows the more optimistic left coefficient $1/2$ and discards absorption. It does not optimise over strip widths or supply a lower bound for the least good prime. The source hash and complete interval-ledger hash are recorded in the output JSON.

The previous unweighted separate-tail mean gives $10^{207}$; retaining the old mean but sharpening the detector gives $10^{209}$. The $10^{207}$, $10^{214}$, $10^{216}$ and independently rerun $10^{288}$ certificates are preserved comparisons: their programs, numerical outputs and analytic estimates are unchanged. Status paragraphs now identify the subsequently checked qualitative supplement.

## 1. The two tails and their separate mean squares

Fix $j\in\{0,1\}$ and define

$$w_j(t)=t^je^{-\pi t^2},\qquad
\theta_c(u)=u^{1/2}\sum_{n\ge1}c(n)w_j(nu),$$

$$A(c,T)=\int_{1/T}^{\infty}|\theta_c(u)|\frac{du}{u},\qquad
B(c,T)=\int_{1/T}^{\infty}|\theta_{\mu c}(u)|\frac{du}{u},\qquad
J(c,T)=A(c,T)+B(c,T).$$

These are the two summands in the pinned `thetaTailIntegral`, not new truncations. The integrals are finite for bounded coefficients and $T>0$ by Gaussian decay at infinity and the positive lower endpoint.

For $|\alpha(n)|\le1$, set $\alpha_v(n)=\alpha(n)(-v/n^\circ)$, where $n^\circ$ denotes the odd part of $n$. The ordered-pair expansion is

$$\sum_{v\le T^2}|\theta_{\alpha_v}(u)|^2
=u\sum_{n,m\ge1}\alpha(n)\overline{\alpha(m)}w_j(nu)w_j(mu)
\sum_{v\le T^2}\left(\frac{-v}{(nm)^\circ}\right).$$

Both orders $(n,m)$ and $(m,n)$ remain in this sum. The inner sum has modulus at most $T^2$ if $(nm)^\circ$ is a square. Otherwise,

$$\left|\sum_{v\le T^2}\left(\frac{-v}{(nm)^\circ}\right)\right|
\le\sqrt{nm}\bigl(1+\log(nm)\bigr).$$

For completeness, if $m$ is odd and nonsquare, write $k$ for the product of its prime divisors of odd exponent and $E$ for the product of the remaining prime divisors. Then $k>1$, $(\cdot/k)$ is primitive by the Chinese remainder theorem, and

$$\left(\frac n m\right)=\left(\frac n k\right)\sum_{a\mid(n,E)}\mu(a).$$

The [pinned primitive Pólya–Vinogradov bound, lines 87–118](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/Lib/Analytic/PolyaVinogradov.lean#L87-L118) bounds each partial sum after inclusion–exclusion by $\sqrt{k}(1+\log k)$. Since $m\ge kE^2$ and $2^{\omega(E)}\le E$,

$$\left|\sum_{v\le V}\left(\frac{-v}{m}\right)\right|
\le2^{\omega(E)}\sqrt{k}(1+\log k)
\le\sqrt m(1+\log m).$$

Thus the removed factor $2$ belongs only to Pólya–Vinogradov. There is no removal of an ordering from the pair sum.

Put $A_1=1/2+e$, $A_2=3/2+e$ for $0<e<1/10$, and

$$W(a)=\left(\frac{a}{2\pi\exp(1)}\right)^a.$$

The maximum of $t^{2a}|w_j(t)|^2$ is $W(a+j)$. Since $W$ decreases on $0<a<2\pi$, both parities satisfy

$$u|w_j(nu)w_j(mu)|\le W(a)u^{1-2a}(nm)^{-a}$$

at $a=A_1,A_2$.

### The unrestricted tail

The exact square-odd-part sum is

$$P(a)=\sum_{(nm)^\circ\text{ square}}(nm)^{-a}
=\frac{\zeta(2a)^3}{\zeta(4a)}
\frac{(1+2^{-a})^2}{1+2^{-2a}}.$$

At an odd prime, the exponent sum is even, giving the local factor $(1+p^{-2a})/(1-p^{-2a})^2$. At $2$ both exponents are unrestricted. The full ordered logarithmic majorant at $s=1+e$ is

$$\sum_{n,m\ge1}(nm)^{-s}(1+\log(nm))
=\zeta(s)^2-2\zeta(s)\zeta'(s).$$

Because $u^{-2}\le T^2$ on $u\ge1/T$, the two contributions give

$$\sum_{v\le T^2}|\theta_{\alpha_v}(u)|^2\le C_A(e)T^2u^{-2e},$$

$$C_A(e)=W(A_1)P(A_1)+W(A_2)
\bigl(\zeta(1+e)^2-2\zeta(1+e)\zeta'(1+e)\bigr).$$

### The Möbius tail

The product $\mu(n)\mu(m)$ vanishes unless both indices are squarefree. At each odd prime the diagonal square-odd-part condition then permits only exponent pairs $(0,0)$ and $(1,1)$. At $2$, all four squarefree exponent pairs are permitted. Hence

$$P_\mu(a)=\sum_{(nm)^\circ\text{ square}}\mu(n)^2\mu(m)^2(nm)^{-a}
=\frac{\zeta(2a)}{\zeta(4a)}
\frac{(1+2^{-a})^2}{1+2^{-2a}}.$$

Let

$$F(s)=\sum_{n\ge1}\frac{\mu(n)^2}{n^s}=\frac{\zeta(s)}{\zeta(2s)}\qquad(s>1).$$

The full ordered squarefree logarithmic majorant is

$$\sum_{n,m\ge1}\frac{\mu(n)^2\mu(m)^2}{(nm)^s}(1+\log(nm))
=F(s)^2-2F(s)F'(s).$$

The equality follows by absolute convergence and termwise differentiation; $F'(s)<0$. Applying the same Jacobi estimate, now with this support restriction after taking absolute values, gives

$$\sum_{v\le T^2}|\theta_{\mu\alpha_v}(u)|^2\le C_B(e)T^2u^{-2e},$$

$$C_B(e)=W(A_1)P_\mu(A_1)+W(A_2)
\bigl(F(1+e)^2-2F(1+e)F'(1+e)\bigr).$$

These two estimates are uniform in the complex coefficient sequence and the parity. They do not assume that the original $\alpha$ has squarefree support.

### Combining the tails

Weighted Cauchy–Schwarz, separately for each tail, gives

$$A(\alpha_v,T)^2\le\frac{T^e}{e}
\int_{1/T}^{\infty}|\theta_{\alpha_v}(u)|^2u^{e-1}\,du,$$

and the corresponding inequality for $B$. Both remaining weight integrals are $T^e/e$, so

$$\sum_{v\le T^2}A(\alpha_v,T)^2\le\frac{C_A(e)}{e^2}T^{2+2e},\qquad
\sum_{v\le T^2}B(\alpha_v,T)^2\le\frac{C_B(e)}{e^2}T^{2+2e}.$$

Finite Cauchy–Schwarz bounds $\sum_vA_vB_v$ by the product of the two square roots. The unweighted quantity therefore satisfies

$$\sum_{v\le T^2}J(\alpha_v,T)^2\le
\frac{\bigl(\sqrt{C_A(e)}+\sqrt{C_B(e)}\bigr)^2}{e^2}T^{2+2e}.$$

This is the mean used in the separate $10^{207}$ certificate.

### Optimal reciprocal weights

For every fixed $\ell>0$, put

$$J_\ell(c,T)=\ell A(c,T)+\ell^{-1}B(c,T).$$

The same finite Cauchy–Schwarz calculation gives

$$\sum_{v\le T^2}J_\ell(\alpha_v,T)^2\le
\frac{\bigl(\ell\sqrt{C_A(e)}+\ell^{-1}\sqrt{C_B(e)}\bigr)^2}{e^2}T^{2+2e}.$$

The coefficients $C_A(e)$ and $C_B(e)$ are positive and independent of the character, parity, conductor and $T$. Arithmetic–geometric mean gives

$$\bigl(\ell\sqrt{C_A(e)}+\ell^{-1}\sqrt{C_B(e)}\bigr)^2
\ge4\sqrt{C_A(e)C_B(e)}.$$

Equality holds precisely when $\ell\sqrt{C_A(e)}=\ell^{-1}\sqrt{C_B(e)}$, that is, at

$$\ell(e)=\left(\frac{C_B(e)}{C_A(e)}\right)^{1/4}.$$

Fix this positive weight after choosing $e$ and before varying $T$. Then

$$\sum_{v\le T^2}J_{\ell(e)}(\alpha_v,T)^2
\le C_2(e)T^{2+2e},\qquad
C_2(e)=\frac{4\sqrt{C_A(e)C_B(e)}}{e^2}.$$

This is the exact minimum of this family of explicit mean majorants over all reciprocal positive weights. No pointwise relation comparing $J_\ell$ with $J$ is needed: the detector is proved directly for the weighted quantity next.

## 2. A sharper detector on a fixed wider strip

Let $\chi$ be primitive and nonprincipal, with conductor $q\le T^2$ and parity $j$. Set

$$\Gamma_j(z)=\tfrac12\pi^{-(z+j)/2}\Gamma((z+j)/2),$$

$$M(z)=\int_{1/T}^{\infty}\theta_{\mu\chi}(u)u^{z-1/2}\frac{du}{u},\qquad
\Psi(z)=\Gamma_j(z)L(z,\chi)M(z)-\Gamma_j(z)^2.$$

### The left line

For a primitive complex character the theta transformation gives

$$|\theta_\chi(u)|=|\theta_\chi(1/(qu))|.$$

This exact normalisation is the pinned [`norm_thetaSeries_inv`, lines 399–416](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/Lib/Analytic/DirichletTheta.lean#L399-L416). The dual character is conjugate to $\chi$, its Gauss sum has modulus $\sqrt q$, and the weight is real. Thus no extra character, conductor or parity constant remains after taking absolute values. Folding the integral at $q^{-1/2}$ gives

$$\int_0^\infty|\theta_\chi(u)|\frac{du}{u}
=2\int_{q^{-1/2}}^\infty|\theta_\chi(u)|\frac{du}{u}
\le2A(\chi,T),$$

since $q\le T^2$ implies $q^{-1/2}\ge1/T$. On $\operatorname{Re}z=1/2$, the Mellin multiplier has modulus one. Consequently,

$$|\Gamma_j(z)L(z,\chi)|\le2A(\chi,T),\qquad |M(z)|\le B(\chi,T).$$

The first of these inequalities is explicitly present before the final weakening in [`norm_gaussianMellin_mul_LFunction_le`, lines 180–193](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/Lib/Analytic/QuadraticTwist.lean#L180-L193). The second is the integral triangle inequality for the Möbius tail. It follows that

$$|\Gamma_jLM|\le2AB\le\tfrac12(\ell A+\ell^{-1}B)^2=\tfrac12J_\ell^2.$$

The last step is equivalent to $(\ell A-\ell^{-1}B)^2\ge0$, so it holds for every positive weight. The gamma estimate $|\Gamma_j|<5/2$ on the left line is unchanged. If $J_\ell\le T^r$ and $T^{2r}\ge625$, then

$$|\Psi(1/2+it)|\le\tfrac12T^{2r}+25/4
\le\frac{51}{100}T^{2r}.$$

More generally, the coefficient $1/2+\delta$ is allowed if $T^{2r}\ge25/(4\delta)$. The chosen rational $51/100$ has ample absorption margin at the certified witness. The envelope below allows the limiting coefficient $1/2$, which is stronger than every such choice.

### The right line and interpolation

Fix $B>1$ before varying $T$. On $\operatorname{Re}z=B$, absolute convergence gives

$$\frac{\Gamma_j(z)}{L(z,\chi)}-M(z)
=\int_0^{1/T}\theta_{\mu\chi}(u)u^{z-1/2}\frac{du}{u}.$$

The bound $|\theta_c(u)|\le3u^{-1/2}e^{-u}$ yields an upper bound $3T^{1-B}/(B-1)$ for this omitted part. Also $|L(B+it,\chi)|\le\zeta(B)$ and $|\Gamma_j(B+it)|\le\Gamma_j(B)$. Thus

$$|\Psi(B+it)|\le D_BT^{1-B},\qquad
D_B=\frac{3\zeta(B)}{B-1}\max_{j=0,1}\Gamma_j(B).$$

The constant depends on $B$ and not on the conductor. The Mellin integrals are holomorphic and bounded on every fixed closed strip $1/2\le\operatorname{Re}z\le B$: the nonprincipal primitive theta transformation gives exponential decay at both ends for $\Gamma_jL$, while $M$ has a positive lower integration limit and Gaussian decay at infinity. The gamma factor is bounded there by its integral. The bounded three-lines theorem therefore applies.

For a zero $\rho$ with $\operatorname{Re}\rho\ge3/4$ and $|\operatorname{Im}\rho|\le1$, nonvanishing on real part at least $1$ puts $\rho$ in the compact rectangle $3/4\le\operatorname{Re}\rho<1$, $|\operatorname{Im}\rho|\le1$. Set

$$w_B=\frac1{4B-2},\quad
\lambda_B=(B-1)w_B-2r(1-w_B),\quad
C_{\rm det}=(51/100)^{1-w_B}D_B^{w_B}.$$

When the right boundary estimate is smaller than the left boundary estimate, interpolation is largest at the smallest allowed weight $w_B$. At a zero, $|\Psi(\rho)|=|\Gamma_j(\rho)|^2$, so

$$|\Gamma_j(\rho)|^2\le C_{\rm det}T^{-\lambda_B}.$$

The boundary ordering is checked with a strict margin below and persists as $T$ increases.

## 3. The exact gamma minimum

For $x=(\sigma+j)/2$ and $y=t/2$, the relevant rectangle has $3/8\le x\le1$ and $|y|\le1/2$. The gamma product [DLMF 5.8.3](https://dlmf.nist.gov/5.8.E3) shows that $|\Gamma(x+iy)|$ decreases with $|y|$. By [DLMF 5.7.6](https://dlmf.nist.gov/5.7.E6),

$$\operatorname{Re}\frac{\Gamma'}\Gamma(x+iy)
\le1-\gamma+\frac{\zeta(3)}4<\log\pi.$$

For $n\ge1$, split the $n$th summand as

$$\frac1{n+1}-\frac1{n+x}
+\frac{y^2}{(n+x)((n+x)^2+y^2)}\le\frac{y^2}{n^3};$$

the term at $n=0$ is at most $1$. It follows that $\pi^{-2x}|\Gamma(x+iy)|^2$ decreases with $x$. The minimum of the squared normalised gamma factor over both parities occurs at $j=1$, $s=1\pm i$, and is

$$c_\Gamma=\frac1{8\pi\sinh(\pi/2)}
=0.01728968615640559759958\ldots.$$

The last identity uses the recurrence and [DLMF 5.4.3](https://dlmf.nist.gov/5.4.E3). This argument is already present in the edition. The new certificate uses its exact minimum directly.

## 4. Conductors, conjugation and the prime supply

For each $\xi$ modulo $Q=18480$, let $\xi^*$ have primitive conductor $M\mid Q$. Every eligible prime $d$ is prime to $Q$, so $\xi^*\chi_d$ is primitive of conductor $Md$. Its parity is fixed as $d$ varies, because $\chi_d(-1)=-1$. Take $\alpha(n)=\xi^*(n)$ in the all-$v$ mean square. For $d\equiv7\pmod8$, quadratic reciprocity and $\chi_d(2)=1$ give $(-d/n^\circ)=\chi_d(n)$ for every positive integer $n$, including even $n$. Hence $\alpha_d(n)=\xi^*(n)\chi_d(n)$. Every eligible prime $d\le X$ lies among the indices $v\le T_M^2=MX$, so the primitive-twist bad-prime events are contained in the averaged family. The Euler factors omitted when inducing back to modulus $Qd$ are nonzero for positive real part. Thus the detector applies to the primitive twist with $T_M^2=MX$.

There are $64$ real characters modulo $Q$ and $(3840+64)/2=1952$ conjugation orbits. The zero rectangle is invariant under conjugation, so each orbit gives one bad-prime event. Let $o(M)$ count the orbits at primitive conductor $M$. Every bad prime forces $J_{\ell(e)}(\xi^*\chi_d,T_M)>T_M^r$, and the weight is common to all conductor scales. Counting with the weighted mean, with $\eta=r-e$,

$$B(X)\le C_2(e)S(1-\eta)X^{1-\eta},\qquad
S(a)=\sum_{M\mid Q}o(M)M^a.$$

The factorisation is

$$\begin{aligned}
S(a)=\frac12\big[&
(1+4^a+2\cdot8^a+4\cdot16^a)
\prod_{p\in\{3,5,7,11\}}(1+(p-2)p^a)\\
&+(1+4^a+2\cdot8^a)
\prod_{p\in\{3,5,7,11\}}(1+p^a)\big].
\end{aligned}$$

The script recomputes the counts from unit groups by divisor inversion, independently of this factorisation. It obtains $3840$ primitive inducing characters, $64$ real ones and $1952$ orbits. The least conductor is $1$, so it is enough to check the detector conditions at $T=\sqrt X$.

[Bennett–Martin–O'Bryant–Rechnitzer, Theorem 1.2, equations (1.10)–(1.12), journal p. 431](https://personal.math.ubc.ca/~bennett/BeMaObRe-IJM-2018.pdf) gives

$$\left|\theta(X;Q,9239)-\frac X{3840}\right|<\frac{X}{160\log X}\qquad(X\ge8\cdot10^9).$$

Since $\theta(X;Q,9239)\le\pi(X;Q,9239)\log X$, the eligible-prime supply exceeds

$$\frac{X}{3840L}\left(1-\frac{24}{L}\right),\qquad L=\log X>24.$$

## 5. The certified witness

Take

$$B=128,\quad r=\frac{2341}{20000},\quad e=\frac1{100},\quad
\eta=\frac{2141}{20000},\quad
\lambda_B=\frac{78431}{5100000},\quad X=10^{206}.$$

The parity-one gamma value at $B=128$ is larger, and both values are evaluated by factorials:

$$\Gamma_0(128)=\frac{63!}{2\pi^{64}},\qquad
\Gamma_1(128)=\frac{128!}{2\cdot4^{64}\cdot64!\pi^{64}}.$$

At $e=1/100$, the certified mean constants are

$$C_A(e)=77908.49222732966\ldots,\qquad
C_B(e)=19398.90160937433\ldots,$$

$$\ell(e)=0.7063957622760072667\ldots,\qquad
C_2(e)=1555037838.897908135\ldots<1.555038\cdot10^9,$$

$$K=C_2(e)S(1-\eta)=5764321745444955.81\ldots<5.764322\cdot10^{15}.$$

The Arb computation certifies the strict margins

$$\frac{\lambda_BL}{2}-\log\frac{C_{\rm det}}{c_\Gamma}>0.01693938,$$

$$\eta L-\log(3840KL)+\log(1-24/L)>0.01977474.$$

The remaining margins are

$$rL-\log625>49.08287,$$

$$\log(51/100)+rL-\log D_B+(B-1)L/2>30050.14,$$

and $L-\log(8\cdot10^9)>451.52$. They establish absorption, the ordering of boundary estimates and the range of the prime-supply theorem. All conductor scales satisfy $T_M\ge\sqrt X$, so the detector works for every primitive twist. The bad-prime upper bound is smaller than the eligible-prime lower bound. Since $10^{206}$ is composite, the resulting prime is strictly below $X$.

With the unweighted quantity $J=A+B$, the separate-tail mean gives $X=10^{207}$ at $r=5847/50000$, $e=1/100$, with margins greater than $0.08697174$ and $0.08980101$. The reciprocal weighting is the only further change needed for $10^{206}$.

For comparison, keeping $C_2(e)=4C_A(e)/e^2$ but using the same separate-tail detector gives the witness $X=10^{209}$, $r=11707/100000$, $e=1/100$. Its detector and supply margins exceed $0.06044934$ and $0.06020315$ respectively. The intermediate $207$ and $209$ comparisons remain in `density_certificate_207.output.json`.

## 6. Continuous envelopes excluding smaller decimal exponents

The family fixed here consists of the strip $B=128$, the specified gamma and right-boundary estimates, one common pair $0<e<\min(r,1/10)$, the exact minimum of the reciprocal-weight mean constants, the primitive-conductor orbit sum and the displayed BMOR supply comparison. All positive reciprocal weights are included, because the chosen mean constant is their exact minimum. Only this family is being optimised. To make the exclusion stronger, permit any left coefficient at least $1/2$ and discard the absorption restriction.

Set

$$r_0=\frac{127}{1018},\qquad k_0=\frac{510}{509},\qquad
g_* =\log\frac{(1/2)^{1-w_B}D_B^{w_B}}{c_\Gamma}>0.$$

The actual logarithmic detector constant is larger than $g_*$. Every possible successful choice therefore satisfies

$$r<r_0-\frac{k_0g_*}{L}.$$

For fixed $L,e$, the prime-supply margin increases strictly with $r$, since its derivative is $L+S'(1-r+e)/S(1-r+e)>0$. Write

$$a_0(L)=1-r_0+\frac{k_0g_*}{L}.$$

An upper bound for that margin is

$$V(L,e)=r_0L-k_0g_*-eL
-\log\bigl(3840C_2(e)S(a_0(L)+e)L\bigr)
+\log(1-24/L).$$

For fixed $e\in(0,1/10)$ and $L\ge250$,

$$\frac{\partial V}{\partial L}
=r_0-e-\frac1L+\frac{k_0g_*}{L^2}\frac{S'}S
+\frac{24}{L^2(1-24/L)}
>r_0-\frac1{10}-\frac1{250}>0.$$

Thus every $250\le L\le205\log10$ reduces to the endpoint $L_*=205\log10$.

### Bounds outside the compact parameter interval

Let $Z=\zeta(2)$ and $D=-\zeta'(2)>0$. For $0<e\le h\le1/10$, the old mean constant obeys

$$\frac{4C_A(e)}{e^2}\ge\frac{c(h)}{e^5},$$

where

$$c(h)=\frac{W(1/2+h)}{2Z}
\frac{(1+2^{-1/2-h})^2}{1+2^{-1-2h}}
+8W(3/2+h)(1-Zh^2).$$

For the diagonal use $\zeta(1+2e)\ge1/(2e)$, $\zeta(2+4e)\le Z$, and the monotonicity of $W$ and the power-of-two factor. For the logarithmic term, intervalwise comparison gives

$$\frac1{e^2}=\int_1^\infty\frac{\log x}{x^{1+e}}\,dx
\le-\zeta'(1+e)+\zeta(2+e).$$

Indeed, on $[n,n+1]$, use $\log x\le\log n+1/n$ and $x^{-1-e}\le n^{-1-e}$, then sum. Consequently $-\zeta'(1+e)\ge e^{-2}-Z$ and $\zeta(1+e)\ge e^{-1}$. Dropping the remaining positive term gives the displayed bound.

For the squarefree series, $F(1+e)\ge1/(Ze)$. Differentiating its quotient expression gives

$$-F'(1+e)=\frac{-\zeta'(1+e)}{\zeta(2+2e)}
-\frac{2\zeta(1+e)(-\zeta'(2+2e))}{\zeta(2+2e)^2}.$$

Use $1\le\zeta(2+2e)\le Z$, $-\zeta'(2+2e)\le D$ and $\zeta(1+e)\le1+1/e$. The positive first numerator is at least $e^{-2}-Z$. Therefore

$$-F'(1+e)\ge\frac{e^{-2}-Z}{Z}-2(1+1/e)D
\ge\frac{1/Z-h^2-2D(h+h^2)}{e^2}.$$

The bracket is positive for $h=1/10$, as certified by Arb, and hence for every smaller $h$. Dropping the positive diagonal and the term $F^2$ in $C_B$ gives

$$C_B(e)\ge\frac{b(h)}{e^3},\qquad
b(h)=\frac{2W(3/2+h)}Z\bigl(1/Z-h^2-2D(h+h^2)\bigr).$$

It follows that

$$C_2(e)\ge\frac{d(h)}{e^5},\qquad
d(h)=2\sqrt{c(h)b(h)}.$$

In particular, $d(1/10)>0.10509839549$. This is only a lower bound used to exclude parameters; the successful witness uses the exact upper majorant from Section 1.

For $24<L\le250$, use $S(a_0+e)\ge S(1-r_0)$, $L>24$, the negative sign of $\log(1-24/L)$ and

$$-eL+5\log e\le-5+5\log(5/L)\le-5+5\log(5/24).$$

This gives a uniform upper bound for $V$,

$$r_0\cdot250-k_0g_*-5+5\log(5/24)
-\log\bigl(3840d(1/10)S(1-r_0)\cdot24\bigr)<-9.41614730.$$

For $L\le24$, the supply lower bound is nonpositive; values outside the BMOR range are also ineligible for the stated comparison.

At $L=L_*$, the function $-eL_*+5\log e$ increases for $e\le1/200$ and decreases for $e\ge1/50$. Using $d(1/10)$ and $S(a_0+e)\ge S(a_0)$, its two endpoint bounds certify

$$V(L_*,e)<-0.82604339\quad(0<e\le1/200),$$

$$V(L_*,e)<-0.97502075\quad(1/50\le e<1/10).$$

### The compact interval is covered by interval enclosures

For $e\in[1/200,1/50]$, the certificate evaluates the exact function $V(L_*,e)$ on the $600$ adjacent closed rational intervals

$$I_i=\left[\frac{200+i}{40000},\frac{201+i}{40000}\right],\qquad i=0,\ldots,599.$$

Each midpoint and radius is converted outward into an Arb ball. The zeta functions, quotient derivative $F'$ and every subsequent arithmetic operation are evaluated as balls enclosing their values for every $e$ in the interval. The script asserts that the entire resulting ball lies below zero. The greatest upper endpoint among all $600$ enclosures is less than

$$-0.18722719295.$$

This is a continuous cover, not a list of point evaluations. The full ledger is `density_certificate_206.output.weighted_envelope.csv`; its hash is recorded in the JSON. Together with monotonicity in $L$ and the two outer ranges, it excludes every $n\le205$ and every admissible common $r,e$ in the fixed family.

The preserved intermediate old-mean envelope is evaluated in `density_certificate_207.py` at $208\log10$. Its early, low-$e$, high-$e$ and compact-interval upper margins are respectively less than $-10.30748$, $-0.90290$, $-1.15550$ and $-0.10438920$. Thus $209$ is also the first decimal exponent for that stated intermediate family.

## 7. A stronger growing-height trade-off

Fix $1/2<\beta<1$, $A\ge0$ and $\eta>0$ satisfying

$$4\eta+2\pi A<2\beta-1.$$

Then the same theta method gives

$$B(X;\beta,A\log X)\ll_{Q,\beta,A,\eta}X^{1-\eta}.$$

To prove this, choose $r>\eta$ sufficiently close to $\eta$ and then $e>0$ sufficiently small that $r-e>\eta$. Choose a finite $B>1$ next, and hold it fixed as $X$ increases. With

$$w_B=\frac{\beta-1/2}{B-1/2},\qquad
\lambda_B=(B-1)w_B-2r(1-w_B),$$

we have $\lambda_B\to\beta-1/2-2r$ as $B\to\infty$. The strict hypothesis permits a fixed $B$ for which $\lambda_B>\pi A$. Uniform vertical Stirling, [DLMF 5.11.9](https://dlmf.nist.gov/5.11.E9), gives

$$|\Gamma_j(\sigma+it)|^2\ge c(1+|t|)^{-1/2}e^{-\pi|t|/2}
\qquad(1/2\le\sigma\le1).$$

At $T_M^2=MX$ and $|t|\le A\log X$, the detector upper bound divided by this lower bound tends to zero because $\lambda_B>\pi A$. The second moment then yields the stated count. At fixed height and $\beta=3/4$, every saving $\eta<1/8$ is available. With a positive power saving allowed to decrease, every $A<(2\beta-1)/(2\pi)$ is available. The strict endpoints are not included.

This strengthens the printed $B=2$ trade-off. No dependence of $B$ on $X$ is used, and no uniform estimate as $B\to\infty$ is required.

## 8. Literature and formal scope

Heath-Brown's [Corollary 1, p. 237](https://matwbn.icm.edu.pl/ksiazki/aa/aa72/aa7234.pdf) has arbitrary complex coefficients on squarefree support and an implied constant depending on $\varepsilon$. Corollary 2, p. 238, treats unrestricted coefficients through a square-pair sum, again with an implied constant. Neither corollary prints the numerical constant required for a new explicit-prime certificate. The proof here sharpens the explicit Jacobi-sum bound from the primitive Pólya–Vinogradov input already present in the packet.

The pinned Lean contains the detector on the strip ending at $2$, the theta-series mean square, and the first-moment count. The explicit mean constants, wider strip, separate-tail detector, squarefree-support refinement, reciprocal weighting and $10^{206}$ bound are mathematical deductions supplied here. These quantitative refinements are not new kernel-checked statements. The separate ThetaTailSecondMoment supplement now checks the qualitative integrated moment and independent-threshold count for the original unweighted quantity $J=A+B$, including their epsilon forms. All four public declarations have standard-only axiom reports; their successful receipt is calculations/formal/check_ThetaTailSecondMoment_recovered_repaired2.output.json. The new weighted quantity is not identified with the pinned `thetaTailIntegral`. The widening preserves the conductor and parity hypotheses of the original theta transformation.

The bound concerns the auxiliary prime for one fixed zero rectangle. It gives no numerical cutoff for the eventual remainder estimate in the arithmetic argument.
