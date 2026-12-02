# A simultaneous interval certificate for a fixed twisting prime

The functions tested are the primitive twists of the characters modulo
$Q=18480$ by the quadratic character $\chi_d$, where $d=9239$.
The tested rectangle is

$$
\mathcal R=\{s:3/4\le\operatorname{Re}s\le5/4,
                    \ |\operatorname{Im}s|\le1\}.
$$

This document proves the analytic bounds used by
`numerical/batch_theta_contour.py`. The numerical results are recorded
separately for each primitive inducing conductor. A family conclusion requires
the complete enumeration and a successful certificate for every orbit.

## Primitive characters and the root number

Let $f\mid Q$ and let $\eta$ be a primitive character of conductor $f$.
The character $\chi=\eta\chi_d$ is primitive of conductor $q=fd$, since
$(f,d)=1$. The script enumerates the primitive characters of every divisor
$f$ using FLINT's exact conductor and Conrey character conventions.
The allowed inducing conductors are the $64$ divisors $f\mid Q$ with
$f\not\equiv2\pmod4$. They account for $3840$ characters, including $64$
real characters and hence $1952$ conjugation orbits.

Write $a_\eta\in\{0,1\}$ for the parity of $\eta$. Every prime dividing
$Q$ is a quadratic residue modulo $d$, so $\chi_d(f)=1$. Since
$d\equiv3\pmod4$, $\tau(\chi_d)=i\sqrt d$ and the twist has parity
$a=1-a_\eta$. The product formula for Gauss sums gives

$$
\tau(\eta\chi_d)=\eta(d)\chi_d(f)\tau(\eta)\tau(\chi_d),
\qquad
\epsilon_{\eta\chi_d}=\eta(-d)\epsilon_\eta.
$$

The finite Gauss sum for $\epsilon_\eta$ is evaluated in complex balls.
The group Fourier-transform convention is checked with exact character
exponents on generators. Its norm enclosure contains $1$ for every primitive
character. The assertion $|\epsilon_\chi|=1$ in the analytic estimates is the
primitive Gauss-sum identity. Finite rounding errors in the computed root
number are retained in the complex ball used for evaluation.

## The completed function

Put

$$
\Lambda(s,\chi)=
 \left(\frac q\pi\right)^{(s+a)/2}
 \Gamma\left(\frac{s+a}{2}\right)L(s,\chi),
\qquad c=\frac\pi q,
$$

and define

$$
 I_b(x)=\int_1^\infty e^{-xt}t^{b-1}\,dt
       =x^{-b}\Gamma(b,x),\qquad x>0.
$$

Splitting the Mellin integral of the theta series at $1$ and using the
primitive theta transformation gives

$$
\Lambda(s,\chi)=
 \sum_{n\ge1}\chi(n)n^a I_{(s+a)/2}(cn^2)
 +\epsilon_\chi\sum_{n\ge1}\overline{\chi(n)}n^a
        I_{(1-s+a)/2}(cn^2).
$$

Both series converge absolutely and locally uniformly in $s$, so they define
an entire function. The completed function and $L(s,\chi)$ have the same
zeros in $\mathcal R$, since the gamma and conductor factors are finite and
nonzero there. All the twisted characters are nonprincipal.

For a fixed conductor, the kernels are accumulated by residue class modulo
$f$ and transformed over the finite character group. The kernel in the
second sum is complex, so its transform is taken at the index of
$\overline\eta$. It is not obtained by conjugating a transform at the same
complex value of $s$. This distinction is made explicitly in the code.

The samples for conjugate characters satisfy
$\Lambda(\bar s,\bar\chi)=\overline{\Lambda(s,\chi)}$.
Consequently the second half of each circle is filled from the independently
computed first-half samples of the conjugate character. The real-axis
samples are evaluated directly for all characters.

## Finite theta sums and their tails

The sample circle is $s=1+r\exp(2\pi i j/N)$, with $r=17/16$ and $N=48$.
On this circle both incomplete-gamma parameters have real part below $2$.
For $x\ge1$,

$$
 |I_b(x)|\le I_2(x)=e^{-x}\left(\frac1x+\frac1{x^2}\right)
 \le2e^{-x},\qquad \operatorname{Re}b\le2.
$$

For each conductor the program chooses an integer $K$ and verifies with
Arb that $cK^2\ge40$. It sums the terms $1\le n\le K$, including the
term at $K$. Since $te^{-ct^2}$ decreases for $t\ge K$, the tail of
either half satisfies

$$
 \left|\sum_{n>K}\chi(n)n^a I_b(cn^2)\right|
 \le2\sum_{n>K}n e^{-cn^2}
 \le2\int_K^\infty t e^{-ct^2}\,dt
 =\frac{e^{-cK^2}}c.
$$

The same bound holds with $\bar\chi$. The final real and imaginary
components of each half are enlarged by this amount before multiplication
by the computed root-number ball. This square contains the complex disc
specified by the estimate. The tail is added after the finite character
transform, once for each character. No tail is multiplied by the number of
characters.

Every finite operation, including $\pi$, the circle roots of unity, the
incomplete gamma function, the positive real logarithm of $cn^2$ and both
finite Fourier transforms, uses Arb complex balls. A floating-point square
root only proposes $K$; the subsequent ball inequality verifies the exact
truncation condition.

## The Cauchy bound

On $|s-1|\le R=6$, the real parts of both parameters in the theta formula
are at most $4$. For $x>0$,

$$
 |I_b(x)|\le\int_1^\infty e^{-xt}t^3\,dt
 \le\int_0^\infty e^{-xt}t^3\,dt=\frac6{x^4}.
$$

