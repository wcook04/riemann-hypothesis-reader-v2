# One fixed Gram determinant

The number entering the product formula is the Gram determinant of the untwisted lifts of a full basis of the target space. The selected family supplies its upper bound, and a suitable twist at each finite place supplies its arithmetic estimate. Every local comparison recovers that same untwisted determinant.

This note proves the linear algebra and product-formula steps in [A Gram determinant](#mark:step:8). The quantitative estimates for the lifts are the inputs supplied by [Theorem C](#mark:step:14). The final calculation, including the sharper constant, is developed in [sharper-bound.md](sharper-bound.md).

## 1. The selected family and the completed family

Let $Y$ be a hermitian space of dimension $D>0$, and let $T_\xi:Y\to V_\xi$ be the injective map supplied by a permitted chain of lifts. The index $1$ denotes the trivial twist. Choose independent vectors $y_1,\ldots,y_n$ in $Y$ and complete them to a basis

$$
w=(y_1,\ldots,y_n,z_1,\ldots,z_{n'}),
\qquad n'=D-n.
$$

Write

$$
v_i=T_1y_i,\qquad
H=\det\operatorname{Gram}(v_1,\ldots,v_n),\qquad
\widetilde H(\xi)=\det\operatorname{Gram}(T_\xi w).
$$

Injectivity makes $H$ and every $\widetilde H(\xi)$ positive. The scalar used globally is $\widetilde H=\widetilde H(1)$.

The coefficient coordinates have a fixed positive definite rational metric $M$, with pairing

$$
\langle v,w\rangle=\bar v^{\,t}Mw.
$$

For a field automorphism $\sigma$ of $\mathbf C$, let $H_\sigma$ be the Gram determinant of the vectors $\sigma v_i$, with this same metric. Define $\widetilde H_\sigma$ in the same way from the completed untwisted family. A covolume bound $c$ means

$$
\log H_\sigma\le c
\qquad\text{for every }\sigma\in\operatorname{Aut}(\mathbf C).
$$

It bounds the logarithm of a squared volume. The scalar conjugate $\sigma(H)$ requires a separate calculation because $\sigma$ need not commute with complex conjugation.

## 2. From positive Gram determinants to scalar conjugates

Define

$$
\sigma^c(z)=\overline{\sigma(\bar z)}.
$$

Since $\sigma(M)=M$,

$$
\begin{aligned}
\sigma\langle v,w\rangle
 &=\sigma(\bar v)^{\,t}M\sigma(w)\\
 &=\overline{\sigma^c(v)}^{\,t}M\sigma(w)
 =\langle\sigma^c(v),\sigma(w)\rangle.
\end{aligned}
$$

On the exterior power, put

$$
\omega_- =\sigma^cv_1\wedge\cdots\wedge\sigma^cv_n,
\qquad
\omega_+ =\sigma v_1\wedge\cdots\wedge\sigma v_n.
$$

Their pairing is $\sigma(H)$ and their squared norms are $H_{\sigma^c}$ and $H_\sigma$. Cauchy–Schwarz gives

$$
|\sigma(H)|^2\le H_{\sigma^c}H_\sigma.
$$

Thus $H_\tau\le e^c$ for every $\tau$ implies $|\sigma(H)|\le e^c$ for every $\sigma$. The square root removes the two copies of the exponent. This is the [mixed determinant inequality](#mark:eq:CSdet).

The rationality of the metric is used when passing through $\sigma$. A metric with coefficients moved by $\sigma$ would require those coefficients to be transported as well.

### A scalar conjugate can be negative

Put $t=\sqrt{1+\sqrt2}$ and $u=\sqrt{\sqrt2-1}$, and use the standard metric on $\mathbf C^2$. For

$$
v_1=(t,0),\qquad v_2=(1,1)
$$

one has $H=1+\sqrt2$. Extend $\sqrt2\mapsto-\sqrt2$ to an automorphism with $\sigma(t)=iu$. Then

$$
\sigma G=
\begin{pmatrix}-u^2&iu\\iu&2\end{pmatrix},
\qquad
G_\sigma=
\begin{pmatrix}u^2&-iu\\iu&2\end{pmatrix}.
$$

Consequently $\sigma(H)=-u^2$, while $H_\sigma=H_{\sigma^c}=u^2$. The mixed inequality is an equality. Its absolute value supplies the product-formula estimate even when the scalar conjugate is negative.

## 3. Completing the family and paying for each added direction

Suppose the auxiliary untwisted lifts satisfy

$$
\|T_1z_j\|_\tau^2\le e^{B_{\mathrm{aux}}}
\qquad\text{for every }\tau\text{ and every }j.
$$

At one embedding, write the completed Gram matrix in blocks as

$$
\begin{pmatrix}G&B\\B^*&C\end{pmatrix}.
$$

The selected Gram matrix $G$ is positive definite. The Schur complement identity and the order relation $0<C-B^*G^{-1}B\le C$ give

$$
\det\begin{pmatrix}G&B\\B^*&C\end{pmatrix}
=\det G\,\det(C-B^*G^{-1}B)
\le\det G\,\det C.
$$

For the determinant inequality, conjugate $C-B^*G^{-1}B$ by $C^{-1/2}$; its eigenvalues lie in $(0,1]$. Hadamard then bounds $\det C$ by the product of the auxiliary squared lengths. Equivalently, project each auxiliary vector off the span of the selected family. This preserves the full exterior product and decreases each auxiliary length.

Applying the argument at every automorphism yields

$$
\widetilde H_\tau\le H_\tau e^{n'B_{\mathrm{aux}}},
\qquad
|\sigma(\widetilde H)|\le e^{c+n'B_{\mathrm{aux}}}.
$$

The second inequality follows from the mixed determinant argument. Empty auxiliary blocks have determinant $1$, so the same statement covers $n'=0$.

### Completion changes the number

Let $\beta=\sqrt{\sqrt2-1}$, $y=(\sqrt2,\beta)$ and $z=(0,1)$. The selected one-vector determinant is $1+\sqrt2$. The completed Gram matrix and its determinant are

$$
\begin{pmatrix}1+\sqrt2&\beta\\\beta&1\end{pmatrix},
\qquad
(1+\sqrt2)-\beta^2=2.
$$

Its Schur complement is $2/(1+\sqrt2)$. In $\mathbf Q(\sqrt2)$, the selected determinant has norm $-1$, whereas the completed determinant has norm $4$. The lower estimate consequently keeps $\widetilde H$ throughout; completion enters its upper estimate through the inequality just proved.

## 4. Why the determinant ratio uses a full basis

Set

$$
Z(\xi)=\det(T_\xi^*T_\xi)>0.
$$

Choose an orthonormal basis of $Y$ and let $W$ have the full basis $w$ as its columns. Then

$$
\begin{aligned}
\widetilde H(\xi)
 &=\det(W^*T_\xi^*T_\xi W)\\
 &=|\det W|^2 Z(\xi)
 =\det\operatorname{Gram}(w)\,Z(\xi).
\end{aligned}
$$

The factor depending on $w$ cancels, giving

$$
\widetilde H(1)=\widetilde H(\xi)\frac{Z(1)}{Z(\xi)}.
$$

A proper subfamily gives a compression to its span, and its ratio can depend on that span. For example, on a plane take $T_1=\operatorname{diag}(2,1)$, $T_\xi=I$ and the selected vector $y_1=e_2$. Its Gram ratio is $1$; the full operator determinant ratio is $4$.

## 5. The two carrying matrices

Fix a rational prime $\ell$ and a finite realisation

$$
\iota:\mathbf C\simeq\overline{\mathbf Q_\ell},
\qquad \bar\iota=\iota\circ\mathrm{conj}.
$$

The codomain is the algebraic closure of $\mathbf Q_\ell$, equipped with the extension of the absolute value $|\ell|_\ell=\ell^{-1}$. These field isomorphisms are abstract and need not be continuous.

Choose one permitted twist $\xi_\iota$ of conductor prime to $\ell$. The index supplies carrying matrices $U_\iota$ and $U_{\bar\iota}$ for the selected family, with

$$
0\le v_\iota(\det U_\iota)\le\delta_\ell,
\qquad
0\le v_{\bar\iota}(\det U_{\bar\iota})\le\delta_\ell,
\qquad v_\iota(\ell)=1.
$$

Each matrix works for every permitted twist at $\ell$, so both work for the same $\xi_\iota$. The hypotheses also provide a scalar $\gamma\ne0$ making the auxiliary twisted lifts integral at both $\iota$ and $\bar\iota$.

At the final level the class stabilisers are trivial and the coefficient pairing has an integral matrix. Pairing integral coordinates therefore gives an integral value. Transform the first argument by $\operatorname{diag}(U_{\bar\iota},\gamma I_{n'})$ and the second by $\operatorname{diag}(U_\iota,\gamma I_{n'})$. The mixed Gram determinant is

$$
\overline{\det U_{\bar\iota}}\det U_\iota
(\bar\gamma\gamma)^{n'}\widetilde H(\xi_\iota).
$$

It is integral at $\iota$. Since

$$
\iota(\overline{\det U_{\bar\iota}})
=\bar\iota(\det U_{\bar\iota}),
$$

removing the two determinant factors gives

$$
\left|\iota\left((\bar\gamma\gamma)^{n'}
\widetilde H(\xi_\iota)\right)\right|_\ell
\le\ell^{2\delta_\ell}.
$$

This accounts for the factor $2$ in the index charge. The two matrices may differ, and a twist independently selected at $\bar\iota$ need not agree with $\xi_\iota$.

The index hypothesis is the finite-sum bound

$$
\sum_{\ell\in S}\delta_\ell\log\ell\le\delta
\qquad\text{for every finite set of primes }S.
$$

No equality with an infinite sum is used. The expression $\bar\gamma\gamma$ is formed in $\mathbf C$ before applying $\iota$; it denotes the product of the scalar with its fixed complex conjugate.

## 6. A signed product-formula lemma

For each finite realisation $\iota$ above $\ell$, let $a_\iota$ be a complex number. A signed bound $B$ for this family consists of a common multiplier $A\in\mathbf C^\times$, a real number $\alpha$, and nonnegative numbers $e_\ell$ satisfying

$$
\begin{gathered}
|\sigma(A)|\le e^\alpha
\quad\text{for every }\sigma\in\operatorname{Aut}(\mathbf C),\\
|\iota(Aa_\iota)|_\ell\le\ell^{e_\ell}
\quad\text{for every }\iota\text{ above }\ell,\\
\alpha+\sum_{\ell\in S}e_\ell\log\ell\le B
\quad\text{for every finite set of primes }S.
\end{gathered}
$$

Multiplying two families multiplies their common multipliers and adds their values of $\alpha$ and $e_\ell$. Thus their signed bounds add.

Suppose now that the family is constant, $a_\iota=a\ne0$, and that

$$
|\sigma(a)|\le e^c
\qquad\text{for every }\sigma.
$$

Then

$$
c+B\ge0.
$$

### Algebraicity from the uniform bounds

A complex number with bounded orbit under all field automorphisms is algebraic. To prove this, suppose that $z$ is transcendental and include it in a transcendence basis of $\mathbf C/\mathbf Q$. For each positive integer $N$, the substitution $z\mapsto Nz$, fixing the other basis elements, is an automorphism of the corresponding rational function field. It extends to its algebraic closure $\mathbf C$. The orbit therefore contains $Nz$ for every $N$ and is unbounded.

The bounds on $A$ and $a$ make both algebraic. Put $F=\mathbf Q(A,a)$ and $d_F=[F:\mathbf Q]$.

### Local degrees and the exact normalisation

For a finite place $w$ of $F$ above $\ell$, let $|\cdot|_w$ extend the ordinary $\ell$-adic absolute value and put

$$
\mu_w=\frac{[F_w:\mathbf Q_\ell]}{d_F}.
$$

The local degrees satisfy $\sum_{w\mid\ell}[F_w:\mathbf Q_\ell]=d_F$, so $\sum_{w\mid\ell}\mu_w=1$. With all $d_F$ embeddings into $\mathbf C$ counted, the logarithmic product formula is

$$
0=\frac1{d_F}\sum_{\sigma:F\hookrightarrow\mathbf C}
\log|\sigma(Aa)|
+\sum_\ell\sum_{w\mid\ell}\mu_w\log|Aa|_w.
$$

Each complex place occurs twice in the first sum. If $\operatorname{ord}_w$ takes value $1$ on a uniformiser and $e_w,f_w$ are the ramification index and residue degree, then

$$
|u|_w=\ell^{-\operatorname{ord}_w(u)/e_w},
\qquad
|u|_w^{[F_w:\mathbf Q_\ell]}
=(\ell^{f_w})^{-\operatorname{ord}_w(u)}.
$$

This identifies the convention with the usual ideal-norm product formula. Bombieri and Gubler give the local-degree identity in Corollary 1.3.2, p. 5, the normalisation and its compatibility in 1.3.6 and Lemma 1.3.7, pp. 6–7, and the number-field product formula in Proposition 1.4.4, p. 10 of the [Cambridge excerpt](https://assets.cambridge.org/97805218/46158/excerpt/9780521846158_excerpt.pdf). Their absolute values incorporate the weights that appear outside the logarithms here.

Every embedding $F\hookrightarrow\overline{\mathbf Q_\ell}$ extends to a realisation occurring in the hypothesis. One can extend the embedding to algebraic closures of $F$, match transcendence bases on the two sides, and then extend to their algebraic closures; both transcendence bases have cardinality continuum.

Choose a finite set $S$ containing the rational primes at which $Aa$ is not a unit. The complex average is at most $\alpha+c$. For each $\ell\in S$, the normalised finite-place sum is at most $e_\ell\log\ell$ because its weights sum to $1$. Hence

$$
0\le\alpha+c+\sum_{\ell\in S}e_\ell\log\ell\le c+B.
$$

The number field needed in the proof contains only the fixed scalar and the common multiplier. The twist values in the preceding comparisons may belong to different fields.

### Why the multiplier is common

Allowing a separate multiplier at each prime would invalidate the conclusion even for the constant family $1$. Given $M>0$, choose a rational prime $q_\ell\ne\ell$ and an integer $N_\ell$ large enough that $A_\ell=q_\ell^{-N_\ell}\le e^{-M}$. Then $|A_\ell|_\ell=1$. Each separate comparison would appear to have zero finite cost and complex allowance $-M$. The missing condition is one fixed multiplier whose finite denominators and complex values enter the same product formula. With a common $A$, the lemma applied to $1$ gives $B\ge0$.

### Why the sign is retained

For the constant family $a_\iota=p$, where $p$ is a rational prime, take $A=p^{-1}$, $\alpha=-\log p$ and $e_\ell=0$ for every $\ell$. Then $B=-\log p$, and the lemma is an equality with $c=\log p$. Replacing $\alpha$ by its positive part would discard this arithmetic contribution. In the determinant application, the retained negative term is $-Dh$.

## 7. The five charges

At each finite realisation use the locally chosen twist and scalar from §5. The full-basis identity becomes

$$
\widetilde H(1)
=\left((\bar\gamma\gamma)^{n'}\widetilde H(\xi_\iota)\right)
(\bar\gamma\gamma)^{-n'}\frac{Z(1)}{Z(\xi_\iota)}.
$$

The first factor has signed bound $2\delta$: use common multiplier $1$, archimedean allowance $0$ and local exponents $2\delta_\ell$. The second has bound $n'B_{\mathrm{denom}}$, and the third has bound $B_{\mathrm{volume}}$. Their product is the constant family $\widetilde H(1)$, whose conjugates are bounded by $e^{c+n'B_{\mathrm{aux}}}$. The lemma therefore gives

$$
0\le c+2\delta+n'(B_{\mathrm{aux}}+B_{\mathrm{denom}})
+B_{\mathrm{volume}}.
$$

The quantitative inputs in [the section](#mark:step:8) are as follows. Here $x_1$ is the second cutoff, $b$ is the derivative scale, $f$ is the number of chosen complex embeddings, $a=xb$, $\mathcal E=fa(\log b)^4$, and $h\ge0$ is the common main amount.

| Contribution | Charge | Estimate used |
| --- | --- | --- |
| Selected family at infinity | $c$ | $c=n(h-m\,\mathrm{rem}+\mathcal E)$ |
| Auxiliary squared lengths | $n'B_{\mathrm{aux}}$ | $B_{\mathrm{aux}}=2x_1^2b^2$ |
| Two carrying determinants | $2\delta$ | $\sum_{\ell\in S}\delta_\ell\log\ell\le\delta$ for every finite $S$ |
| Auxiliary denominators | $n'B_{\mathrm{denom}}$ | $B_{\mathrm{denom}}=b$ |
| Comparison of the chains | $B_{\mathrm{volume}}$ | $B_{\mathrm{volume}}=D(b+\mathcal E-h)$ |

The comparison allowance retains its sign. Since $n'\le4D/b^2$,

$$
n'(2x_1^2b^2+b)\le D(8x_1^2+4/b)\le Db,
$$

where the last step follows from $b\ge16x_1^2$ and $b^2\ge8$. It follows that

$$
D(h-\mathcal E-2b)\le c+2\delta.
$$

The further estimate $b\le\mathcal E$ gives [the stated lower bound](#mark:eq:Hlarge), $D(h-3\mathcal E)\le c+2\delta$.

### The charges inside the chain comparison

For one comparison lift $u_{j,\eta}$, let $P_{j,\eta}$ project onto its image and let $U_{j,\eta}$ be its comparison operator. Define

$$
Z_j(\eta)=\det(u_{j,\eta}^*u_{j,\eta}),\qquad
\Delta_j(\eta)=\det\left(P_{j,\eta}U_{j,\eta}
\big|_{\operatorname{im}u_{j,\eta}}\right).
$$

The specialised operator identity says

$$
u_{j,\eta}^*U_{j,\eta}u_{j,\eta}
=\frac{\Gamma_j(\eta)}{\Gamma_j(1)}U_j^\circ,
$$

where $U_j^\circ$ is positive definite and independent of $\eta$. Since $u_{j,\eta}^*P_{j,\eta}=u_{j,\eta}^*$, taking determinants gives

$$
Z_j(\eta)\Delta_j(\eta)
=\left(\frac{\Gamma_j(\eta)}{\Gamma_j(1)}\right)^D\det U_j^\circ.
$$

The image has dimension $D$. Compression by $P_{j,\eta}$ makes the determinant meaningful even when $U_{j,\eta}$ does not preserve that image. Division by the identity at the trivial twist gives

$$
\frac{Z_j(1)}{Z_j(\eta)}
=\left(\frac{\Gamma_j(\eta)}{\Gamma_j(1)}\right)^{-D}
\frac{\Delta_j(\eta)}{\Delta_j(1)}.
$$

Put $L=\log b$, $J_*=fmbL^2$, $B_*=faL^3/(mk)$ and $\omega=h/(mk)$, where $k$ is the source rank. The three signed allowances in this ratio are

$$
3DJ_*,\qquad DrB_*,\qquad
D\bigl(10mx_1+k(6B_*-\omega)\bigr).
$$

They account respectively for the untwisted compressed determinant, the denominators of its twisted counterpart, and the inverse ratio of the specified Hecke values. The scale estimates give

$$
D\bigl(3J_*+rB_*+10mx_1+k(6B_*-\omega)\bigr)
\le D(\mathcal E/m-k\omega).
$$

The sum over the $m$ lifts is $D(\mathcal E-h)$. The chain exchanges add at most $Dm^2t x_1\le Db$, where $t=5r$. This proves the allowance $D(b+\mathcal E-h)$. The inverse auxiliary scalar has at most $2m^2t$ factors, each with allowance $x_1$, giving $B_{\mathrm{denom}}\le b$. Conductor powers have local absolute value $1$ at the chosen prime because the permitted conductor is prime to it.

## 8. A rational model with two comparison primes

In the standard hermitian plane take

$$
y=(3/5,0),\quad z=(0,2),\qquad
T_1=I,\quad T_2=\operatorname{diag}(1,1/2),\quad
T_3=\operatorname{diag}(1/3,1).
$$

Let $Z_j=\det(T_j^*T_j)$ and $G_j=\det\operatorname{Gram}(T_jy,T_jz)$. Direct calculation gives

| Map | $Z_j$ | $G_j$ | $Z_1/Z_j$ |
| --- | --- | --- | --- |
| $T_1$ | $1$ | $36/25$ | $1$ |
| $T_2$ | $1/4$ | $9/25$ | $4$ |
| $T_3$ | $1/9$ | $4/25$ | $9$ |

Use $T_2$ at $2$, $T_3$ at $3$ and $T_1$ at every other prime. At each place the comparison recovers $G_1$:

$$
G_1=4G_2=9G_3,
\qquad
\frac{36}{25}\cdot\frac14\cdot\frac19\cdot25=1.
$$

At $5$, multiplication by $5$ makes every image of $y$ integral; at other primes no carrying factor is needed. Thus $\delta=\log5$. All images of $z$ are integral, so $B_{\mathrm{denom}}=0$. The archimedean allowances are $c=\log(9/25)$ and $B_{\mathrm{aux}}=\log4$.

For the ratio family, the common multiplier $A=1/36$ gives $1/9$ at $2$, $1/4$ at $3$, and $1/36$ elsewhere. These are integral at their designated places. The resulting signed bound is $B_{\mathrm{volume}}=-\log36$, with zero local errors. All five charges now give equality:

$$
\log(9/25)+2\log5+\log4+0-\log36=0.
$$

The index factor can alternatively use common multiplier $25$ and zero local errors, with archimedean allowance $2\log5$. Combining the two multipliers gives $25/36$, which sends the fixed determinant $G_1$ to $1$. This model realises the finite dimensional identities underlying the arithmetic comparison.

## 9. Primary references and their scope

**Product formula.** E. Bombieri and W. Gubler, *Heights in Diophantine Geometry*, Cambridge University Press, 2006: Corollary 1.3.2, p. 5; normalisation 1.3.6 and Lemma 1.3.7, pp. 6–7; Proposition 1.4.4, p. 10. The [publisher's ten-page excerpt](https://assets.cambridge.org/97805218/46158/excerpt/9780521846158_excerpt.pdf) supplies these statements. The signed family lemma above is a deduction from the product formula. The accessible excerpt does not include the book's later general definitions of height.

**Determinant method.** D. R. Heath-Brown, “The density of rational points on curves and surfaces”, *Annals of Mathematics* 155 (2002), 553–598, §3, Lemma 6 and equations (3.6)–(3.9), p. 572: [typeset article](https://arxiv.org/pdf/math/0405392), [journal record](https://annals.math.princeton.edu/2002/155-2/p06). The argument on pp. 570–572 compares an integral evaluation determinant's prime-power divisor with its archimedean size and forces it to vanish when the former is too large. Here injectivity supplies a nonzero determinant, so the comparison bounds the remainder in the upper estimate. The theta-lift estimates are supplied by the construction in the paper. The outline's bibliography key `HB` denotes a different Heath-Brown article, from 1995.

**Inner products and trace comparison.** S. Rallis, “Injectivity properties of liftings associated to Weil representations”, *Compositio Mathematica* 52 (1984), 139–169: Proposition 1.1, pp. 149–150; Remark 1.2, p. 152; Theorem 2.1 and Remark 2.2, p. 160, in the [original article](https://www.numdam.org/item/CM_1984__52_2_139_0.pdf). These passages give the convolution kernel, its relation to a Weil matrix coefficient, and a Hecke trace comparison in the orthogonal–symplectic setting. Proposition 1.1 assumes $m>2(k+k')+2$ in that paper's notation. The specialised unitary identity used above includes the specified test data and normalisations from the present construction.

**Ranges of the Siegel–Weil and Rallis formulas.** W. T. Gan, Y. Qiu and S. Takeda, “The regularized Siegel–Weil formula (the second term identity) and the Rallis inner product formula”, [arXiv:1207.4709v3](https://arxiv.org/pdf/1207.4709v3): §1.3, equation (1.1), p. 2; §§1.4–1.7, pp. 2–3; §11.4, p. 53. The introduction gives the doubled seesaw and identifies the earlier Kudla–Rallis first-term result as symplectic–orthogonal. The range table includes $m>2d(n)$ in the convergent range. Their Theorem 11.4, p. 54, has the stated second-term-range, cuspidality and lower-lift-vanishing hypotheses. These are preprint page numbers. The present operator comparison uses its own rank data and the theorem supplied for those data.
