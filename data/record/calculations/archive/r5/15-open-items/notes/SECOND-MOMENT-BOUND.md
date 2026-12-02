# An explicit simultaneous twisting prime below 10^326

## Statement and evidence

For $Q=18480$, $\beta=3/4$ and $H=1$, the inequalities below prove the existence of a prime

$$
d\equiv9239\pmod{18480},\qquad d<10^{326},
$$

such that every character $\xi$ modulo $18480$ satisfies

$$
L(s,\xi\chi_d)\ne0\quad\text{when }\Re s\ge3/4,\quad |\Im s|\le1.
$$

This improves the packet's sufficient threshold $10^{531}$. It does not identify an individual good prime. The computation is a rigorous evaluation of explicit sufficient inequalities, following the analytic argument in the pinned source; it is not a Lean certification of the new constants. The new Lean targets keep the missing analytic proofs visible.

The numerical evidence is `calculations/explicit_prime_second_moment.output.json`. The script uses 256-bit Arb balls, rational input parameters and strict interval comparisons. For each of the three parameter choices below, it checks every positive integer decimal exponent up to the first passing exponent. This first passing exponent refers to those fixed inequalities and parameters. It is not an optimality claim about the first good prime, or even about all possible improvements of this method.

| Method | Detector exponent $r$ | Mean parameter $e$ | Saving $\eta=r-e$ | Sufficient threshold |
| --- | ---: | ---: | ---: | ---: |
| Second moment, original coarse gamma bound | $2079/25000$ | $3/500$ | $1929/25000$ | $10^{358}$ |
| Exact gamma minimum, common boundary constant $18$ | $8909/100000$ | $4/625$ | $8269/100000$ | $10^{332}$ |
| Exact gamma minimum and separate boundary constants | $9047/100000$ | $327/50000$ | $8393/100000$ | $10^{326}$ |

The first row combines all the gains explicitly requested in the packet: the second moment, independent exponents, conjugate pairs, primitive conductors and the full prime-supply lower bound. The other two rows sharpen the detector by calculations given below.

## 1. The pointwise mean square and its constant

Keep the pinned definitions

$$
w_j(u)=u^j e^{-\pi u^2},\qquad
\theta_c(u)=u^{1/2}\sum_{n\ge1}c(n)w_j(nu),
$$

$$
J(c,T)=\int_{1/T}^{\infty}
 \bigl(|\theta_c(u)|+|\theta_{\mu c}(u)|\bigr)\,\frac{du}{u}.
$$

Here $j\in\{0,1\}$, $|c(n)|\le1$, and $\mu$ is the Möbius function. Write $n^\circ$ for the odd part of $n$ and $c_v(n)=\alpha_n(-v/n^\circ)$, with $|\alpha_n|\le1$. The source proves the required mean square by expanding into pairs $(n,m)$ and distinguishing square and nonsquare odd parts. For $e>0$, put $A_1=1/2+e$ and $A_2=3/2+e$. Its explicit majorants give

$$
\sum_{1\le v\le T^2}|\theta_{c_v}(u)|^2
 \le C_{\mathrm{ms}}(e)T^2u^{-2e},\qquad u\ge1/T,
$$

where

$$
C_{\mathrm{ms}}(e)=
9A_1^{2A_1}(1+2^{A_1})\left(1+\frac1{2e}\right)^3
+18A_2^{2A_2}\left(1+\frac2e\right)^3.
$$

The square contribution uses $|w_j(v)|\le3A^Av^{-A}$ and a triple parametrisation of square products, giving $(1+2^{A_1})\zeta(2A_1)^3$. The inequality $\zeta(1+t)\le1+1/t$ gives its displayed constant. For nonsquare odd parts, the source's Pólya–Vinogradov estimate is $2(1+2/e)(nm)^{1/2+e/2}$. With $A_2$, the remaining double sum is bounded by $(1+2/e)^2$. The factor $u^{-2}$ is at most $T^2$. Both estimates hold for $\mu\alpha$ as well as $\alpha$.

Pinned source: `grh/src/Lib/Analytic/QuadraticTwist.lean`, lines 355–568; in particular `norm_sum_jacobiSym_ordCompl_le`, `exists_abs_gaussianMonomial_le_rpow`, and `sum_sq_thetaSeries_jacobiSym_le`. The numerical formula is an explicit unpacking of these estimates, rather than a claim that the source exports this constant.

## 2. The second moment costs the square of the first-moment constant

Let $a_v(u)=|\theta_{c_v}(u)|+|\theta_{\mu c_v}(u)|$. For $0<\kappa<2e$, weighted Cauchy–Schwarz gives

$$
J(c_v,T)^2\le\frac{T^\kappa}{\kappa}
 \int_{1/T}^{\infty}a_v(u)^2u^{\kappa-1}\,du.
$$

Since $(x+y)^2\le2x^2+2y^2$, summing and using the preceding pointwise mean square gives

$$
\sum_{v\le T^2}J(c_v,T)^2
 \le\frac{4C_{\mathrm{ms}}(e)}{\kappa(2e-\kappa)}T^{2+2e}.