Using $n^a\le n$, $|\chi(n)|\le1$, $|\epsilon_\chi|=1$ and
$\zeta(7)<1+\int_1^\infty t^{-7}\,dt=7/6$, we obtain

$$
 |\Lambda(s,\chi)|\le
 12\left(\frac q\pi\right)^4\zeta(7)
 <14\left(\frac q\pi\right)^4=:M_q.
$$

This bound holds on the entire closed disc. It does not depend on the
character, its parity, or a zero-free region.

## Discrete Fourier coefficients and aliasing

Write $\Lambda(1+z,\chi)=\sum_{k\ge0}a_kz^k$. Cauchy's inequality on
the outer circle gives $|a_k|\le M_qR^{-k}$. Define the exact discrete
Fourier coefficients from the inner circle by

$$
 b_k=\frac1{Nr^k}\sum_{j=0}^{N-1}
       \Lambda(1+r e^{2\pi i j/N},\chi)e^{-2\pi i jk/N},
 \qquad 0\le k<N.
$$

Absolute convergence at $r<R$ permits rearrangement, giving

$$
 b_k=a_k+\sum_{\ell\ge1}a_{k+\ell N}r^{\ell N}.
$$

The polynomial $P(z)=\sum_{k=0}^{N-1}b_kz^k$ is therefore an
approximation to the completed function. Every point of $\mathcal R$ has
$|z|\le\rho=\sqrt{17}/4<r$. On that disc the aliasing and Taylor-tail
bounds give

$$
 |\Lambda(1+z,\chi)-P(z)|\le E_q,
$$

$$
 E_q=\frac{M_q}{1-\rho/R}
 \left(
 \frac{(r/R)^N}{1-(r/R)^N}+(\rho/R)^N
 \right).
$$

The first summand bounds the difference between the Fourier coefficients
and the first $N$ Taylor coefficients. The second bounds the terms of
degree at least $N$. The polynomial coefficients stored in the certificate
are balls enclosing the exact $b_k$. Their numerical radii are retained
whenever the polynomial is evaluated; they are not omitted from $E_q$.
The displayed $E_q$ bounds the analytic approximation error for the exact
polynomial whose coefficients lie in those balls.

## The contour count

The rectangle is traversed counterclockwise, starting at $3/4-i$.
Each edge is bisected until its complete segment image is enclosed in a
ball satisfying

$$
 |P(s-1)|>E_q,
 \qquad
 \operatorname{Re}\frac{P(s-1)}{P(a-1)}>0
 \quad\hbox{for every }s\in[a,b].
$$

The first inequality permits Rouché's theorem for $\Lambda$ and $P$.
The second places the whole image of the segment in one open half-plane
after rotation. Thus the principal argument of $P(b-1)/P(a-1)$ is the
continuous argument change on that segment. The sum of these ball-enclosed
increments, divided by $2\pi$, must contain a unique integer. This is the
number of zeros inside the rectangle. The strict modulus inequalities
also exclude boundary zeros.

Before inserting the segment interval, the program composes $P$ with
the affine polynomial $z\mapsto m-1+z$, where $m=(a+b)/2$. Evaluation
on the centred segment then uses the local Taylor coefficients of the
same polynomial. This accounts for cancellation before interval
evaluation and preserves the enclosure. Endpoint argument increments
are evaluated from the original polynomial.

The complete partition is retained as triples `(edge, cell, depth)`.
A triple denotes the dyadic interval
$[\mathrm{cell}/2^{\mathrm{depth}},
(\mathrm{cell}+1)/2^{\mathrm{depth}}]$ on that oriented edge.
The JSON list is compressed with zlib and encoded in base64; its
uncompressed SHA-256 digest is included. The replay checks that the
partition covers the four edges once, with no gaps or overlaps, and
recomputes the interval image, the two strict inequalities and the winding
number from the stored coefficient enclosures. At $256$ bits it also
reconstructs the DFT coefficients from the exported circle-value balls
and takes their union with the exported coefficient balls before doing
the contour calculations. The source digests are checked against the
delivered generator and character-transform code.

Every orbit also checks the polynomial at $s=1$ against the separate
192-bit all-character centring computation, allowing the analytic error
$E_q$. This is a diagnostic of the character convention and
completed-function normalisation. The contour proof uses the enclosed
circle values and the analytic approximation error.

## Passing from the rectangle to the required box

If the zero count is $0$ for all $1952$ conjugation orbits, then each
primitive twist is nonzero on $\mathcal R$. The Euler product supplies
nonvanishing for $\operatorname{Re}s>1$, so the conclusion extends to
$\operatorname{Re}s\ge3/4$, $|\operatorname{Im}s|\le1$.
The finite Euler factors which induce a primitive character to modulus
$Qd$ are nonzero for $\operatorname{Re}s>0$. The same conclusion therefore
holds for all $3840$ twists appearing in the fixed-modulus remainder.

## Source and reproducibility

The primitive functional equation and the inducing-character identity are
given in NIST DLMF §25.15, equations (25.15.4) and (25.15.5),
<https://dlmf.nist.gov/25.15>. The bounds and the Fourier aliasing estimate
above are derived here. The functions use python-flint 0.9.0 and FLINT
3.6.0. No development-only Taylor-jet interface is required.

The exact current program is `numerical/batch_theta_contour.py`;
`numerical/run_theta_family.py` runs independent conductor batches and
retains their progress. The per-conductor files contain the source digests,
the primitive characters, coefficient enclosures, numerical error bounds,
contour partitions and individual zero counts. The older single-character
Hurwitz-jet computation at conductor $406516$ supplies an additional
independent check of one new orbit.
