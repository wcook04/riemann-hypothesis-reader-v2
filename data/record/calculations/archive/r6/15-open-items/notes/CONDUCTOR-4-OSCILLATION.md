# The finite conductor-four envelope and its possible extension

The constant $0.17$ in Appendix A.1 is a finite-range certificate. There is a
mathematical reason to keep its range visible. Assuming the Riemann hypothesis
for both $\zeta$ and $B(s)=L(s,\chi_4)$, the residual has an absolutely
convergent zero expansion with total coefficient mass

$$
S=2-2\log\pi+2\frac{B'}B(1)
 =0.20175939785582799649077854965200761357\ldots.
$$

If, in addition, the two sets of positive ordinates are disjoint and their
combined distinct ordinates are linearly independent over $\mathbf Q$, then

$$
\limsup_{\substack{n\to\infty\\n\equiv1\ (4)}}
 \frac{\Delta(n)}{\sqrt n}=S,
\qquad
\liminf_{\substack{n\to\infty\\n\equiv1\ (4)}}
 \frac{\Delta(n)}{\sqrt n}=-S.
$$

Multiplicities within one function can be included in the coefficients.
Consequently these assumptions imply infinitely many violations of the
$0.17$ envelope. This is a conditional theorem, not a computed counterexample.
RH alone gives a slightly larger useful envelope:

$$
|\Delta(n)|<0.203\sqrt n
\qquad(n\equiv1\pmod4,\ n\ge10^8).
$$

The calculation below is specific to the smoothed prime-power ramp in A.1.
It does not use the finite check to infer an infinite bound.

## 1. The smoothed explicit formula

For $x>1$ put

$$
r(x)=\sum_{k\ge1}\Lambda(k)(1-\chi_4(k))(x/k-1)_+,
\qquad
A(s)=-\frac{\zeta'}\zeta(s)+\frac{B'}B(s).
$$

For $c>1$, Perron's formula for the continuous weight gives

$$
r(x)=\frac1{2\pi i}\int_{c-i\infty}^{c+i\infty}
 \frac{A(s)x^s}{s(s-1)}\,ds.
$$

The weight vanishes at $k=x$, so there is no endpoint half-weight term.
The residue at $s=1$ is

$$
x\log x+x\left(\frac{B'}B(1)-\gamma-1\right).
$$

Shifting the contour through the nontrivial and trivial zeros gives

$$
\mathcal R_4(x)=
 -\sum_{\rho_\zeta}\frac{x^{\rho_\zeta}}{\rho_\zeta(\rho_\zeta-1)}
 +\sum_{\rho_B}\frac{x^{\rho_B}}{\rho_B(\rho_B-1)}+E(x),
$$

where zeros are counted with multiplicity and

$$
E(x)=\frac{B'}B(1)-\gamma+2\log2
       +(x+1)\log(1+1/x)-1.
$$

The kernel supplies two powers of the zero ordinate. The sums therefore
converge absolutely under RH. The elementary term can also be read directly:
the residue at zero is $-A(0)$, while the alternating trivial-zero sum is

$$
\sum_{j\ge1}\frac{(-1)^{j+1}x^{-j}}{j(j+1)}
  =(x+1)\log(1+1/x)-1.
$$

The functional equation gives
$-A(0)=B'/B(1)-\gamma+2\log2$.

Under RH, write $\rho=1/2+i\gamma_\rho$; then
$\rho(\rho-1)=-(1/4+\gamma_\rho^2)$. The identity for $\Delta$ already
proved in A.1 consequently gives

$$
\frac{\Delta(n)}{\sqrt n}
 =2\sum_{\gamma_B>0}\frac{\cos(\gamma_B\log n)}{1/4+\gamma_B^2}
  -2\sum_{\gamma_\zeta>0}\frac{\cos(\gamma_\zeta\log n)}{1/4+\gamma_\zeta^2}
  +O\!\left(\frac{\log n}{\sqrt n}\right).
$$

There is no central zero: $B(\sigma)>0$ for positive real $\sigma$ by
grouping consecutive terms of its alternating series, and
$\zeta(\sigma)=\eta(\sigma)/(1-2^{1-\sigma})<0$ for $0<\sigma<1$.

## 2. Evaluation of the coefficient mass

Let

$$
\xi(s)=\tfrac12s(s-1)\pi^{-s/2}\Gamma(s/2)\zeta(s),
\qquad
\Lambda_B(s)=(4/\pi)^{(s+1)/2}\Gamma((s+1)/2)B(s).
$$

Both completions satisfy $F(s)=F(1-s)$. Subtract the logarithmic
derivative of their genus-one Hadamard products at $0$ from that at $1$.
The constants cancel, the resulting series is absolutely convergent, and

$$
\sum_\rho\frac1{\rho(1-\rho)}=2\frac{F'}F(1).
$$

Under RH this is the sum of the positive real coefficients. For the two
functions it gives

$$
S_\zeta=2+\gamma-\log(4\pi),\qquad
S_B=\log(4/\pi)-\gamma+2\frac{B'}B(1).
$$

Adding yields the displayed $S$. The conductor-four Gamma evaluation from
the edition is

$$
\frac{B'}B(1)=\gamma+2\log2+3\log\pi-4\log\Gamma(1/4).
$$

`calculations/appendix/spectral_bound.py` evaluates these expressions with
256-bit Arb balls and certifies
$0.20175939785582799649<S<0.20175939785582799650$.

## 3. Why the coefficient mass is attained under linear independence

The zero expansion defines a uniformly convergent trigonometric series
$f(t)$, with $t=\log n$. The triangle inequality gives $|f(t)|\le S$.
For any $\varepsilon>0$, truncate the series so that the omitted sum of
absolute coefficients is less than $\varepsilon$. Kronecker's theorem,
under the stated joint independence assumption, gives arbitrarily large
$t$ for which every retained beta phase is arbitrarily close to $0$ and
every retained zeta phase is arbitrarily close to $\pi$. Hence
$f(t)>S-3\varepsilon$; the reversed phases give the negative limit.

Choose $n\equiv1\pmod4$ nearest to $e^t$. Then
$\log n-t=O(e^{-t})\to0$. Uniform convergence of the trigonometric series
implies uniform continuity, so this rounding leaves the limiting values
unchanged. The $O((\log n)/\sqrt n)$ term tends to zero. This proves both
limits on the admissible progression.

## 4. A conditional envelope which does extend

Write $E_0=B'/B(1)-\gamma+2\log2$ and use $K_4$ from A.1. The constant
certificate gives

$$
1.402<K_4-E_0<1.403.
$$

For $x\ge10^8$, $0<E(x)-E_0<1/x$. Combining the Stirling and pole-tail
bounds in A.1 with this estimate gives

$$
\left|K_4-E(x)+\frac1{12x}+\eta_x\right|<1.41.
$$

Here $\eta_x$ is used only at admissible integer arguments. Thus RH gives

$$
\frac{|\Delta(n)|}{\sqrt n}
 \le S+\frac{\frac12\log n+1.41}{\sqrt n}.
$$

The second term decreases for $n\ge10^8$. At $10^8$ the right-hand side
is less than $0.202821431893025615<0.203$. This proves the claimed
conditional infinite-range estimate. It leaves the certified $0.17$
finite-range result intact.

## Sources and scope

- The definitions of $r$, $\Delta$, $K_4$, the Stirling and pole remainder,
  and the conductor-four Gamma evaluation are in the pinned adapted edition,
  Section A.1, TeX lines 5074–5185.
- NIST DLMF [25.15.5](https://dlmf.nist.gov/25.15.E5) gives the primitive
  Dirichlet functional equation; [25.15.8](https://dlmf.nist.gov/25.15.E8)
  gives the odd-character trivial zeros. The completed form and the residue
  calculation are worked out above.
- Rubinstein and Sarnak, *Chebyshev's Bias*, Experimental Mathematics 3
  (1994), 173–197, Section 3.1, p. 184, state the joint linear-independence
  hypothesis used in prime-race analysis. [Primary paper](https://doi.org/10.1080/10586458.1994.10504289).
  Its unsmoothed error terms differ from the twice-divided kernel here; the
  coefficient $S$ and the $0.203$ bound are deductions in this return.

No zero independence, infinite-range RH assertion, or numerical
counterexample is certified by the accompanying program.
