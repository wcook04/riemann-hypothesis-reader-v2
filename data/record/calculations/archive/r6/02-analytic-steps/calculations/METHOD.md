# Certified prime sums through $10^{13}$

The calculation fixes $Q=18480$, $d=9239$, and $\varphi(Q)=3840$. It proves

$$
|R(y)|<\frac{2}{3\sqrt y}\qquad(10^8\le y\le10^{13},\ y\in\mathbb R).
$$

It also gives certified signs at 50 printed cutoffs, including the first inert
cube $21121^3=9422007154561$ and the adjacent integers. The terminal value is

$$
0.11372301815<\sqrt{10^{13}}R(10^{13})<0.11372301816.
$$

The constant is the supplied round-5 interval for $c_{9239}$, with radius below
$4\cdot10^{-22}$. Its complete 64-conductor ledger is preserved under
`inherited_constant/constant_certificate/`. The ledger verification recomputes
character coverage, checks all 7679 denominator balls, checks the character
differences, and re-sums the interval. This run does not repeat the underlying
theta-integral evaluations of the $L$-functions. Their original evaluator is
included as `inherited_constant/certify_constant.py`.

## Reproduction

From a machine with a C++17 compiler, binary long double with a 64-bit
significand, and Python with `python-flint`, run:

```sh
python3 calculations/run_grid.py
```

`RUN_RECEIPT.json` records the compiler, runtime versions and hashes. The C++
source checks its significand and radix at compilation and the rounding mode
at execution. It is compiled with fast-math and arithmetic contraction
disabled. Finite sums use no library logarithm. The final interval operations
use Arb at 256 bits. A platform using a different long-double format must change
and reprove the rounding bounds before running this certificate.

## Exact prime enumeration

Only integers $1+Qk$ occur. There are 541125542 such integers, including $1$,
at or below $10^{13}$. The program sieves their indices in blocks of $2^{23}$.
An ordinary Eratosthenes sieve supplies every prime through
$\lfloor\sqrt{10^{13}}\rfloor=3162277$. For every such $p\nmid Q$, the composite
indices lie in the single class

$$
k\equiv-Q^{-1}\pmod p.
$$

The first marking is chosen so that $1+Qk\ge p^2$. Every composite in the
progression has a prime divisor at most its square root, so it is marked;
every marked integer is a proper multiple of a prime. The integer $1$ is
removed separately. This uses exact unsigned integer arithmetic within the
64-bit range.

A second complete run uses blocks of $2^{22}$, marks every multiple including
each base prime, and then restores those base primes that belong to the
progression. The two runs give byte-identical counts and hexadecimal sums at
all 3194 cutoffs. The total is 90122833 progression primes, of which 45063068
are inert. The quadratic-character lookup table is constructed from squares
modulo $9239$ and checked at every residue against Euler's criterion.

Higher prime powers are enumerated separately with exact character weights.
The exhaustive list through $10^{13}$ is

| Power | Weight | First cutoff |
| --- | --- | --- |
| $9239^2$ | $\log 9239$ | $85359121$ |
| $21121^3$ | $2\log 21121$ | $9422007154561$ |

At equality with the cutoff, the ramp is zero. The table includes the cube at
its exact endpoint with this zero contribution.

## A uniform bound for the logarithm routine

Write $n=2^e m$, where $1\le m<2$ and $8\le e\le43$. Choose
$c=1+k/256\le m<c+1/256$. Both $m$ and $c$ are exactly representable in the
working format. Then

$$
z=\frac{m-c}{m+c},\qquad 0\le z<\frac1{512},
$$

and

$$
\log n=e\log2+\log c+
2\left(z+\frac{z^3}{3}+\frac{z^5}{5}+\frac{z^7}{7}\right)+\rho,
\qquad
0\le\rho<\frac{2}{9\cdot512^9(1-512^{-2})}.
$$

The constants $\log2$ and $\log c$ are replaced by
$2^{-64}\lfloor2^{64}\log2\rfloor$ and
$2^{-64}\lfloor2^{64}\log c\rfloor$. Arb verifies all 257 floor values. They
are stored as exact unsigned integers and scaled by an exact power of two.

Put $u=2^{-64}$. For each rounded operation the error is bounded by $u$ times
the magnitude of its unrounded result. The rational calculation in
`check_log_error.py` propagates value bounds and absolute error bounds through
the operations used by `fast_log`. For addition and multiplication it uses

