# Choosing the detector and mean exponents independently

The theta argument for the [choice of the prime](#mark:thm:choice) gives a family of bounds when its two exponents are chosen separately. Fix $Q=18480$, $\frac12<\beta<1$ and $A\ge0$, and put

$$
\delta=\frac{\beta-\frac12}{9},\qquad
w_0=\frac{2\beta-1}{3}=6\delta.
$$

Let $\chi_d$ be the quadratic character modulo the prime $d$. Write $B_A(X)$ for the number of primes $d\le X$, $d\equiv9239\pmod Q$, for which some character $\xi\bmod Q$ has a zero of $L(s,\xi\chi_d)$ with $\Re s\ge\beta$ and $|\Im s|\le A\log X$. Each prime is counted once.

For any fixed $r,\varepsilon$ satisfying

$$
0<\varepsilon<r,\qquad
\pi A<w_0-2r(1-w_0),
$$

the conclusion is

$$
B_A(X)\ll_{Q,\beta,A,r,\varepsilon}
X^{1-(r-\varepsilon)/2}.
$$

All parameters are fixed before $X$ increases. The implied constant may depend on their choices.

## The detector at an arbitrary exponent

For coefficients $|c(n)|\le1$ and parity $j\in\{0,1\}$, define

$$
\theta_c(u)=u^{1/2}\sum_{n\ge1}c(n)(nu)^je^{-\pi n^2u^2},\qquad
J(c,T)=\int_{1/T}^{\infty}
\bigl(|\theta_c(u)|+|\theta_{\mu c}(u)|\bigr)\frac{du}{u},
$$

where $\mu$ is the Möbius function. Let $\chi$ be primitive and nonprincipal, of conductor $q\le T^2$ and parity $\chi(-1)=(-1)^j$. Thus $T\ge1$. Set

$$
\Gamma_j(z)=\frac12\pi^{-(z+j)/2}\Gamma\left(\frac{z+j}{2}\right),
\qquad
M(z)=\int_{1/T}^{\infty}\theta_{\mu\chi}(u)u^{z-1/2}\frac{du}{u}.
$$

Suppose $J(\chi,T)\le T^r$. Apply the three-lines theorem to

$$
\Psi(z)=\Gamma_j(z)L(z,\chi)M(z)-\Gamma_j(z)^2
$$

on $\frac12\le\Re z\le2$. On the right boundary, the complete Mellin transform of $\theta_{\mu\chi}$ is $\Gamma_j/L$. The Gaussian bound $|\theta_c(u)|\le3u^{-1/2}e^{-u}$ bounds the omitted integral by $3/T$ and $|\Gamma_jL|$ by $3$. Hence $|\Psi|\le9/T$ there.

On the left boundary, the theta functional equation folds the integral at $q^{-1/2}$. For complex $\chi$ it introduces $\overline\chi$; the real Gaussian weight gives $|\theta_{\overline\chi}|=|\theta_\chi|$. Since $q^{-1/2}\ge1/T$, we obtain $|\Gamma_jL|\le2J$ and $|M|\le J$. If $G_j$ bounds $|\Gamma_j|$ on the strip, then

$$
|\Psi|\le2T^{2r}+G_j^2\le C_jT^{2r},\qquad C_j=9+G_j^2.
$$

The Mellin integrals are holomorphic and bounded on the strip. At a zero $s$ with $\Re s\ge\beta$, nonvanishing for $\Re s\ge1$ confines $\Re s$ to $[\beta,1]$. With $w=(\Re s-\frac12)/(\frac32)\ge w_0$, three-lines gives

$$
|\Gamma_j(s)|^2\le C_jT^{2r(1-w)-w}
\le C_jT^{-k},\qquad k=w_0-2r(1-w_0).
$$

The constant is independent of $\chi,q,T,s$. This is the interpolation calculation in the proof of the [formal detector](#lean:New.three_lines_bound_of_LFunction_eq_zero), with its threshold exponent left free.

The bound used to establish that $\Psi$ is bounded on the strip may depend on $\chi$ and $T$. Three-lines uses that bound to ensure applicability; its conclusion uses the two displayed boundary bounds. Taking the larger of the two parity constants therefore gives one constant for the entire family.

## Growing height and the mean estimate

[Uniform vertical Stirling](https://dlmf.nist.gov/5.11.E9), followed by continuity for bounded imaginary part, gives an absolute $c>0$ such that

$$
|\Gamma_j(\sigma+it)|^2\ge
c(1+|t|)^{-1/2}e^{-\pi|t|/2}
$$

for $j=0,1$ and $\frac12\le\sigma\le1$. Take $T^2=QX$. On $|t|\le A\log X$, the ratio of the detector's upper bound to this lower bound is

$$
O_{Q,\beta,r}\left((1+A\log X)^{1/2}
X^{-(k-\pi A)/2}\right).
$$

If $k>\pi A$, it tends to zero. A zero in the stated region therefore forces $J(\chi,T)>T^r$ once $X$ exceeds a threshold uniform in the character and conductor. The strict inequality leaves a positive power of $X$ to absorb the logarithm.

For every $\varepsilon>0$, the [mean estimate](#lean:New.sum_thetaTailIntegral_le) gives

$$
\sum_{1\le v\le T^2}J(\alpha_v,T)
\ll_{\varepsilon}T^{2+\varepsilon},\qquad
\alpha_v(n)=\alpha(n)\left(\frac{-v}{n^\circ}\right),\quad |\alpha(n)|\le1,
$$

where $n^\circ$ is the odd part of $n$. Its constant is uniform over bounded complex coefficients and the two parities. It contains no height parameter.

To see why every positive $\varepsilon$ is allowed, expand the theta mean square. When $(nm)^\circ$ is a square, write $n=2^ahb^2$ and $m=2^{a'}hc^2$, where $h$ is odd and squarefree and $b,c$ are odd. For $\sigma=\frac12+\varepsilon$, the pair sum of $(nm)^{-\sigma}$ is bounded by two geometric series and three convergent series with exponent $2\sigma$. The inner character sum is at most $T^2$. Bounding each Gaussian weight by a constant times its argument to the power $-\sigma$ leaves the factor $u^{-2\varepsilon}$.

For the remaining pairs, Pólya-Vinogradov bounds the character sum by $O_\varepsilon((nm)^{1/2+\varepsilon/2})$. Bounding each Gaussian weight by a constant times its argument to the power $-\frac32-\varepsilon$ leaves

$$
u^{-2-2\varepsilon}(nm)^{-1-\varepsilon/2}.
$$

The pair weight is summable, and $u^{-2}\le T^2$ for $u\ge1/T$. Thus both contributions are $O_\varepsilon(T^2u^{-2\varepsilon})$. Absolute convergence justifies the expansion. Cauchy-Schwarz gives the first moment $O_\varepsilon(T^2u^{-\varepsilon})$, and

$$
\int_{1/T}^{\infty}u^{-1-\varepsilon}\,du
=\frac{T^\varepsilon}{\varepsilon}
$$

gives the displayed integral bound. The same proof applies after multiplying the coefficients by $\mu$.

For a fixed $\xi$, let $\xi^*$ be its primitive inducing character, with conductor $q_\xi\mid Q$. An eligible $d$ is coprime to $Q$, so $\psi_d=\xi^*\chi_d$ is primitive and nonprincipal of conductor $q_\xi d\le QX$. The removed Euler factors are nonzero in $\Re s>0$, so a zero of $L(s,\xi\chi_d)$ transfers to $L(s,\psi_d)$. The parity is fixed as $d$ varies. Quadratic reciprocity gives $\alpha_d=\psi_d$ when $\alpha=\xi^*$.

Every bad prime for this character therefore contributes more than $T^r$ to the nonnegative mean. Dividing gives $O(T^{2+\varepsilon-r})$ primes. Substituting $T^2=QX$ and summing over the $\varphi(Q)$ characters proves the asserted count. Increasing the constant covers the smaller cutoffs.

The strict inequality $\varepsilon>0$ is used in the convergent series and the integral. Constants can grow as $\varepsilon$ decreases; each choice below makes it a fixed positive number depending only on the prescribed parameters.

## Explicit choices of the exponents

To retain the original saving $\delta/2$, suppose

$$
0\le A<\frac{4\delta+12\delta^2}{\pi}.
$$

Put $m_\delta=4\delta+12\delta^2-\pi A>0$ and choose

$$
\varepsilon=\frac{m_\delta}{4(1-6\delta)},\qquad
r=\delta+\varepsilon.
$$

Then $(r-\varepsilon)/2=\delta/2$, while

$$
k-\pi A=m_\delta-2\varepsilon(1-6\delta)
=\frac{m_\delta}{2}>0.
$$

Allowing a smaller saving gives the larger range $0\le A<w_0/\pi$. Indeed, put $m=w_0-\pi A>0$ and choose

$$
r=\frac{m}{4(1-w_0)},\qquad
\varepsilon=\frac r2.
$$

These choices give $k-\pi A=m/2$ and saving

$$
\eta=\frac{r-\varepsilon}{2}
=\frac{w_0-\pi A}{16(1-w_0)}>0.
$$

At $\beta=\frac34$, we have $\delta=1/36$ and $w_0=1/6$. The saving $1/72$ is retained for $A<13/(108\pi)$, and some positive saving exists for every $A<1/(6\pi)$. For example, $A=1/(8\pi)$ permits $r=1/80$ and $\varepsilon=1/160$, giving $B_A(X)\ll X^{319/320}$.

The original choices $r=2\delta$ and $\varepsilon=\delta$ give the same saving $\delta/2$ with the smaller height range $A<(2\delta+24\delta^2)/\pi$. Choosing the mean exponent closer to zero permits a smaller detection threshold while preserving the difference $r-\varepsilon$ that determines the saving.

## Heights attached to individual primes

If an eligible $d\le X$ fails zero-freeness up to height $A\log d$, it also fails at height $A\log X$. Thus the fixed set of primes failing at their own heights has counting function $O(X^{1-\eta})$. Its sum of $(\log d)/d$ converges by dyadic summation, whereas the corresponding sum over the eligible progression diverges. Infinitely many primes therefore have every twist zero-free up to their own height $A\log d$.

The [formal density theorem](#lean:New.zero_density_quadTwist) fixes $H$ before choosing the prime. The independent parameter choices and Stirling comparison above are handwritten consequences of its proof estimates.
