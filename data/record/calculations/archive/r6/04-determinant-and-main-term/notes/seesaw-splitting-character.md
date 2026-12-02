# Gaussian splitting characters and the unfinished two-lift calculation

## The character

Let $E_0=\mathbb Q(i)$, $\mathcal O=\mathbb Z[i]$ and $\lambda=1+i$. The quotient $\mathcal O/\lambda^3$ has eight elements and four units. The residues of $1,-1,i,-i$ are distinct units, so reduction gives an isomorphism

$$
\mu_4\simeq(\mathcal O/\lambda^3)^\times.
$$

For a local unit $u\in\mathcal O_\lambda^\times$, let $\epsilon(u)$ be the Gaussian unit with the same residue. This is a multiplicative character and $\epsilon(\bar u)=\overline{\epsilon(u)}$.

Given $x\in\mathbb A_{E_0}^\times$, principality of fractional ideals gives $a\in E_0^\times$ with $v_{\mathfrak p}(a)=v_{\mathfrak p}(x_{\mathfrak p})$ at every finite prime. Thus $u=x_f/a$ belongs to $\widehat{\mathcal O}^{\times}$. Define

$$
\chi(x)=\frac{x_\infty/a}{|x_\infty/a|}\epsilon(u_\lambda)^{-1}.
$$

If $a$ is replaced by $\eta a$ with $\eta\in\mu_4$, the first factor changes by $\eta^{-1}$ and the second by $\eta$. The expression is independent of $a$. Taking the product of the chosen generators proves multiplicativity; taking $a$ equal to a principal idele proves triviality on $E_0^\times$. The resulting character is continuous and unitary. Its infinity component is $z/|z|$, its finite unit component at $\lambda$ is $\epsilon^{-1}$, and it is trivial on finite units elsewhere. Conjugation gives $\chi(\bar x)=\chi(x)^{-1}$.

The conductor is exactly $\lambda^3$. It is at most $\lambda^3$ by construction. It does not divide $\lambda^2$, because $-1\equiv1\pmod{\lambda^2}$ and $\epsilon(-1)=-1$.

## Restriction to the rational ideles

For odd rational units $n$,

$$
\epsilon(n)=
\begin{cases}1&n\equiv1\pmod4,\\-1&n\equiv3\pmod4.\end{cases}
$$

The infinity restriction is the sign character. At $2$, the rational uniformiser $2$ has character value $1$. At an odd rational prime $p$, the local restriction is unramified, and the value on the rational uniformiser is $(-1)^{(p-1)/2}$. These are the local components of the quadratic Hecke character $\omega_{E_0/\mathbb Q}$, so

$$
\chi|_{\mathbb A_\mathbb Q^\times}=\omega_{E_0/\mathbb Q}.
$$

For example, $\pi=3+2i$ is congruent to $1$ modulo $\lambda^3$. At the prime $(\pi)$ above $13$ the unramified local value is

$$
\chi_{(\pi)}(\pi)=\frac{3-2i}{\sqrt{13}}.
$$

This explicit global construction supplies a character that the finite-unramified convention in the pinned source cannot supply over $\mathbb Q(i)$.

## Four pairs of splitting characters

The classical unitary convention fixes characters restricting to $\omega^n$ and $\omega^M$ for ranks $n,M$: Gan–Qiu–Takeda, arXiv v3, §11.2, pp. 51–52, [author preprint](https://arxiv.org/pdf/1207.4709v3#page=51). Thus $\chi^n,\chi^M$ have the required restrictions. To express a pair in the skew-hermitian/hermitian convention, multiply the source form by $i$; its unitary group is unchanged.

The powers $\chi^a$ have finite conductor exponent $0$, $2$, or $3$ according as $a$ is $0$, $2$, or odd modulo $4$. For the two-lift pattern in the edition this gives:

| Arrow | Ranks | Characters | Exponents at $\lambda$ | Target Witt index | $M-w-n$ |
|---|---|---|---|---:|---:|
| $X_0\to X_1$ | $1\to12$ | $(\chi,\chi^{12})$ | $(3,0)$ | 0 | 11 |
| $X_1\to X_2$ | $12\to23$ | $(\chi^{12},\chi^{23})$ | $(0,3)$ | 0 | 11 |
| $Y_0\to Y_1$ | $2\to12$ | $(\chi^2,\chi^{12})$ | $(2,0)$ | 0 | 10 |
| $Y_1\to Y_2$ | $12\to22$ | $(\chi^{12},\chi^{22})$ | $(0,2)$ | 0 | 10 |

Here $Y_0=\langle1,-13\rangle$ and the other spaces are definite. The strong inequality $M>2n$ holds only on the first arrow of each chain: the four differences are $10,-1,8,-2$. The convergence test for the doubled theta integrals holds on all four arrows. It alone does not evaluate the original theta lifts.

## Source and level already computed

The source torus $T=\mathrm U(1)$ has three principal-level classes at $13$, namely $\mathbb F_{13}^\times/\mu_4$. The class representatives are finite norm-one ideles with local components $(2^j,2^{-j})$ at the two primes above $13$. They are not represented by rational scalar $2^j$ in $T(\mathbb Q)$.

For $\zeta^3=1$ and $\zeta\ne1$, the form taking values $1,\zeta,\zeta^2$ has cyclic trace zero and satisfies

$$
\varphi=(1-T_z)\frac{2+\zeta}{3}\varphi.
$$

With full finite stabiliser and $T(\mathbb R)$ of mass $1$, the level has volume $1/12$, each class has mass $1/12$, the source norm is $1/4$, and its level-normalised class sum is $3$.

`calculations/seesaw_checks.py` verifies the finite quotient, conductor exponents, rational-unit restriction, primary generator, torus cancellation, class masses and rank inequalities using exact integer, rational and cyclotomic arithmetic. Its output records that no global theta integral is evaluated.

## Precise remaining work

The constructed character fixes a genuine global splitting datum for each individual dual pair. A full two-lift computation still needs mutually compatible Weil models and intertwining maps across the seesaw; local Schwartz functions at $2$, $13$ and the other level places; the archimedean polynomial and Gaussian factors; a specified Bessel functional and point; all intermediate levels and their index multipliers; and the actual finite gluing coefficients. It must then evaluate both global routes at one nonzero coordinate. None of those values follows from the source norm or the conductor calculation. In particular no numerical value of $c_{\mathrm{ss}}$ is asserted.

There are two rigorous obstructions to treating this as an instance of the pinned admissible data:

1. `New/Reduction/Data/Magnitudes.lean`, lines 435–436, proves $10000\le m$ for those data, excluding $m=2$.
2. `Lib/Weil/Construction/WeilData.lean`, lines 53–65, imposes finite-unramified splitting characters with the prescribed infinity type. Over $\mathbb Q(i)$, the principal unit $i$ would then have value $i$ or $-i$, contradicting triviality on the field. The `WeilData` structure, lines 69–92, also requires a primitive $5040$th root of unity, absent from $\mathbb Q(i)$.

These obstructions concern the packet's specialised data. Classical unitary theory permits the ramified character just constructed; they do not prove that a classical two-lift example is impossible. The new nonvanishing result for the actual admissible family is established separately in `seesaw-nonvanishing.md`.