$$

The denominator is largest at $\kappa=e$, because
$\kappa(2e-\kappa)=e^2-(\kappa-e)^2$. Therefore

$$
\sum_{v\le T^2}J(c_v,T)^2
 \le C_2(e)T^{2+2e},\qquad
C_2(e)=\frac{4C_{\mathrm{ms}}(e)}{e^2}=C_J(e)^2.
$$

Every bad prime has $J>T^r$ once the detector inequality holds. Its contribution to the second moment then exceeds $T^{2r}$. Thus a single primitive base character gives at most

$$
C_2(e)T^{2+2e-2r}
$$

bad primes. With $T^2=MX$, the saving in $X$ is $\eta=r-e$. There is no extra square root or extra character-count factor in this deduction. `DensityCounts.lean` isolates the finite counting argument; `DensityTargets.lean` states the required analytic theorem with its full quantifiers.

## 3. The detector and a sharp gamma minimum at height one

The Mellin factor is

$$
\Gamma_j(s)=\frac12\pi^{-(s+j)/2}\Gamma\left(\frac{s+j}{2}\right).
$$

For $1/2\le\sigma\le2$, its integral representation gives
$|\Gamma_j(\sigma+it)|\le G=2+1/(4\pi)$. Indeed, the integral over $(0,1)$ is at most
$\int_0^1u^{-1/2}\,du=2$. On $u\ge1$, both parities are bounded by
$u^2e^{-\pi u^2}\le u e^{-\pi u^2/2}$, since $\log u\le\pi u^2/2$.
The tail is at most $e^{-\pi/2}/\pi<1/(4\pi)$. The pinned three-lines argument applies to

$$
\Psi(s)=\Gamma_j(s)L(s,\chi)\mathcal M(s)-\Gamma_j(s)^2.
$$

If $J\le T^r$ and $T\ge1$, its left boundary is bounded by
$(2+G^2)T^{2r}$ and its right boundary by $9/T$. The source proves the required holomorphy and boundedness on the strip. With

$$
w=(\sigma-1/2)/(3/2),\qquad A_\ell=2+G^2,
$$

the value at a zero is bounded by

$$
|\Gamma_j(s)|^2\le
A_\ell^{1-w}9^wT^{2r(1-w)-w}.
$$

For $\sigma\ge3/4$, one has $w\ge1/6$. The whole right-hand side decreases with $w$ provided

$$
T^{1+2r}\ge9/A_\ell.
$$

This condition is checked explicitly. Hence

$$
|\Gamma_j(s)|^2\le C_{\mathrm{det}}T^{-\alpha},\qquad
C_{\mathrm{det}}=A_\ell^{5/6}9^{1/6},\qquad
\alpha=\frac16-\frac53r.
$$

The old common-bound argument remains valid with $C_{\mathrm{det}}=18$.

