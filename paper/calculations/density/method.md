# An eligible good prime below 10^204

Fix $Q=18480$, and call a prime $d\equiv9239\pmod Q$ good if every character $\xi\bmod Q$ satisfies

$$L(s,\xi\chi_d)\ne0\qquad(\operatorname{Re}s\ge3/4,\ |\operatorname{Im}s|\le1).$$

There exists a good prime $d<10^{204}$. The proof is a refinement of the elementary theta-tail argument in the adapted edition. It uses Pólya–Vinogradov, the exact Gaussian maxima, Euler products and the explicit prime-progression theorem of Bennett, Martin, O'Bryant and Rechnitzer. No numerical zero search and no ineffective large-sieve constant enters this bound. The analytic proof below is written mathematics; the final finite comparisons are certified by Arb at 320 bits. It has not been exported as a checked Lean theorem.

The decisive distinction is between the prime cutoff $X$ and the conductor scale $T_M=\sqrt{MX}$. The mean is taken over $v\le X$. The former bound enlarged that mean to $v\le T_M^2$, although the primitive conductor $M$ is already accounted for by the lower endpoint of the theta integral.

## 1. A direct detector threshold

For $j=0,1$, write

$$w_j(t)=t^j e^{-\pi t^2},\quad
\theta_c(u)=u^{1/2}\sum_{n\ge1}c(n)w_j(nu),\quad
A(c,T)=\int_{1/T}^{\infty}|\theta_c(u)|\frac{du}{u},$$

$$B(c,T)=\int_{1/T}^{\infty}|\theta_{\mu c}(u)|\frac{du}{u},\qquad J=A+B.$$

Let $\chi$ be a primitive nonprincipal character of conductor at most $T^2$ and parity $j$. On the line $\operatorname{Re}s=1/2$, the theta functional equation and the definition of the mollifier give

$$|\Gamma_jL|\le2A,\qquad |\mathcal M|\le B,
\qquad |\Gamma_j L\mathcal M|\le2AB\le\tfrac12(A+B)^2.$$

Here $\Gamma_j(s)=\frac12\pi^{-(s+j)/2}\Gamma((s+j)/2)$. Thus the left boundary of $\Psi=\Gamma_jL\mathcal M-\Gamma_j^2$ is bounded by $J^2/2+25/4$, retaining the edition's valid uniform bound $|\Gamma_j|<5/2$.

On the right boundary, use the two elementary Gaussian bounds

$$\sum_{n\ge1}e^{-\pi n^2u^2}\le\frac1{2u},\qquad
\sum_{n\ge1}nu\,e^{-\pi n^2u^2}\le\frac1{\sqrt{2\pi\exp(1)}\,u}.$$

The first compares a decreasing function with its integral. For the second,
$t e^{-\pi t^2/2}\le(\pi\exp(1))^{-1/2}$, and comparison of the remaining decreasing Gaussian with its integral gives $1/(\sqrt2u)$. Consequently the omitted mollifier integral on $\operatorname{Re}s=2$ is at most $1/(2T)$ for $j=0$ and $1/(\sqrt{2\pi\exp(1)}T)$ for $j=1$. The full transform satisfies

$$|\Gamma_0(2+it)L(2+it,\chi)|\le\Gamma_0(2)\zeta(2)=\pi/12,$$
$$|\Gamma_1(2+it)L(2+it,\chi)|\le\Gamma_1(2)\zeta(2)=\pi/24.$$

It follows that $|\Psi|\le b_j/T$ on the right boundary, where

$$b_0=\pi/24,\qquad b_1=\frac{\pi}{24\sqrt{2\pi\exp(1)}}.$$

The exact minima of $|\Gamma_j|^2$ on $3/4\le\operatorname{Re}s\le1$, $|\operatorname{Im}s|\le1$ are

$$c_0=\frac1{4\cosh(\pi/2)},\qquad c_1=\frac1{8\pi\sinh(\pi/2)}.$$

For completeness, the product formula makes the modulus decrease with $|\operatorname{Im}s|$. Put $x=(\operatorname{Re}s+j)/2$ and $y=\operatorname{Im}s/2$. For $0<x\le1$, $|y|\le1/2$, the digamma series gives

