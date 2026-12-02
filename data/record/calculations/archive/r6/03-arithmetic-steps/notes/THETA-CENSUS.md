# The theta valuations and the missing CM input

## What is proved for the requested discriminant

Let $T_n=\theta^{(n)}(0)$ for the normalisation of the returned Section 6, and normalise every valuation by $v_p(p)=1$. The canonical normal form gives

$$
v_p(T_{m(p+1)})=v_p((m(p+1))!)-m-v_p(m!).
$$

This equality holds at every embedding of the coefficient field into $\mathbb C_p$. The integer on the right does not depend on the embedding. For $d=9239$, the ten inert primes at most $71$ give the following exact part of the requested range $2\le n\le480$.

| $p$ | Multiples of $p+1$ in the range | Unit derivatives | Nonunit derivatives |
| ---: | ---: | ---: | ---: |
| 19 | 24 | 18 | 6 |
| 23 | 20 | 20 | 0 |
| 29 | 16 | 16 | 0 |
| 31 | 15 | 15 | 0 |
| 41 | 11 | 11 | 0 |
| 47 | 10 | 10 | 0 |
| 59 | 8 | 8 | 0 |
| 61 | 7 | 7 | 0 |
| 67 | 7 | 7 | 0 |
| 71 | 6 | 6 | 0 |
| Total | 124 | 118 | 6 |

The six nonunits occur at $p=19$, at orders $380,400,420,440,460,480$, and each has valuation $1$. All $124$ valuations are strictly below the elliptic floor $\lfloor np/(p^2-1)\rfloor$.

The calculation counts pairs $(p,n)$. It does not multiply by the number of primes of an unidentified theta coefficient field. The value is nevertheless valid at every place above the indicated prime. `calculations/theta_progressions.py` checks the formula by Legendre's sum, direct factorial valuations, the binomial identity, and the base-$p$ digit sum. Its complete rows are in `theta_progressions.csv`.

There are $2400$ pairs in the full requested even-order range. The multiples settle $124$ of them. The remaining $2276$ pairs require more initial arithmetic data or additional identities.

## The extension to unit residue classes

The returned Corollary `cor:theta-unit-residues` states the following. Fix an embedding into $\mathbb C_p$, and let $0\le r<p$ satisfy $v_p(T_r)=0$. For every $m\ge0$,

$$
v_p(T_{m(p+1)+r})=v_p((m(p+1)+r)!)-m-v_p(m!).
$$

Here is the coefficient argument, including the strict inequality it needs. Put $\nu=p+1$, $q_p=p^2-1$ and $c_p=\varpi^\nu/p$. The canonical exponent has support in $\nu+q_p\mathbb Z_{\ge0}$ and unit leading coefficient $\xi$. At degree $m\nu+r$ the term with $m$ exponential factors has coefficient

$$
\frac{c_p^m}{m!}\xi^m W_r,
\qquad
W_r=\frac{\varpi^r T_r}{r!},
\qquad v_p(W_r)=\frac r{q_p}.
$$

All preceding exponential terms have valuation at least
$(m-1)v_p(c_p)-v_p((m-1)!)$. Subtracting the valuation of the displayed term leaves at least

$$
\frac{p-2}{p-1}+v_p(m)-\frac r{p^2-1}
\ge \frac{p-2}{p-1}-\frac1{p+1}>0.
$$

Thus there is a unique term of least valuation. Undoing the scale and multiplying by the factorial proves the formula. The unit hypothesis is local: it must hold at the place where the conclusion is used. The case $m=0$ is the hypothesis itself.

This deduction was present in the inherited margin material. The return promotes it to a complete, labelled result in the edition. It is not a new exported theorem in the pinned Lean development.

## Why the polynomial for $B$ is insufficient by itself

Write $A=12\wp(t_0)$ and $B=A^2-64$. The differential equations are

$$
u''=6u^2+Au+2,\qquad u(0)=u'(0)=0,
\qquad (\log\theta)''=\eta-u,
\qquad \eta=\theta''(0).
$$

The polynomial for $B$ determines $A^2$ and the elliptic invariants. The theta recurrence also needs $\eta$. Its first terms are

$$
T_2=\eta,\qquad
T_4=3\eta^2-2,\qquad
T_6=15\eta^3-30\eta-2A.
$$

For a fixed $A$, the formal differential equations with $\eta=0$ and $\eta=8$ give $T_4=-2$ and $T_4=190$, of $19$-adic valuations $0$ and $1$. These are two solutions of the formal differential equations. They are not asserted to be two theta functions of the same CM lattice. The example shows which datum the recurrence still needs. The reduced-sigma translation law fixes $\eta$ for the chosen lattice, and an exact algebraic description must encode that choice.

The supplied $96.6\%$ census concerns the elliptic function $t=-2\wp/\wp'$. None of those rows has been relabelled as a theta derivative.

## An exact algebraic route to the missing input

Let $s_2(\Lambda)$ be the completed weight-two lattice sum, so the reduced sigma function satisfies

$$
(\log\sigma_{\mathrm{red},\Lambda})''=-\wp_\Lambda-s_2(\Lambda).
$$

The translated theta therefore has $\eta=-A/12-s_2(\Lambda)$. For $\Lambda=\lambda(\mathbb Z+\tau\mathbb Z)$, use

