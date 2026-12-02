# A certified value of the centring constant at d = 9239

## Quantity being certified

The modulus is $Q=18480$, with $\varphi(Q)=3840$, and $d=9239$ is prime. Every prime dividing $Q$ is a quadratic residue modulo $d$. The script verifies these integer facts. Let $\mathcal C$ be the union, over $f\mid Q$, of all primitive characters of conductor $f$, including the principal character of conductor $1$.

Each character modulo $Q$ has one primitive inducing character in $\mathcal C$. If $\eta$ has conductor $f$, then

$$
L(s,\psi)=L(s,\eta)\prod_{p\mid Q,\ p\nmid f}(1-\eta(p)p^{-s}),
$$

$$
L(s,\psi\chi_d)=L(s,\eta\chi_d)\prod_{p\mid Q,\ p\nmid f}(1-\eta(p)\chi_d(p)p^{-s}).
$$

The two finite products agree because $\chi_d(p)=1$ for $p\mid Q$. Their logarithmic derivatives cancel character by character. Formula (2.4) in the edition therefore becomes

$$
c_d=\frac1{3840}\left[-\gamma-1+
\sum_{\eta\in\mathcal C}\frac{L'}L(1,\eta\chi_d)
-\sum_{\eta\in\mathcal C\setminus\{1\}}\frac{L'}L(1,\eta)\right].
$$

The twist $\eta\chi_d$ is primitive of conductor $fd$, since $(f,d)=1$. The character of conductor $1$ occurs only in the twisted sum; its untwisted contribution is supplied by the regularised zeta constant $-\gamma-1$.

There are 64 possible primitive conductors. At the factor $2^4$, their counts are $1,1,2,4$ at conductors $1,4,8,16$. At each odd prime $p\in\{3,5,7,11\}$, the counts are $1$ for conductor $1$ and $p-2$ for conductor $p$. Thus the enumeration has

$$
(1+1+2+4)(1+1)(1+3)(1+5)(1+9)=3840
$$

characters. The saved ledger contains every one, including all 64 real characters.

## Completed L-functions from the theta functional equation

Let $\chi$ be a primitive nonprincipal character of conductor $q$ and parity $a\in\{0,1\}$. Write

$$
\Lambda(s,\chi)=\left(\frac q\pi\right)^{(s+a)/2}
\Gamma\left(\frac{s+a}2\right)L(s,\chi),
\qquad
\epsilon_\chi=\frac{\tau(\chi)}{i^a\sqrt q}.
$$

Put $c=\pi/q$, $x_n=cn^2$, and

$$
I_b(x)=x^{-b}\Gamma(b,x)=\int_1^\infty e^{-xt}t^{b-1}\,dt.
$$

Splitting the Mellin integral of the theta series at $1$ and applying its functional equation to the lower half gives

$$
\Lambda(s,\chi)=
\sum_{n\ge1}\chi(n)n^a I_{(s+a)/2}(x_n)
+\epsilon_\chi\sum_{n\ge1}\overline{\chi(n)}n^a I_{(1-s+a)/2}(x_n).
$$

Both sums and their derivatives converge absolutely on every bounded set of $s$. At $s=1$, define $b_A=(1+a)/2$ and $b_B=a/2$. Then

$$
\Lambda'(1,\chi)=\frac12\sum_{n\ge1}\chi(n)n^a\partial_bI_{b_A}(x_n)
-\frac{\epsilon_\chi}2\sum_{n\ge1}\overline{\chi(n)}n^a\partial_bI_{b_B}(x_n).
$$

The desired logarithmic derivative is

$$
\frac{L'}L(1,\chi)=\frac{\Lambda'(1,\chi)}{\Lambda(1,\chi)}
-\frac12\log\frac q\pi-\frac12\frac{\Gamma'}\Gamma\left(\frac{1+a}2\right).
$$

Every denominator ball is checked to exclude zero before division. The calculation also stores a ball for every $L(1,\chi)$ and checks its nonvanishing.

## Root numbers and simultaneous character evaluation

The Gauss sums of the primitive characters of conductor $f$ are evaluated by a finite discrete Fourier transform of $e^{2\pi i r/f}$ on $(\mathbb Z/f\mathbb Z)^\times$. These are finite ball computations. The norm check $|\epsilon_\eta|^2=1$ must lie in its resulting interval for every primitive character.

For the quadratic twist, coprimality gives

$$
\tau(\eta\chi_d)=\eta(d)\chi_d(f)\tau(\eta)\tau(\chi_d)
=\eta(d)\tau(\eta)i\sqrt d.
$$

The twist has parity $1-a$, so

$$
\epsilon_{\eta\chi_d}=\eta(-d)\epsilon_\eta.
$$

For a fixed conductor, all the incomplete-gamma kernels are real. The script sums them into residue classes modulo $f$, multiplying by $\chi_d(n)$ for the twisted calculation, and then applies a product of finite one-dimensional Arb transforms. This computes every primitive character's sum from one set of kernels. Complex conjugation gives the conjugated-character sum. The exact cyclic-index convention is checked against FLINT's exact character exponents on generators for every enumerated character. No floating-point character values enter the calculation.

## The analytic tail bound

For $x\ge1$ and $0\le b\le1$,

$$
0<I_b(x)\le\frac{e^{-x}}x,
\qquad
0\le\partial_bI_b(x)\le\frac{e^{-x}}{x^2}.
$$

The second inequality follows from $\log t\le t-1$ in the defining integral. Choose an integer $N$ and verify with ball arithmetic that $cN^2\ge80$. In particular, $t e^{-ct^2}$ decreases for $t\ge N$. Since $n^a\le n$ and $x_n\ge1$ beyond $N$, either undifferentiated half of the completed function has tail at most

$$
\sum_{n>N}n e^{-cn^2}\le\int_N^\infty t e^{-ct^2}\,dt
=\frac{e^{-cN^2}}{2c}.
$$

Either differentiated half has the extra factor $1/2$, and hence tail at most $e^{-cN^2}/(4c)$. These bounds are added separately to the real and imaginary parts before assembling the completed function and its derivative. This rectangular enclosure contains the corresponding complex disc. The finite root-number balls are then multiplied in the ordinary way.

## Rigorous parameter derivatives of the incomplete gamma function

The installed runtime is python-flint 0.9.0 with FLINT 3.6.0. It supplies rigorous complex incomplete-gamma values, but lacks the parameter-jet routine documented for FLINT 3.7.0-dev. The calculation therefore encloses the derivative directly.

For $b=0$ or $1/2$, use $h=2^{-40}$ and the ball

$$
D_b(x)=\frac{\operatorname{Im}\Gamma(b+ih,x)}h.
$$

This is accompanied by an explicit truncation bound. From
$|\sin u-u|\le |u|^3/6$ and the defining integral,

$$
\left|D_b(x)-\partial_b\Gamma(b,x)\right|
\le\frac{h^2}{6}\int_x^\infty e^{-t}t^{b-1}|\log t|^3\,dt.
$$

For $x<1$, the part up to $1$ is at most $\log^4(1/x)/4$, because $t^{b-1}\le t^{-1}$. Above $1$, $t^{b-1}\le1$ and $(\log t)^3\le t^3$, so the remaining integral is at most $\int_1^\infty t^3e^{-t}\,dt=16/e<6$. Thus the radius added to $D_b(x)$ is

$$
\frac{h^2}{6}\left(\frac{\max\{0,\log(1/x)\}^4}{4}+6\right).
$$

The values themselves use the real identities
$\Gamma(0,x)=E_1(x)$,
$\Gamma(1/2,x)=\sqrt\pi\,\operatorname{erfc}(\sqrt x)$ and
$\Gamma(1,x)=e^{-x}$.
At $b=1$, integration by parts gives
$\partial_b\Gamma(1,x)=e^{-x}\log x+\Gamma(0,x)$, so no complex-step error is needed there. Finally,

$$
\partial_b I_b(x)=x^{-b}\bigl(\partial_b\Gamma(b,x)-\log x\,\Gamma(b,x)\bigr).
$$

Every real and complex operation is carried out at 192-bit midpoint precision, with Arb's propagated radii. The complex-step bound and the Gaussian-tail bound are added before the finite transforms. The decimal ledger uses outward enclosures, and the final summation reads those enclosures back, so decimal conversion is also included in the final radius.

## Independent checks and reproduction

`certify_constant.py` compares representative untwisted values with FLINT's native Hurwitz-zeta Taylor jets, and compares the quadratic character at conductor 9239 in the same way. `independent_checks.py` independently evaluates six twisted characters at conductors 27717, 36956, 46195, 73912 and 147824, covering real and complex characters, both parities, and the nontrivial root-number phase from conductor 16. All compared balls must overlap. The conjugate pairs in the full ledger are also compared, including their $L$-values and logarithmic derivatives.

The complete certificate is produced by:

```sh
python3 certify_constant.py --output constant_certificate
python3 independent_checks.py
```

The `--resume` option reads finished conductor ledgers only when their precision, step size and Gaussian cutoff agree with the current request. Each conductor file supplies the exact truncation index, the two analytic tail bounds and every character's enclosures. `summary.json` reports the complete character count and final enclosure. `certify_constant.output.txt` and `independent_checks.output.txt` record the executed runs.

## Primary references

1. NIST Digital Library of Mathematical Functions, §25.15, equations (25.15.3)–(25.15.5), for the inducing-character identity and primitive functional equation: <https://dlmf.nist.gov/25.15>.
2. FLINT, `dirichlet.h`, for exact Conrey character numbering, primitive conductors and character exponents: <https://flintlib.org/doc/dirichlet/index.html>.
3. python-flint 0.9.0, `acb`, for rigorous incomplete-gamma values and discrete Fourier transforms: <https://python-flint.readthedocs.io/en/latest/acb.html>.
4. python-flint 0.9.0, `acb_series`, for the independent Dirichlet L-function Taylor jets: <https://python-flint.readthedocs.io/en/latest/acb_series.html>.
5. FLINT, `acb_dirichlet_l_fmpq_afe_jet`, documents the newer native parameter-jet method: <https://flintlib.org/doc/acb_dirichlet/acb_dirichlet_l_fmpq_afe_jet.html>. That method is not called by this certificate. The explicit bounds above supply the derivative certificate in the installed version.

The local derivations of the two error bounds are part of this certificate. No zero-free region, generalised Riemann hypothesis, or unproved numerical stability assumption is used in them.