$$
E_{a+b}\le E_a+E_b+u(M_a+M_b+E_a+E_b),
$$

$$
E_{ab}\le M_aE_b+M_bE_a+E_aE_b+
u(M_aM_b+M_aE_b+M_bE_a+E_aE_b),
$$

where $|a|\le M_a$ and $|b|\le M_b$. For division it additionally uses the
positive lower bound $m_b$ on the denominator and $E_b<m_b$:

$$
E_{a/b}\le\frac{E_a}{m_b-E_b}
+\frac{M_aE_b}{m_b(m_b-E_b)}
+u\frac{M_a+E_a}{m_b-E_b}.
$$

These are evaluated as exact rational inequalities, including the initial
bounds $|m-c|<1/256$ and $m+c\ge2$. The result, including the Taylor tail,
is below $600u<2^{-54}$. Thus the routine has the uniform absolute error

$$
|\widehat{\log n}-\log n|<\eta,
\qquad\eta=2^{-54}.
$$

As an implementation check, Arb also verifies 36222 integer inputs: the table
boundaries and adjacent integers, and 10000 deterministic sample integers.
The largest observed error is below $4.282\cdot10^{-18}$. The uniform proof,
rather than the sample, supplies the error used in the certificate.

## Summation error

For the inert progression primes $p\le y$, the program accumulates

$$
A(y)=\sum\frac{2\log p}{p},\qquad B(y)=\sum2\log p.
$$

The accumulator merges equal-sized blocks. Each stored block is a binary
tree sum; the occupied blocks are then added to obtain the requested prefix.
There are fewer than $2^{30}$ terms, so every input traverses fewer than 64
rounded additions. For nonnegative inputs, the relative error is at most

$$
\gamma_{64}=\frac{64u}{1-64u}.
$$

With $M=\lfloor(y-1)/Q\rfloor$, the elementary harmonic bound gives

$$
\sum_{p\le y}\frac2p
\le\frac2Q\sum_{k=1}^{M}\frac1k
\le H(y):=\frac2Q(1+\log M).
$$

Since $\log p+\eta<32$, the total errors are bounded by

$$
E_A=(\eta+32u)H(y)+\gamma_{64}(32+\eta)(1+u)H(y),
$$

$$
E_B=2N(y)\eta+2\gamma_{64}N(y)(32+\eta),
$$

where $N(y)$ is the exact inert-prime count. The factor $2$ is an exact binary
scaling. The first term in $E_A$ includes the division by $p$; the first term
in $E_B$ needs no such division. All finite sums are exported as exact
hexadecimal floating-point numbers and parsed as rationals. Arb adds $E_A$
and $E_B$, evaluates $A-B/y$, adds the higher-power terms, and subtracts
$\log y/3840+c_{9239}$. These bounds include cancellation in the final
subtraction because the calculation propagates absolute intervals.

The new enclosures at $10^8,10^9,10^{10}$ contain the original full-Arb sums
from the independent Python progression sieve, and the exact prime counts
agree.

## Passing from the grid to every real cutoff

Every coefficient in $S_d$ is nonnegative, so $S_d$ is nondecreasing. For
$a\le y\le b$ this gives

$$
R(a)-h\le R(y)\le R(b)+h,
\qquad h=\frac{\log(b/a)}{3840}.
$$

In addition to the 50 printed cutoffs, the grid contains the squares of
$10000,11000,\ldots,3162000$. Together with the final cutoff $10^{13}$,
there are 3194 distinct grid points. For every adjacent pair the interval
calculation verifies

$$
\sqrt b\,(R(a)-h)>-\frac23,
\qquad
\sqrt b\,(R(b)+h)<\frac23.
$$

It follows that $|R(y)|<2/(3\sqrt b)\le2/(3\sqrt y)$ throughout the interval.
The global interpolation bounds lie between $-0.536831$ and $0.634621$.
`continuous_interval_certificate.json` retains all 3193 inequalities.

The displayed 50 values are rounded to nine decimal places; each has certified
absolute error less than $10^{-9}$. Their signs imply at least four distinct
zeros of the continuous function $R$ in

$$
(9\cdot10^9,10^{10}),\quad(2\cdot10^{10},3\cdot10^{10}),\quad
(10^{11},2\cdot10^{11}),\quad(2\cdot10^{11},3\cdot10^{11}).
$$

Both the uniform inequality and these sign changes concern the stated finite
range. They provide no value of the eventual threshold in the goal and no
zero-free box for the twists.