$$
g_2=\frac{4\pi^4}{3\lambda^4}E_4(\tau),\qquad
g_3=\frac{8\pi^6}{27\lambda^6}E_6(\tau),\qquad
s_2=\frac{\pi^2}{3\lambda^2}E_2^*(\tau).
$$

Bruinier, Ono and Sutherland define the modular function

$$
\gamma(\tau)=\frac{E_4(\tau)E_2^*(\tau)}{6E_6(\tau)j(\tau)}
-\frac{7j(\tau)-6912}{6j(\tau)(j(\tau)-1728)}.
$$

For a negative discriminant $D<-4$ not of the form $-3t^2$, their formulation of Masser's identity gives

$$
\gamma(\tau)=
\frac{\Phi_{YY}(j,j)-\Phi_{XY}(j,j)}{\Phi_Y(j,j)},
\qquad \Phi=\Phi_{|D|},\qquad \Phi_Y(j,j)\ne0.
$$

The precise locators are equations (1.2)–(1.3), p. 2, and Lemma 2.3 with equations (2.6)–(2.9), pp. 9–10 of the [author preprint](https://www.mathematik.tu-darmstadt.de/media/algebra/homepages/bruinier/publikationen/mod_poly7.pdf). Here $D=-9239$ meets the hypotheses.

Substitute the edition's identities

$$
j=\frac{(B+16)^3}{B},\qquad
g_2=\frac{B+16}{12},\qquad
g_3=\frac{A(8-B)}{216}.
$$

Solving for $s_2$ gives the following reduction, verified symbolically in `calculations/theta_census_input.py`:

$$
\frac{\eta}{A}
=-\frac1{12}
+\frac{B-8}{12(B+16)}
\left(6j\gamma+\frac{7j-6912}{j-1728}\right).
$$

Thus one rational element representing $\gamma(j)$ in $\mathbb Q[B]/(H_B)$ completes the input. It must be matched to the same value of $B$; a standalone polynomial for $\gamma$ does not specify that matching. An acceptable certificate is an exact rational representative with a verified identity to the modular-polynomial quotient above. Finite-field and $p$-adic evaluations must retain the valuation of the denominator; its nonvanishing in characteristic zero does not make it a unit at every prime.

No such representative for $D=-9239$ is computed in this return. This identifies the remaining calculation without assuming it has been completed.

## A complete theta calculation at discriminant $-7$

For the class-number-one model, all of the missing data can be given exactly:

$$
B=-1,\quad A=3\sqrt7,\quad
g_2=\frac54,\quad g_3=\frac{\sqrt7}{8},\quad
\eta=-\frac2{\sqrt7}.
$$

An independent way to verify $\eta$ uses the index-two CM isogeny. Start with $y^2=4x^3-140x-392$ and let $\alpha=(1+\sqrt{-7})/2$. The two kernels of $\alpha$ and $\bar\alpha$ have half-period coordinates $\alpha-4$ and $\bar\alpha-4$. The remaining half-period has coordinate $7$. If $\Lambda'=\alpha^{-1}\Lambda$, comparison of quasi-periods in

$$
\zeta_{\Lambda'}(z)=\zeta_\Lambda(z)+\zeta_\Lambda(z+t_\alpha)
-\zeta_\Lambda(t_\alpha)+(\alpha-4)z
$$

gives $(\alpha^2-2)s_2(\Lambda)=\alpha-4$. Since $\alpha^2-2=\alpha-4\ne0$, $s_2(\Lambda)=1$. Hence the unscaled theta has second derivative $-8$. Scaling by $2\,7^{1/4}$ puts $\wp''(t_0)=2$ and yields the constants displayed above. The exact invariant computations and this isogeny derivation were already supplied in the earlier arithmetic return; the present computation provides an independent implementation.

There is also a direct check through the modular formula. The author's published [class polynomial at $D=-7$](https://math.mit.edu/~drew/Pfiles/Hgamma_7.txt) is $X-181/637875$. Substituting $j=-3375$, $B=-1$ and $\gamma=181/637875$ into the displayed reduction gives $\eta/A=-2/21$.

`calculations/theta_cm7.py` evaluates the two derivative recurrences exactly in $\mathbb Q(\sqrt7)$. It computes the derivatives first and evaluates the proposed valuation formula afterwards. For the ten inert primes

$$
3,5,13,17,19,31,41,47,59,61
$$

all $2400$ even-order pairs through $480$ agree with the residue formula. There are $335$ multiples of $p+1$. Across the whole table, $2257$ values are below the elliptic floor and $143$ equal it.

The finite calculation also proves a statement at all even orders for these ten primes. Every one of the $153$ even initial residues $0\le r<p$ has unit derivative, as recorded in `theta_cm7_unit_residues.json`. Corollary `cor:theta-unit-residues` therefore determines the valuation for every even $n\ge0$, at each of these primes. This is a deduction from finitely many exact initial values and the written corollary; it is not an extrapolation from the table through $480$.

The field $\mathbb Q(\sqrt{-7})$ supplies a fully specified example of the theta function used in the local argument. The integer $7$ is not in the progression $9239\bmod18480$, so this example does not complete the requested $d=9239$ census or provide an eligible twisting prime.