For the lower bound, write $x=(\sigma+j)/2$ and $v=t/2$. In the relevant rectangle, $0<x\le1$ and $|v|\le1/2$. The gamma product [DLMF 5.8.3](https://dlmf.nist.gov/5.8.E3) shows that $|\Gamma(x+iv)|$ decreases as $|v|$ increases. The digamma series [DLMF 5.7.6](https://dlmf.nist.gov/5.7.E6) gives

$$
\Re\psi(x+iv)
=-\gamma+\sum_{n\ge0}\left(\frac1{n+1}-\frac{n+x}{(n+x)^2+v^2}\right)
\le1-\gamma+\frac14\zeta(3).
$$

For $n\ge1$, split the summand into
$1/(n+1)-1/(n+x)$ and $v^2/((n+x)((n+x)^2+v^2))$; these are at most $0$ and $1/(4n^3)$. The $n=0$ summand is at most $1$. Since $\gamma\ge1-\log2$ and $\zeta(3)\le3/2$,

$$
\Re\psi(x+iv)\le\log2+\frac38<\log\pi.
$$

Consequently $\pi^{-2x}|\Gamma(x+iv)|^2$ decreases with $x$. Its minimum is attained at $x=1$, $|v|=1/2$. The gamma recurrence and [DLMF 5.4.3](https://dlmf.nist.gov/5.4.E3) give the exact value

$$
\min_{j,\,1/2\le\sigma\le1,\,|t|\le1}|\Gamma_j(\sigma+it)|^2
=g=\frac1{8\pi\sinh(\pi/2)}.
$$

Thus a zero forces $J>T^r$ whenever
$\alpha\log T>\log(C_{\mathrm{det}}/g)$. The original weaker bound
$g=e^{-5}/(4\pi^2)$ gives the independently recorded $10^{358}$ result. Nonvanishing on $\Re s\ge1$ handles the rest of the requested right half-strip, since the primitive twist is nonprincipal.

## 4. Primitive conductors and the supply of primes

Conjugation preserves the zero event in a box symmetric about the real axis. The $3840$ characters modulo $18480$ therefore give $1952$ distinct conjugacy orbits: $64$ characters are real. For each divisor $M\mid Q$, let $p(M)$ and $r(M)$ count primitive characters and real primitive characters, and put $o(M)=(p(M)+r(M))/2$. Unique primitive induction gives these counts by divisor subtraction. The script computes all $80$ divisor rows and checks their totals independently from the group-order formulas.

Use $T_M^2=MX$ for the orbit representatives of conductor $M$. Induction introduces Euler factors which are nonzero for positive real part, so a zero of an imprimitive twist yields a zero of the primitive twist. Summing the exceptional-prime bounds gives

$$
B_Q(X)\le KX^{1-\eta},\qquad
K=C_2(e)\sum_{M\mid Q}o(M)M^{1-\eta}.
$$

The uniform detector uses the smallest conductor, $M=1$. It therefore uses $\log T\ge(\log X)/2$, without the more favourable $\log Q$ term available for a common scale. This detail is essential to the certificate.

[Bennett, Martin, O'Bryant and Rechnitzer, Theorem 1.2, printed p. 431](https://personal.math.ubc.ca/~bennett/BeMaObRe-IJM-2018.pdf#page=5), imply for $X\ge8\cdot10^9$, $Q=18480$ and $L=\log X>24$ that

$$
\pi(X;Q,9239)>\frac{X}{3840L}\left(1-\frac{24}{L}\right).
$$

The strict comparison with the bad-prime count is

$$
\eta L-\log(3840K)-\log L+\log(1-24/L)>0.
$$

For the final rational choice $r=9047/100000$ and $e=327/50000$,
$\alpha=953/60000$ and $\eta=8393/100000$. At $X=10^{326}$ the certified log margins include

$$
\alpha L/2-\log(C_{\mathrm{det}}/g)
\in(0.0004606144466675,0.0004606144466676),
$$

$$
\log(\text{prime supply}/\text{bad-prime bound})
\in(0.0069320525122747,0.0069320525122748).
$$

The progression range, positive-supply condition and interpolation monotonicity condition also pass. At least one eligible prime remains outside the union of bad events. The endpoint $10^{326}$ is composite, so the conclusion has a strict upper bound.

## 5. Enlarging the modulus changes the numerical problem

The same script evaluates $Q'=18480q_\chi$ and the admissible class $Q'/2-1$. It recomputes the totient and every primitive-conductor count. It also applies the actual piecewise range in BMOR (1.11):

$$
\log x_0(Q')=
\begin{cases}
\log(8\cdot10^9),&Q'\le10^5,\\
0.03\sqrt{Q'}(\log Q')^3,&Q'>10^5.
\end{cases}
$$

The final $r,e$ remain fixed in the following examples; no optimisation is claimed.

| $q_\chi$ | $Q'$ | First passing decimal exponent for these parameters |
| ---: | ---: | ---: |
| 1 | 18480 | 326 |
| 2 | 36960 | 337 |
| 3 | 55440 | 344 |
| 5 | 92400 | 352 |
| 7 | 129360 | 7642 |
| 11 | 203280 | 10726 |
| 13 | 240240 | 12145 |
| 17 | 314160 | 14810 |
| 101 | 1866480 | 53590 |

The jump after $10^5$ comes from the published progression threshold. This table closes the modulus-dependence calculation for these specified cases and supplies a general evaluator. It gives no modulus-independent replacement for the $Q=18480$ numerical bound.

## 6. Growing height and the remaining formal work

For $1/2<\beta<1$, put $w_0=(2\beta-1)/3$ and allow height
$H(X)=H_0+A\log X$ with $H_0,A\ge0$. The added intercept $H_0$ is needed to recover an arbitrary fixed box at $A=0$. The vertical-strip gamma asymptotic [DLMF 5.11.9](https://dlmf.nist.gov/5.11.E9), uniform on compact real intervals, gives a lower bound for the squared Mellin factor of the shape

$$
c(1+H)^{-B}e^{-\pi H/2}.
$$

At $T^2=MX$, this has power $T^{-\pi A}$ up to logarithmic factors. The strict detector condition is

$$
\pi A<w_0-2r(1-w_0).
$$

The first moment with loss $T^\varepsilon$ gives saving $(r-\varepsilon)/2$. The second moment with loss $T^\varepsilon$ gives saving $r-\varepsilon/2$. In the explicit computation above, that latter $\varepsilon$ equals $2e$. Letting the losses tend to zero yields the respective trade-offs

$$
8(2-\beta)\eta+3\pi A<2\beta-1,
\qquad
4(2-\beta)\eta+3\pi A<2\beta-1.
$$

`DensityTargets.lean` gives full unconditional target statements for the weighted square integral, moving-height detector and both counts. Their `sorry` markers identify missing proofs. The finite threshold count and denominator-free form of the detector inequality are separate proved candidates in `DensityCounts.lean`; compilation status belongs to the build receipt. A complete formalisation still needs the uniform gamma estimate, the exact interpolation exponent, weighted integrability, and the finite-character union with the moving height. The existing fixed-height theorem is not relabelled as a proof of these stronger statements.
