# Retaining the smaller terms in the determinant bound

The determinant argument yields

$$
D(h-\mathcal E-2b)\le c+2\delta
$$

before replacing $b$ by $\mathcal E$. Keeping these two $b$-terms gives a coefficient tending to $42$ in the bound for $m\,\mathrm{rem}/\mathcal E$. A sufficient explicit coefficient is $43$ when $\log b\ge40$. Therefore $\log b\ge43$ suffices for the final absorption into $fa(\log b)^5$, once the preceding admissibility conditions hold.

The proof uses the estimates in [A Gram determinant](#mark:step:8). Its linear algebra, local comparisons and signed product formula are proved in [determinant-method.md](determinant-method.md). The rational comparisons below are reproduced by [check_costs.py](../calculations/check_costs.py), with the actual output in [check_costs-output.json](../calculations/check_costs-output.json).

## 1. Quantities and hypotheses

Let $D>0$ be the target dimension, $n$ the number of selected independent forms, $n'=D-n$, $m$ the number of lifts and $\mathrm{rem}$ the signed remainder in [its defining formula](#mark:eq:rem). Put

$$
L=\log b,\qquad a=xb,\qquad
\mathcal E=faL^4,\qquad \rho=n/D.
$$

Here $f$ is the number of chosen complex embeddings. The quantitative inputs are

$$
\begin{gathered}
1-4/b^2\le\rho\le1,\qquad h\ge0,\\
c=n(h-m\,\mathrm{rem}+\mathcal E),\\
\delta\le10D\log(1+2b^2)\,faL^3,\\
B_{\mathrm{aux}}=2x_1^2b^2,\qquad
B_{\mathrm{denom}}=b,\qquad
B_{\mathrm{volume}}=D(b+\mathcal E-h).
\end{gathered}
$$

The scale conditions used for completion are $b\ge16x_1^2$ and $b^2\ge8$. For the explicit coefficient below, assume also $f,x\ge1$ and $L\ge40$. All other conditions supplying the construction and these estimates remain hypotheses.

## 2. The unabsorbed lower bound

The product formula gives

$$
0\le c+2\delta+n'(B_{\mathrm{aux}}+B_{\mathrm{denom}})
+B_{\mathrm{volume}}.
$$

Since $n'\le4D/b^2$,

$$
\begin{aligned}
n'(2x_1^2b^2+b)
&\le D(8x_1^2+4/b)\\
&\le D(b/2+b/2)=Db.
\end{aligned}
$$

The two half-budget estimates follow respectively from $b\ge16x_1^2$ and $b^2\ge8$. Consequently

$$
D(h-\mathcal E-2b)\le c+2\delta.
$$

Replacing both occurrences of $b$ by $\mathcal E$ yields the stated [bound (H3)](#mark:eq:Hlarge). Retaining them gives the improvement below.

## 3. Cancellation of the common main amount

Substitute $c=n(h-m\,\mathrm{rem}+\mathcal E)$ and rearrange:

$$
nm\,\mathrm{rem}
\le(n-D)h+(n+D)\mathcal E+2Db+2\delta.
$$

The first term is nonpositive because $n\le D$ and $h\ge0$. After division by $n\mathcal E$,

$$
\frac{m\,\mathrm{rem}}{\mathcal E}
\le1+\frac{1+2b/\mathcal E+2\delta/(D\mathcal E)}{\rho}.
$$

The index estimate gives

$$
\frac{2\delta}{D\mathcal E}
\le\frac{20\log(1+2b^2)}L.
$$

Using $\log(1+2b^2)=2L+\log(2+b^{-2})$ and $b/\mathcal E=1/(fxL^4)$ yields

$$
\frac{m\,\mathrm{rem}}{\mathcal E}
\le
1+\frac{41+20\log(2+b^{-2})/L+2/(fxL^4)}{1-4/b^2}.
$$

The numerator being divided by $\rho$ is positive, so replacing $\rho$ by its lower bound preserves the inequality. The coefficient on the right tends to $42$ as $b\to\infty$, uniformly when $fx\ge1$. More explicitly, it is

$$
42+O\left(L^{-1}+L^{-4}+b^{-2}\right).
$$

The $40$ comes from the two carrying determinants in the index estimate, $1$ comes from the chain error, and the outer $1$ comes from the selected family's upper estimate. The completion terms are $o(1)$ after division by $\mathcal E$.

## 4. A fully rational sufficient bound

Assume $L\ge40$ and $f,x\ge1$. First $b=e^L\ge e^{40}>64$: the first three terms of the exponential series already give $1+40+40^2/2=841$.

Therefore

$$
1-4/b^2\ge1-4/64^2=1023/1024\ge999/1000.
$$

Also $2+b^{-2}\le2+1/4096<5/2<e$, where $e>1+1+1/2=5/2$. Hence $\log(2+b^{-2})<1$, and

$$
\frac{20\log(2+b^{-2})}L<\frac12.
$$

Finally,

$$
\frac2{fxL^4}\le\frac2{40^4}=\frac1{1280000}<\frac1{1000}.
$$

The coefficient in §3 is thus strictly less than

$$
1+\frac{41+1/2+1/1000}{999/1000}
=\frac{42500}{999}<43.
$$

The exact gap in the final comparison is

$$
43-\frac{42500}{999}=\frac{457}{999}>0.
$$

The script checks these rational inequalities with Python's standard-library `Fraction` type. Its optional numerical rows evaluate the less rounded coefficient at several values of $L$ with $fx=1$; those rows illustrate the bound and are separate from its proof.

## 5. What the threshold means

The conclusion at $L\ge40$ is

$$
m\,\mathrm{rem}\le43\mathcal E.
$$

When $L\ge43$,

$$
m\,\mathrm{rem}\le43faL^4\le faL^5.
$$

This is the final absorption needed in the neighbouring argument. The threshold concerns that algebraic step after the dimension, divisibility, completion and comparison estimates have been established. The admissibility conditions determine how large $x$ must be for those estimates to apply. The coefficient $43$ is a sufficient explicit choice; the less rounded expression in §3 retains more information.

## 6. The field-degree scale, including the floor

The parameter definitions in [the dimension discussion](#mark:eq:nsize) give

$$
2^s=m^{22},\qquad
f=\varphi(Q)2^s3^{\lfloor\log_3s\rfloor+5},\qquad
\sqrt x\le m\le2\sqrt x.
$$

Here $Q$ is fixed and $s\ge1$. Set $j=\lfloor\log_3s\rfloor$. The inequalities $3^j\le s<3^{j+1}$ imply

$$
81s<3^{j+5}\le243s.
$$

Taking logarithms of the bounds on $m$ also gives

$$
\frac{11\log x}{\log2}\le s
\le\frac{11\log x}{\log2}+22,
\qquad
x^{11}\le2^s\le2^{22}x^{11}.
$$

Consequently, for $x>1$,

$$
\frac{891\varphi(Q)}{\log2}\,x^{11}\log x
<f
\le243\cdot2^{22}\varphi(Q)x^{11}
\left(\frac{11\log x}{\log2}+22\right).
$$

This proves $f\asymp_Q x^{11}\log x$. The floor contributes a factor between $81s$ and $243s$, so it cannot be treated as a bounded factor independent of $x$. The script checks representative integer boundary cases using integer powers of $3$, with no floating-point logarithms.

## 7. Mass scaling and the ambient-dimension estimate

Let $\mathcal G$ be an algebraic group definite at infinity over a number field $F$, and let $K'\subset K\subset\mathcal G(\mathbf A_{F,f})$ be compact open subgroups of finite index. Suppose the class sets are finite and their stabilisers are finite. Write

$$
\operatorname{mass}(K)=\sum_i\frac1{|\Gamma_i|},
\qquad
\Gamma_i=\mathcal G(F)\cap g_iKg_i^{-1},
$$

where $g_i$ are representatives of $\mathcal G(F)\backslash\mathcal G(\mathbf A_{F,f})/K$.

The refined classes over $g_i$ are the $\Gamma_i$-orbits on the finite set $K/K'$, where $\gamma\in\Gamma_i$ acts by left multiplication with $g_i^{-1}\gamma g_i$. If $\Gamma_{i,k}$ is the stabiliser of $kK'$, orbit–stabiliser gives

$$
\sum_{[k]}\frac1{|\Gamma_{i,k}|}
=\frac1{|\Gamma_i|}\sum_{[k]}|\Gamma_i kK'|
=\frac{[K:K']}{|\Gamma_i|}.
$$

Summing proves

$$
\operatorname{mass}(K')=[K:K']\operatorname{mass}(K).
$$

For a coefficient representation $V$, evaluation at the class representatives identifies the space of algebraic modular forms with $\bigoplus_iV^{\Gamma_i}$. Indeed, an equivariant function is determined by its representative values, and stabiliser invariance is the condition making those values well-defined on their classes. When the final stabilisers are trivial, its dimension is $(\dim V)\operatorname{mass}(K')$.

For the untwisted final level in the section, the level index is

$$
[K_0:K_R]=\prod_{i=0,1}|\operatorname{GL}_R(\mathbf F_{p_i})|^f,
\qquad M=p_0p_1.
$$

Counting ordered independent columns gives

$$
|\operatorname{GL}_R(\mathbf F_p)|
=\prod_{j=0}^{R-1}(p^R-p^j)
=p^{R^2}\prod_{j=1}^R(1-p^{-j}).
$$

Thus the dimension of all forms on this final definite space satisfies the exact identity

$$
\begin{aligned}
\log\dim\mathcal A_R
&=fR^2\log M+\log\dim V_R+\log\operatorname{mass}(E,R)\\
&\quad+f\sum_{i=0,1}\sum_{j=1}^R\log(1-p_i^{-j}).
\end{aligned}
$$

For $0\le u\le1/2$, integration gives $-\log(1-u)=\int_0^u(1-t)^{-1}\,dt\le2u$. Therefore the last correction obeys

$$
0\le-f\sum_{i=0,1}\sum_{j=1}^R\log(1-p_i^{-j})
\le\frac{2f}{p_0-1}+\frac{2f}{p_1-1}.
$$

The two routes to the final space have the same rank. With $k=r+1-m$ and $t=5r$,

$$
R=r+mt=k+m(t+1)-1=r(1+5m).
$$

The bounds $x^5\le r\le3x^5$ and $\sqrt x\le m\le2\sqrt x$ give

$$
5x^{11/2}\le R\le30x^{11/2}+3x^5.
$$

The lower bound follows from $R\ge5rm$; the upper bound follows by substituting the upper estimates for $r$ and $m$ into $r(1+5m)$. The script compares the polynomial coefficients in the rank identities and checks representative rational cases of the bounds.

Thus $R\asymp x^{11/2}$, and $b^{20}\le M\le b^{22}$ gives $\log M\asymp\log b$. The field-degree estimate now establishes the scale of the level term $fR^2\log M$. A leading asymptotic for the full dimension additionally requires estimates for the weight dimension and the mass. The determinant argument uses $n/D$ in the original target space, so these additional ambient-dimension estimates are independent of the proof of the remainder bound.

### References for the dimension statements

Armand Borel, “Some finiteness properties of adele groups over number fields”, *Publications Mathématiques de l'IHÉS* 16 (1963), 5–30, Theorem 5.1, printed p. 19: [original article](https://www.numdam.org/item/PMIHES_1963__16__5_0.pdf). This supplies the relevant adelic finiteness statement; changing the compact open subgroup uses finite-index commensurability.

Wee Teck Gan, Jonathan Hanke and Jiu-Kang Yu, “On an exact mass formula of Shimura”: [author copy](https://web.math.princeton.edu/~jonhanke/Web-02/Mass-Formula-of-Shimura/shimura-mass.pdf), equation (2.2), author-copy p. 103; Proposition 2.13, p. 105; equation (4.1), p. 109; Propositions 4.4–4.5, p. 110. The formulas depend on the specified local subgroups, lattice data and measure normalisation. These page numbers belong to the author copy, whose pagination differs from the journal pagination recorded in the outline.

Benedict H. Gross, “Algebraic modular forms”, *Israel Journal of Mathematics* 113 (1999), 61–93: [publisher record](https://link.springer.com/article/10.1007/BF02780173). The original full text was unavailable, so an exact proposition locator remains unverified. The evaluation argument above proves the fixed-vector description needed here directly.