$$\operatorname{Re}\frac{\Gamma'}\Gamma(x+iy)
\le1-\gamma+\zeta(3)/4<\log\pi.$$

The term with index zero is at most $1$, and the term with index $n\ge1$ is at most $y^2/n^3$. Hence $\pi^{-2x}|\Gamma(x+iy)|^2$ decreases with $x$. The minima occur at $s=1\pm i$ in each parity. The gamma reflection identities evaluate them as displayed. These formulas and the series are DLMF 5.8.3, 5.7.6 and 5.4.3–5.4.4.

At a zero, the weight of the right boundary in the three-lines theorem is at least $1/6$. For $T\ge1$ the right bound is smaller than $25/4$, so

$$c_j\le(J^2/2+25/4)^{5/6}(b_j/T)^{1/6}.$$

Therefore every detected zero forces

$$J^2\ge H_j(T):=2\left[c_j^{6/5}(T/b_j)^{1/5}-25/4\right]. \qquad\text{(1)}$$

The numerical comparison will verify $H_j(T)>0$ at every conductor. This direct threshold removes the auxiliary detector exponent and its absorption condition.

## 2. The second moment with two cutoffs

Let $M\mid Q$, let $\xi$ be primitive modulo $M$, and put

$$\alpha_v(n)=\xi(n)\left(\frac{-v}{n^\circ}\right),$$

where $n^\circ$ is the odd part of $n$. When $v=d\equiv9239\pmod Q$ is prime, this is $\xi\chi_d$, including at even $n$, because $d\equiv7\pmod8$ and $\chi_d(2)=1$. Its primitive conductor is $Md$, and hence at most $MX$ for $d\le X$. The character induced modulo $Q$ contributes only Euler factors $1-\xi(p)\chi_d(p)p^{-s}$ at primes removed in changing level. These are nonzero for $\operatorname{Re}s>0$, so a zero in the prescribed rectangle is equivalent to a zero of the primitive factor.

Take $e>0$, and define

$$a=\tfrac12+e,\quad s=1+e,\quad
W_j(t)=\left(\frac{t+j}{2\pi\exp(1)}\right)^{t+j},\quad
Z_M(s)=\zeta(s)\prod_{p\mid M}(1-p^{-s}).$$

The maximum of $t^{2a}|w_j(t)|^2$ is $W_j(a)$. Thus a pair in the expansion of $|\theta|^2$ has Gaussian factor at most $W_j(a)u^{1-2a}(nm)^{-a}$.

If $(nm)^\circ$ is a square, the character sum over $1\le v\le X$ has modulus at most $X$. The two exact nonnegative diagonal sums are

$$S_M(a)=\sum_{\substack{n,m\ge1\\(nm,M)=1\\(nm)^\circ\text{ square}}}(nm)^{-a},$$
$$S_M^\mu(a)=\sum_{\substack{n,m\ge1\\(nm,M)=1\\(nm)^\circ\text{ square}}}\mu(n)^2\mu(m)^2(nm)^{-a}.$$

Put $h(a)=(1+2^{-a})^2/(1+2^{-2a})$. Euler products give

$$S_1(a)=h(a)\frac{\zeta(2a)^3}{\zeta(4a)},\qquad
S_1^\mu(a)=h(a)\frac{\zeta(2a)}{\zeta(4a)}.$$

For every odd $p\mid M$, multiply the first expression by $(1-p^{-2a})^2/(1+p^{-2a})$ and the second by $(1+p^{-2a})^{-1}$. If $2\mid M$, multiply them respectively by $(1-2^{-a})^2$ and $(1+2^{-a})^{-2}$. Indeed, at an odd prime the two exponents must have the same parity, giving local factors $(1+x^2)/(1-x^2)^2$ and $1+x^2$, with $x=p^{-a}$. At $2$ there is no parity restriction, giving $(1-x)^{-2}$ and $(1+x)^2$.

If $(nm)^\circ$ is not a square, the explicit Pólya–Vinogradov estimate at the pin gives

$$\left|\sum_{v\le X}\left(\frac{-v}{(nm)^\circ}\right)\right|
\le2\sqrt{nm}(1+\log(nm)),$$

for arbitrary $X$. Applying the Gaussian maximum at $3/2+e$ leaves the convergent pair sum

$$2W_j(3/2+e)\left[Z_M(s)^2-2Z_M(s)Z'_M(s)\right].$$

Call this positive number $O_{M,j}(e)$, and put $D_{M,j}=W_j(a)S_M(a)$ and $D^\mu_{M,j}=W_j(a)S_M^\mu(a)$. Extending the off-diagonal majorant to all coprime pairs is legitimate because its summands are nonnegative. For all $u>0$,

$$\sum_{1\le v\le X}|\theta_{\alpha_v}(u)|^2
\le D_{M,j}X u^{-2e}+O_{M,j}u^{-2-2e},$$

$$\sum_{1\le v\le X}|\theta_{\mu\alpha_v}(u)|^2
\le D^\mu_{M,j}X u^{-2e}+O_{M,j}u^{-2-2e}. \qquad\text{(2)}$$

The Möbius support has been retained in the diagonal. The same off-diagonal bound suffices for both series. All majorising sums converge since $e>0$, justifying the expansions.

## 3. Integrate before discarding the off-diagonal decay

Set $T=\sqrt{MX}$. Minkowski's inequality for the finite vector indexed by $1\le v\le X$ gives

$$\left(\sum_{v\le X}J(\alpha_v,T)^2\right)^{1/2}
\le\int_{1/T}^{\infty}\left(\sqrt{D X u^{-2e}+O u^{-2-2e}}
+\sqrt{D^\mu X u^{-2e}+O u^{-2-2e}}\right)\frac{du}{u}.$$

For the first integral, substitute $z=1/(Tu)$. Its value is

$$T^{1+e}\int_0^1z^{e-1}\sqrt{D/M+Oz^2}\,dz.$$

The function $\sqrt{d+oz^2}$ is convex for $d,o>0$. Its chord on $[0,1]$ therefore gives

$$\int_0^1z^{e-1}\sqrt{d+oz^2}\,dz
\le F(d,o,e):=\frac{\sqrt d}{e}
+\frac{\sqrt{d+o}-\sqrt d}{1+e}.$$

We obtain the explicit second-moment bound

$$\sum_{v\le X}J(\alpha_v,T)^2\le K_{M,j}(e)T^{2+2e},$$
$$K_{M,j}(e)=\left[F(D_{M,j}/M,O_{M,j},e)
+F(D^\mu_{M,j}/M,O_{M,j},e)\right]^2. \qquad\text{(3)}$$

This keeps three savings: the averaging cutoff is $X$; the Möbius-weighted diagonal has a single zeta pole instead of three; and the off-diagonal term retains $u^{-2}$ while being integrated.

## 4. Count conjugation orbits and compare with the supply

Conjugation preserves the zero rectangle and parity. If $o_j(M)$ is the number of conjugation orbits of primitive characters modulo $M$ whose twist has parity $j$, equations (1)–(3) give

$$B(X)\le\sum_{M\mid Q}\sum_{j=0}^1
 o_j(M)\frac{K_{M,j}(e_j)(MX)^{1+e_j}}{H_j(\sqrt{MX})}. \qquad\text{(4)}$$

There are $3840$ characters, $64$ real characters and $1952$ conjugation orbits, with $976$ orbits of each twist parity. The script obtains every conductor/parity count by exact divisor inversion. An independent enumeration of all Conrey characters checks all $124$ nonempty conductor/parity cells.

For $X\ge8\cdot10^9$, Theorem 1.2 with (1.10)–(1.12), p. 431, of Bennett–Martin–O'Bryant–Rechnitzer gives

$$\pi(X;Q,9239)>\frac{X}{3840\log X}\left(1-\frac{24}{\log X}\right). \qquad\text{(5)}$$

Choose the rational parameters

$$e_0=1/134,\qquad e_1=1/140,\qquad X=10^{204}.$$

The certified values, rounded outwards here, are

| Quantity | Certified interval |
| --- | --- |
| Prime supply lower bound divided by $X$ | $(5.26073415147723,5.26073415147724)\cdot10^{-7}$ |
| Bad-prime upper bound divided by $X$ | $(4.59297188913176,4.59297188913177)\cdot10^{-7}$ |
| Upper bad count / lower supply | $(0.87306671595295,0.87306671595296)$ |
| Logarithm of lower supply / upper bad count | $(0.13574330458146,0.13574330458147)$ |

The supply therefore exceeds the upper bound for bad primes. Since $10^{204}$ is composite, one of the good primes is strictly below it.

With the same rational parameters, $X=10^{203}$ gives a ratio greater than $1.07587$ and does not pass this sufficient test. This comparison is not an optimality statement over parameters, integral majorants or methods. In particular, more accurate integration of the convex square root and the squarefree support of the off-diagonal Möbius terms remain available refinements.

## 5. What is checked and what remains open

`certify_prime_bound.py` checks all real comparisons with Arb balls at 320 bits, including all $124$ conductor/parity cells. It records $D,D^\mu,O,K$, the threshold $H_j$, and each contribution to (4). It uses exact rational parameters and no floating-point optimisation. `check_conductor_counts.py` independently enumerates the $3840$ Conrey characters.

No particular prime is certified good. The $3765$ unfinished twists at $d=9239$ still require certified zero counts or another zero-free argument. The theorem above is a stronger existence bound; it does not replace those computations.

The numerical certificate verifies finite arithmetic in this written analytic argument. It does not assert that the proof has been elaborated in Lean. The pinned statement with fixed height and its original saving remains unchanged.

## Sources

- Pinned readable source, revision `72fead102f663d5c7a407964a13dc0cf9d977207`, `grh/src/Lib/Analytic/QuadraticTwist.lean`: lines 127–268 for the mollifier and three-lines argument, 358–385 for the arbitrary-cutoff Jacobi bound, 422–575 for diagonal parameterisation and pair expansion. [Pinned source](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/Lib/Analytic/QuadraticTwist.lean).
- M. A. Bennett, G. Martin, K. O'Bryant and A. Rechnitzer, *Explicit bounds for primes in arithmetic progressions*, Illinois J. Math. 62 (2018), 427–532, Theorem 1.2 and equations (1.10)–(1.12), p. 431. [Author-hosted journal version](https://personal.math.ubc.ca/~bennett/BeMaObRe-IJM-2018.pdf).
- NIST DLMF, [5.8.3](https://dlmf.nist.gov/5.8.E3), [5.7.6](https://dlmf.nist.gov/5.7.E6), [5.4.3](https://dlmf.nist.gov/5.4.E3), [5.4.4](https://dlmf.nist.gov/5.4.E4).
- Heath-Brown, *A mean value estimate for real character sums*, Acta Arith. 72 (1995), 235–275, Corollary 1, p. 237, supplies an estimate with an implied constant depending on the exponent. It supplies no numerical replacement for the constants above without a separate effective extraction. The improvement here uses the displayed elementary character bound directly. [DOI](https://doi.org/10.4064/aa-72-3-235-275).
