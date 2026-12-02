# Exact valuations on an infinite subsequence of theta derivatives

This is a mathematical corollary of the pinned one-variable normal form. It does not assert a new compiled Lean theorem. The normalisation is the one in Step 6: $d$ is a prime congruent to $7$ modulo $8$, $\theta(0)=1$, and the marked CM lattice satisfies $\wp''(t_0)=2$.

## Statement

Let $p$ be inert in $\mathbb Q(\sqrt{-d})$, and normalise $v_p(p)=1$ at any of the $p$-adic embeddings used in the normal-form theorem. Since $2$ splits when $d\equiv7\pmod8$, the inert prime $p$ is odd. For every integer $m\ge1$,

$$
v_p\!\left(\theta^{(m(p+1))}(0)\right)
=v_p\!\left((m(p+1))!\right)-v_p(m!)-m.
$$

In particular these derivatives are nonzero. If $s_p(a)$ is the sum of the base-$p$ digits of $a$, the valuation also equals

$$
\frac{m+s_p(m)-s_p((p+1)m)}{p-1}
=v_p(m!)+v_p\binom{(p+1)m}{m}.
$$

The second equality follows from $v_p((pm)!)=m+v_p(m!)$. It makes nonnegativity explicit.

## The formal-series lemma

Let $\mathcal O$ be a valuation ring in a characteristic-zero valued field, let $r\ge1$ be an integer, and suppose

$$
F(z)=W(z)\exp(cX(z)),\qquad W\in\mathcal O[[z]],\quad W(0)=1,
$$

where $v(c)<0$ and $X(z)\in z^r\mathcal O[[z]]$ has a unit coefficient $\lambda$ at $z^r$. Then

$$
v([z^{mr}]F)=m\,v(c)-v(m!)\qquad(m\ge1).
$$

To prove this, expand the exponential. Powers $X^k$ with $k>m$ cannot contribute in degree $mr$. The term with $k=m$ contributes exactly $c^m\lambda^m/m!$, because its lowest possible degree is $mr$ and $W(0)=1$. Every term with $k<m$ has valuation at least $k\,v(c)-v(k!)$. Its difference from the candidate minimum is

$$
(k-m)v(c)+v(m!)-v(k!)>0.
$$

The first summand is positive, and the second is nonnegative. Thus one term has strictly smallest valuation and cannot cancel. Only finitely many terms occur in the coefficient, so the proof uses formal series and requires no analytic convergence.

## Obtaining exact order $p+1$ from the normal form

Put $r=p+1$ and choose $\varpi$ as in the pinned theorem, so

$$
v_p(\varpi)=\frac1{p^2-1},\qquad
c=\frac{\varpi^{p+1}}p,\qquad
v_p(c)=\frac1{p-1}-1<0.
$$

The theorem provides

$$
\theta(\varpi z)=W(z)\exp(c\Xi(z)),
$$

with $W,\Xi\in\mathcal O[[z]]$ and $\Xi(0)=0$. Comparing constant coefficients and using $\theta(0)=1$ gives $W(0)=1$. Modulo $p\mathcal O[[z]]$, the exponent is a sum of $(z^{p^h}z)^{p^j}$ with $h\ge1$ odd. Its coefficient at the first possible degree $r=p+1$ is a unit.

Consequently every coefficient of $\Xi$ in positive degree below $r$ is divisible by $p$. Let $R$ be the polynomial consisting of those coefficients divided by $p$, and put $\Xi_0=\Xi-pR$. Then $R(0)=0$, $\Xi_0\in z^r\mathcal O[[z]]$, and $[z^r]\Xi_0$ is a unit. Moreover

$$
\theta(\varpi z)=W_0(z)\exp(c\Xi_0(z)),
\qquad W_0=W\exp(\varpi^{p+1}R).
$$

The coefficient of $R^k$ in the extra exponential has valuation

$$
\frac{k}{p-1}-v_p(k!)=\frac{s_p(k)}{p-1}\ge0.
$$

It follows coefficientwise that $W_0\in\mathcal O[[z]]$ and $W_0(0)=1$. This absorption is the step needed when starting from the displayed normal form, whose congruence alone need not make the lower coefficients of the original $\Xi$ zero. Alternatively the canonical exponent in the source already has no terms below $p+1$.

Apply the formal-series lemma with $F(z)=\theta(\varpi z)$ and $n=mr$. Since

$$
[z^n]\theta(\varpi z)=\frac{\theta^{(n)}(0)}{n!}\varpi^n,
$$

the derivative valuation is

$$
v_p(n!)-\frac{n}{p^2-1}
  +m\left(\frac1{p-1}-1\right)-v_p(m!)
=v_p(n!)-v_p(m!)-m.
$$

## Consequences and checks

For $1\le m<p$, this gives valuation zero, recovering the finite block stated in the supplied notes. For $m=p^e$ it gives

$$
v_p\!\left(\theta^{((p+1)p^e)}(0)\right)
=\frac{p^e-1}{p-1}.
$$

For fixed $p$ and $n=m(p+1)\to\infty$, the formula gives $v_p(\theta^{(n)}(0))=n/(p^2-1)+O_p(\log n)$. The elliptic-model rate in Step 6 is $np/(p^2-1)$. At $p=19$, the derivative orders $20,360,380,7220$ have respective valuations $0,0,1,20$, while the corresponding elliptic floors are $1,19,20,381$. These are values of the derived formula, with its hypotheses, rather than measurements of an unnormalised model.

`theta_valuation_checks.py` verifies 104 coefficients by an independent exact recurrence for the exponential in $\mathbb Q_p(\varpi)$ with $\varpi^{p^2-1}=p$. It tests $p=3,5,19$, nonconstant integral $W$, higher terms of $\Xi$, and nonzero $p$-divisible lower terms requiring absorption. It also verifies 7,000 instances of the factorial, digit-sum and binomial expressions. These finite checks test the calculation; the preceding proof establishes every $m$.

## Pinned source evidence

All source references below use revision `72fead102f663d5c7a407964a13dc0cf9d977207`.

- `grh/src/New/Derivatives/FormalGroup/Exponent.lean:693–709`, `New.CMLattice.exists_exponent_tsum`: integral factors, the scale, sparse reduction and unit coefficients.
- `grh/src/Lib/CM/Sigma/ThetaSections.lean:82`, `New.CMLattice.theta_zero`: the normalisation $\theta(0)=1$, which together with $\Xi(0)=0$ implies $W(0)=1$.
- The inert branch of its proof, `Exponent.lean:738–747`, chooses the canonical integral exponent and a common unit coefficient.
- `Exponent.lean:389–400`, `New.CMLattice.coeff_exponentSeries_eq_zero_of_lt`: exact vanishing below the least flat degree; for an inert prime this degree is $p+1$.
- `Exponent.lean:563–588`, `New.CMLattice.norm_coeff_exponentSeries_eq_one`: the degree-$p+1$ coefficient has norm one.
- `grh/src/New/Derivatives/FormalGroup/FrobeniusCongruence.lean:416` and the surrounding proof provide the unit coefficient of the translated elliptic function used to prove the exponent's unit coefficient.

The supplied source theorem and its hypotheses were inspected. No Lean toolchain, project rebuild or new kernel replay was run for this corollary.
