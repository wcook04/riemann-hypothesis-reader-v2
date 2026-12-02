# The exact smoothed explicit formula

## Statement

Keep the edition's fixed modulus $Q=18480$ and an eligible prime $d$. Put $\phi=\varphi(Q)$ and let $N(z)$ and $N_d(z)$ be the total multiplicities in the untwisted and twisted families. For every real $y>1$,

$$
R(y)=\frac1\phi\sum_{0<\operatorname{Re}\rho<1}
\frac{(N(\rho)-N_d(\rho))y^{\rho-1}}{\rho(1-\rho)}
+\frac{c_d+\log d-\phi^{-1}\log y}{y}.
$$

The sum is over distinct zero locations. It converges absolutely, uniformly for real $y\ge1$. No hypothesis about zeros on the critical line is used. This completes the formula labelled heuristic in the supplied edition, Section 3, lines 982–992.

The same statement holds for a positive modulus $Q>2$ coprime to $d$, with a primitive odd quadratic character $\chi_d$ of conductor $d$, provided $\chi_d(p)=1$ for every $p\mid Q$. The parity balance used below fails for modulus one. The unrestricted remainder in Section 9 therefore has a different elementary term.

The analytic inputs are the classical explicit formula with its integrated truncation error and the local zero count. The former is [Montgomery and Vaughan, *Multiplicative Number Theory I*, Theorem 12.12, p. 407, equations (12.14)–(12.19)](https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/16.0_pp_397_418_Explicit_formulae.pdf#page=11). The primitive formula and its constant occur in Theorem 12.10 and Corollary 12.11, pp. 403–405. The fixed-modulus prime number theorem, used to take the infinite tail, is Theorem 11.16, pp. 378–379. These results are used with fixed conductors. The formula is a written analytic deduction; it is not a new checked Lean declaration.

## 1. Reduction to primitive characters

For each character $\psi\bmod Q$, let $\eta_\psi$ be its primitive inducing character, with conductor $f\mid Q$. Since $(f,d)=1$, the product $\eta_\psi\chi_d$ is primitive of conductor $fd$. For $p\mid Q$ with $p\nmid f$, the two induced functions have the same Euler factor because $\chi_d(p)=1$. Thus

$$
\frac{L'}L(s,\psi\chi_d)-\frac{L'}L(s,\psi)
=
\frac{L'}L(s,\eta_\psi\chi_d)-\frac{L'}L(s,\eta_\psi).
$$

This cancellation also holds coefficient by coefficient in the prime counts. Missing powers of a prime dividing $Q$ have weight $1-\chi_d(p^h)=0$. No finite Euler correction is left in either the count or the centring constant. Extra zeros from imprimitive Euler factors lie on the imaginary axis and are absent from the nontrivial-zero sum.

## 2. Integration of the explicit formula

For a primitive character $\xi$, write

$$
\psi_\xi(t)=\sum_{n\le t}\xi(n)\Lambda(n),
\qquad \delta_\xi=\begin{cases}1&\xi\text{ is the character of conductor }1,\\0&\text{otherwise.}\end{cases}
$$

For a nonprincipal primitive character of conductor $f$, put

$$
B_\xi(t)=C_\xi-\frac12\log(t-1)-\frac{\xi(-1)}2\log(t+1),
\qquad
C_\xi=\frac{L'}L(1,\overline\xi)+\log\frac f{2\pi}-\gamma.
$$

For the zeta function use

$$
B_\zeta(t)=-\log(2\pi)-\frac12\log(1-t^{-2}).
$$

The truncated explicit formula gives, away from the harmless midpoint convention at prime powers,

$$
\psi_\xi(t)-\delta_\xi t
=-\sum_{|\operatorname{Im}\rho|\le T}\frac{t^\rho}{\rho}
+B_\xi(t)+E_{2,\xi}(t,T).
$$

Fix $1<y<Z$ and choose $c\in(1,y]$. Theorem 12.12, applied with lower endpoint $c$, gives

$$
\int_y^Z |E_{2,\xi}(t,T)|\,dt
\ll_\xi \frac{Z^2\log^2(ZTf)}T.
$$

Consequently, its integral against $t^{-2}$ tends to zero as $T\to\infty$. A single zero contributes

$$
\int_y^Z\frac{t^{\rho-2}}\rho\,dt
=
\frac{y^{\rho-1}-Z^{\rho-1}}{\rho(1-\rho)}.
$$

The local zero count gives $O_\xi(\log(|t|+2))$ zeros with ordinate in $[t,t+1]$. There are finitely many zeros at bounded height, none at $0$ or $1$ in the nontrivial strip, and

$$
\sum_\rho\frac1{|\rho(1-\rho)|}<\infty.
$$

Since $0<\operatorname{Re}\rho<1$, both $|y^{\rho-1}|$ and $|Z^{\rho-1}|$ are at most one when $y,Z\ge1$. This proves absolute convergence after integration and justifies the limit $T\to\infty$. As $Z\to\infty$, each $Z^{\rho-1}$ tends to zero and the same summable majorant justifies dominated convergence. The counting error has an absolutely integrable tail by the fixed-modulus prime number theorem. The order of these operations is therefore: fix $y,Z$, integrate the finite zero sum, let $T$ tend to infinity, then let $Z$ tend to infinity.

## 3. Evaluation of the elementary term

The characters modulo $Q>2$ have equally many even and odd members. Twisting by the odd character $\chi_d$ interchanges these parities. In each nonprincipal pair, the logarithmic terms in $B_{\eta_\psi}-B_{\eta_\psi\chi_d}$ reduce to $-\eta_\psi(-1)\log(t+1)$. Their sum is $\log(t+1)$ because the omitted principal character is even. The principal pair contributes $\log t-\log(t+1)$. Thus the total logarithmic term is $\log t$.

For the constant terms, conjugation permutes the character family. The definition of $c_d$ therefore gives the negative of $\phi c_d+\gamma+1$ from the logarithmic derivatives. Each conductor changes from $f$ to $fd$, giving a total $-\phi\log d$. The gamma constants and the zeta constant supply $\gamma$. Hence

$$
\frac1\phi\sum_{\psi\bmod Q}
\bigl(B_{\eta_\psi}(t)-B_{\eta_\psi\chi_d}(t)\bigr)
=\frac{\log t}\phi-c_d-\log d-\frac1\phi.
$$

The remainder is the negative tail of the corresponding counting error. Since

$$
\int_y^\infty\frac{\log t}{t^2}\,dt=\frac{\log y+1}{y},
$$

the negative tail of this elementary term is

$$
\frac{c_d+\log d-\phi^{-1}\log y}{y}.
$$

Combining the zero contribution with this tail proves the statement.

## 4. A check through the functional equation

The averaged difference of logarithmic derivatives in the edition is

$$
A_d(s)=\frac1\phi\sum_\psi
\left(\frac{L'}L(s,\psi\chi_d)-\frac{L'}L(s,\psi)\right).
$$

Apply the primitive functional equations. The gamma terms cancel after summing the equally numerous parities, conjugation permutes $\psi$, and the conductor ratio is $d$ in every pair. The resulting meromorphic identity is

$$
A_d(s)+A_d(1-s)=-\log d.
$$

At $1$, the edition already proves

$$
A_d(s)=\frac1{\phi(s-1)}+c_d+\frac1\phi+O(s-1).
$$

The functional equation gives

$$
A_d(s)=\frac1{\phi s}-c_d-\frac1\phi-\log d+O(s)
\qquad(s\to0).
$$

Substitution into the transform identity gives

$$
\Phi_d(s)=-\frac1{\phi s^2}+\frac{c_d+\log d}{s}+O(1).
$$

The residue of $\Phi_d(s)y^{s-1}$ at zero is the elementary term above. All negative-integer trivial zeros cancel after the parity sum. At zero there is one fewer even nonprincipal character on the untwisted side because its principal member is zeta; this accounts for the double pole. The script `calculations/analytic_checks.py` checks these Laurent identities symbolically and tests the functional equation numerically for the independent split example $Q=4,d=7$.

Letting $y\downarrow1$ also gives the absolutely convergent sum rule

$$
\frac1\phi\sum_\rho\frac{N(\rho)-N_d(\rho)}{\rho(1-\rho)}
=-2c_d-\log d.
$$

This follows from $R(1)=-c_d$ and uniform convergence of the zero series on $y\ge1$.

## 5. The implication from GRH

Assume GRH for the finitely many primitive functions inducing the two families. Then every zero in the sum has $\rho=1/2+i\gamma$ and

$$
\rho(1-\rho)=\frac14+\gamma^2.
$$

The absolutely convergent series is therefore bounded in absolute value by $K_{Q,d}y^{-1/2}$, where

$$
K_{Q,d}=\frac1\phi\sum_\rho
\frac{|N(\rho)-N_d(\rho)|}{1/4+\gamma^2}<\infty.
$$

The elementary term is $O_{Q,d}(\log y/y)$, so

$$
R(y)=O_{Q,d}(y^{-1/2}).
$$

This is stronger than the $O_{Q,d}(y^{-1/2}\log^2y)$ requested in the brief. The latter also follows directly by integrating the character-count estimate in [Montgomery and Vaughan, Theorem 13.7, p. 425](https://personal.science.psu.edu/rcv4/personal/Publications/MNTI/17.0_pp_419_451_Conditional_estimates.pdf#page=7). The stronger estimate keeps the extra decay supplied by smoothing.

In particular, for every $\varepsilon>0$ the goal $R(y)\le y^{-1/2+\varepsilon}$ holds eventually. The conditional estimate also explains the plotted scale: under this finite-family GRH hypothesis,

$$
\sqrt yR(y)=\frac1\phi\sum_\rho
\frac{(N(\rho)-N_d(\rho))e^{i\gamma\log y}}{1/4+\gamma^2}+o(1),
$$

an absolutely and uniformly convergent real trigonometric series in $\log y$. No independence assumption on the ordinates is required.

## 6. What can be called an equivalence

For one fixed prime $d$, define $P_d$ to be the full exponent family in the goal, $U_Q$ to be GRH for every untwisted function modulo $Q$, and $T_d$ to be GRH for every twisted function. The proved implications are

$$
U_Q\wedge T_d\Longrightarrow P_d,
\qquad
T_d\Longrightarrow(P_d\Longleftrightarrow U_Q).
$$

For the reverse implication in the second statement, a proposed untwisted zero determines $\beta>1/2$ and a height. The assumption $T_d$ supplies the required twist-free box for this same $d$, and $P_d$ supplies the eventual upper bound. The criterion excludes the proposed zero. Functional equations then give $U_Q$.

An unconditional equivalence between $P_d$ alone and $U_Q\wedge T_d$ does not follow from this argument. The transform detects the difference $N-N_d$. Once the real-residue condition has permitted the Landau step, it gives $N=N_d$ on the relevant half-plane. A common off-line zero with equal aggregate multiplicities would disappear from that difference; at any shared zero, only the excess multiplicity remains. Before the real-residue condition is imposed, a negative real twisted residue can also prevent extension of the positive transform. The numerical model already printed in Section 3 demonstrates that second analytic obstruction. These are limitations of the proposed inference; they make no assertion that any such off-line Dirichlet zero exists.

The global proof avoids this inference by obtaining the bound for every eligible $d$ and then choosing a prime which removes all twisted orders at the proposed zero and on the required real segment. The order of these quantifiers is retained in the supplied criterion.
