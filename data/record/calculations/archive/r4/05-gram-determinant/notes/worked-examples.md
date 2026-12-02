# Exact models for the Gram comparison

The models below expose the quantities entering the determinant argument. The pairing is conjugate-linear in its first variable, and every map is injective. Integral vectors mean vectors whose coordinates belong to the chosen valuation ring. Every displayed logarithmic identity is checked by exact rational coefficients of logarithms of primes in [check_gram_models.py](../calculations/check_gram_models.py); the algebraic Gram calculations use a fixed complex-conjugation involution in an explicitly presented number field.

## 1. Main example: two twist primes and one denominator prime

Take the source basis

$$
y=(3/5,0),\qquad z=(0,2)
$$

in the standard hermitian plane. Let

$$
T_1=I,\qquad T_2=\operatorname{diag}(1,1/2),\qquad
T_3=\operatorname{diag}(1/3,1).
$$

The selected family has one member, and $z$ completes it to a basis. Write

$$
Z_j=\det(T_j^*T_j),\qquad
G_j=\det\operatorname{Gram}(T_jy,T_jz).
$$

Then

$$
(Z_1,Z_2,Z_3)=(1,1/4,1/9),\qquad
(G_1,G_2,G_3)=(36/25,9/25,4/25).
$$

At the prime $2$ choose $T_2$; at $3$ choose $T_3$; at every other prime choose $T_1$. These choices estimate the fixed number $G_1$ through

$$
G_1=4G_2=9G_3.
$$

The following table records every nontrivial local absolute value, normalised by $|p|_p=p^{-1}$.

| Prime | Chosen map | Chosen Gram determinant | Ratio $Z_1/Z_j$ | $|G_1|_p$ |
|---:|---|---:|---:|---:|
| $2$ | $T_2$ | $9/25$ | $4$ | $1/4$ |
| $3$ | $T_3$ | $4/25$ | $9$ | $1/9$ |
| $5$ | $T_1$ | $36/25$ | $1$ | $25$ |

The product formula is

$$
\frac{36}{25}\cdot\frac14\cdot\frac19\cdot25=1.
$$

Thus there are two primes at which the auxiliary map changes and three primes with nontrivial contributions to the product formula.

### Index and completion

At $5$, the scalar carrying matrix $U_5=5$ makes all three selected images integral:

$$
5T_1y=(3,0),\quad 5T_2y=(3,0),\quad 5T_3y=(1,0).
$$

At every other prime, $U_p=1$ works for all three maps. The local index losses are therefore $a_5=1$ and $a_p=0$ otherwise, giving $\delta=\log5$. Conjugation fixes these rational matrices, so the two pairing slots contribute $2\delta$.

The auxiliary images are $T_1z=(0,2)$, $T_2z=(0,1)$ and $T_3z=(0,2)$. They are integral everywhere; choose $\gamma(j)=1$. Their untwisted squared norm is $4$, so $B_{\mathrm{aux}}=\log4$ and $B_{\mathrm{denom}}=0$. The selected untwisted Gram determinant is $9/25$, hence the exact covolume bound is $c=\log(9/25)<0$.

### The common multipliers

Let $S_p=G_j$ and $R_p=Z_1/Z_j$ for the map chosen at $p$. The common multiplier $A_{\mathrm{index}}=25$ makes $A_{\mathrm{index}}S_p$ integral at every prime. Its values are $9$ at $2$, $4$ at $3$ and $36$ elsewhere, giving the allowance $\log25=2\delta$.

For the ratio family use the single multiplier $A_{\mathrm{volume}}=1/36$. Its local products are

$$
A_{\mathrm{volume}}R_2=1/9,\qquad
A_{\mathrm{volume}}R_3=1/4,\qquad
A_{\mathrm{volume}}R_p=1/36\quad(p\ne2,3).
$$

Each is integral at the place where it is used. All local height costs can be zero, while the archimedean allowance is $B_{\mathrm{volume}}=-\log36$. Multiplying the global certificates gives

$$
A_{\mathrm{index}}A_{\mathrm{volume}}G_1
=\frac{25}{36}\frac{36}{25}=1.
$$

The comparison is attained:

$$
c+2\delta+B_{\mathrm{aux}}+B_{\mathrm{denom}}+B_{\mathrm{volume}}
=\log(9/25)+\log25+\log4-\log36=0.
$$

The calculation checks each carrying matrix uniformly over all three maps. Both the index and ratio certificates use one multiplier for the entire family of places.

## 2. Two vectors with a negative scalar conjugate

Put

$$
\alpha=\sqrt{1+\sqrt2},\qquad \beta=1/\alpha=\sqrt{\sqrt2-1},
\qquad V=\begin{pmatrix}\alpha&1\\0&1\end{pmatrix}.
$$

The columns of $V$ are the vectors. Work in the normal closure

$$
L=\mathbb Q(\alpha,i),\qquad \alpha^4-2\alpha^2-1=0.
$$

Fix ordinary complex conjugation by $\overline\alpha=\alpha$ and $\overline i=-i$. The automorphism $\sigma$ is specified by $\sigma(\alpha)=i/\alpha$ and $\sigma(i)=i$. Its conjugate $\sigma^c(z)=\overline{\sigma(\overline z)}$ sends $\alpha$ to $-i/\alpha$. This uses the same involution throughout the calculation.

The ordinary Gram determinant and the two coordinate-conjugate Gram determinants are

$$
H=1+\sqrt2,\qquad H_\sigma=H_{\sigma^c}=\sqrt2-1.
$$

The mixed matrix is

$$
(\sigma^cV)^*\sigma V
=\begin{pmatrix}-\beta^2&i\beta\\i\beta&2\end{pmatrix}
=\sigma(V^*V).
$$

Its determinant is $-\beta^2=1-\sqrt2=\sigma(H)<0$. Therefore

$$
|\sigma(H)|^2=H_\sigma H_{\sigma^c}.
$$

The equality is the determinant Cauchy–Schwarz equality. In this square full-rank example both exterior products lie in the same one-dimensional exterior power. The uniform covolume bound is $c=\log(1+\sqrt2)$, attained at the original embedding.

For the field statements, $\alpha^2=1+\sqrt2$ has norm $-1$ from $\mathbb Q(\sqrt2)$, so it is not a square in that real quadratic field. Thus $[\mathbb Q(\alpha):\mathbb Q]=4$, and adjoining $i$ gives degree $8$. The roots of the defining polynomial are $\pm\alpha$ and $\pm i/\alpha$. The matrix and norm identities are verified in the basis $1,\alpha,\alpha^2,\alpha^3,i,i\alpha,i\alpha^2,i\alpha^3$. The norm of $H$ is $-1$ from $\mathbb Q(\sqrt2)$ and $1$ from either $\mathbb Q(\alpha)$ or $L$.

The negative scalar conjugate and positive coordinate-conjugate Gram determinant arise from the same two vectors. Their mixed pairing identifies the scalar to which the product formula applies.

## 3. A combined algebraic model

One example can exhibit the negative scalar conjugate and every prime weight in the signed comparison. Put $\alpha=2^{1/4}>0$, take

$$
y=\alpha e_1,\qquad z=e_2,\qquad
T_1=\operatorname{diag}(1,6),\quad
T_a=\operatorname{diag}(1/2,1),\quad
T_b=\operatorname{diag}(1/3,1).
$$

All three maps are allowed at every prime. Take standard coordinate lattices and $\gamma=1$ for every map. The three completed determinants are

$$
G_1=36\sqrt2,\qquad G_a=\sqrt2/4,\qquad G_b=\sqrt2/9,
$$

and the map-volume ratios are $144$ and $324$. Choose $a$ at $2$, $b$ at $3$ and the trivial map elsewhere. The fixed number is always $G_1$.

### The mixed determinant

The coefficient field $F=\mathbb Q(\alpha)$ has degree four and signature $(2,1)$. Its normal closure is $L=F(i)$. Ordinary complex conjugation fixes $\alpha$ and negates $i$. Put $\sigma(\alpha)=i\alpha$, $\sigma(i)=i$. Then $\sigma^c(\alpha)=-i\alpha$. For the completed coordinate matrix $V=\operatorname{diag}(\alpha,6)$,

$$
\det((\sigma^cV)^*\sigma V)=-36\sqrt2=\sigma(G_1),
$$

whereas $\det((\sigma V)^*\sigma V)=36\sqrt2$. Every embedding of $F$ has this same positive coordinate-conjugate Gram determinant. Every scalar conjugate of $G_1$ has absolute value $36\sqrt2$. Both the mixed determinant bound and the uniform archimedean bound are therefore attained.

### Exact local carrying matrices

Since $\alpha^4=2$, every extension of the $p$-adic valuation normalised by $v_p(p)=1$ satisfies

$$
v_p(\alpha)=\frac14v_p(2).
$$

Choose

$$
U_2=2/\alpha=\alpha^3,\qquad
U_3=3/\alpha=\frac32\alpha^3,\qquad
U_p=1\quad(p\ne2,3).
$$

At $2$ the three selected images, after multiplying by $U_2$, are $(2,0),(1,0),(2/3,0)$. At $3$ they are $(3,0),(3/2,0),(1,0)$. Thus each carrying matrix works for every allowed map at its place. Its valuation is $3/4$ at $2$ and $1$ at $3$, giving

$$
\delta=\frac34\log2+\log3.
$$

All auxiliary images are integral. Their untwisted squared norm is $36$, so

$$
c=\tfrac12\log2,\qquad B_{\mathrm{aux}}=\log36,
\qquad B_{\mathrm{denom}}=0.
$$

The common multiplier for the chosen Gram family is $A_{\mathrm{index}}=36/\sqrt2=18\sqrt2$. Its products with $G_a$, $G_b$ and $G_1$ are respectively $9$, $4$ and $1296$. All conjugates of this multiplier have absolute value $36/\sqrt2$, giving the allowance

$$
\log(36/\sqrt2)=\tfrac32\log2+2\log3=2\delta.
$$

The ratio-family multiplier is $A_{\mathrm{volume}}=1/1296$. Its products with the chosen ratios are $1/9$ at $2$, $1/4$ at $3$ and $1/1296$ elsewhere, all integral at their assigned places. Thus $B_{\mathrm{volume}}=-\log1296$. These witnesses multiply to

$$
A_{\mathrm{index}}A_{\mathrm{volume}}G_1=1,
$$

and the complete signed comparison is

$$
\tfrac12\log2+
\left(\tfrac32\log2+2\log3\right)
+\left(2\log2+2\log3\right)
-\left(4\log2+4\log3\right)=0.
$$

### All places and their degree weights

The product formula over $F$ counts all four complex embeddings, including both members of the complex pair. The polynomial $X^4-2$ is Eisenstein at $2$, so there is one prime above $2$, with ramification index $4$ and residue degree $1$. At $3$,

$$
X^4-2=(X^2+X+2)(X^2+2X+2)\pmod3.
$$

Both quadratic factors are irreducible. The power-basis discriminant is $-2^{11}$, so Dedekind factorisation applies at $3$: there are two primes, each with ramification index $1$ and residue degree $2$.

| Place | $e$ | $f$ | Weight $ef/[F:\mathbb Q]$ | Normalised valuation of $G_1$ | Integral ideal valuation |
|---|---:|---:|---:|---:|---:|
| Unique prime over $2$ | $4$ | $1$ | $1$ | $5/2$ | $10$ |
| First prime over $3$ | $1$ | $2$ | $1/2$ | $2$ | $2$ |
| Second prime over $3$ | $1$ | $2$ | $1/2$ | $2$ | $2$ |

The normalised archimedean contribution is

$$
\frac14\sum_{\tau:F\hookrightarrow\mathbb C}\log|\tau G_1|
=\log(36\sqrt2)=\frac52\log2+2\log3.
$$

The normalised finite contribution is

$$
-\frac52\log2-\frac12(2\log3)-\frac12(2\log3)
=-\frac52\log2-2\log3.
$$

Every other finite contribution is zero. In the prime-ideal convention, the same identity is the norm equality

$$
|\mathrm N_{F/\mathbb Q}(G_1)|=2^{10}3^8=6718464.
$$

The exact program verifies all four embeddings, the fixed involution and its conjugated automorphism, the polynomial factorisation at $3$, every carrying scalar and every coefficient of the signed logarithmic sum. This is an ordinary algebraic model of the abstract comparison. The automorphic data and their asymptotic existence are separate inputs in the paper.

## 4. A model with a nonzero auxiliary denominator charge

For a model with a nonzero auxiliary denominator allowance, take

$$
y=(1/2,0),\qquad z=(0,1/3),\qquad
T_1=\operatorname{diag}(4,9),\qquad T_\xi=I.
$$

These data give $G_1=36$, $G_\xi=1/36$ and $Z_1/Z_\xi=1296$. Complete the local choices as follows: use $\xi$ at $2$ and $3$, the trivial map elsewhere, and set $\gamma(1)=1$, $\gamma(\xi)=3$. Both scaled auxiliary images are integral everywhere. The index is $\delta=\log2$, supplied by $U_2=2$ and $U_p=1$ elsewhere.

At $2$ and $3$, the three factors in the local completed-determinant identity are

$$
\gamma(\xi)^2G_\xi=1/4,\qquad
\gamma(\xi)^{-2}=1/9,\qquad
Z_1/Z_\xi=1296.
$$

Their product is $36$. The common multipliers for these three families can be taken as $4$, $9$ and $1/1296$, respectively. They give height allowances $2\delta=\log4$, $B_{\mathrm{denom}}=\log9$ and $B_{\mathrm{volume}}=-\log1296$. At every other prime the trivial-map factors are $36,1,1$ and the same multipliers are integral at their assigned places.

The selected untwisted squared norm is $4$ and the auxiliary squared norm is $9$, so

$$
c+2\delta+B_{\mathrm{aux}}+B_{\mathrm{denom}}+B_{\mathrm{volume}}
=\log4+\log4+\log9+\log9-\log1296=0.
$$

The positive auxiliary denominator charge comes from $\gamma(\xi)^{-2}=1/9$. The scalar $\gamma(\xi)=3$ makes the auxiliary lift integral, and the multiplier $9$ records the cost of removing that scalar from the completed determinant. This accounts for every term of the comparison with a nonzero denominator allowance.

## 5. Rational model with selected volume one

Take $y=e_1$, $z=e_2$ and

$$
T_1=\operatorname{diag}(1,6),\qquad
T_a=\operatorname{diag}(1/2,1),\qquad
T_b=\operatorname{diag}(1/3,1).
$$

The selected untwisted Gram determinant is $1$, so $c=0$. The completed determinants are

$$
G_1=36,\qquad G_a=1/4,\qquad G_b=1/9.
$$

Choose $a$ at $2$, $b$ at $3$ and the trivial map elsewhere. Then $G_1=144G_a=324G_b$. The carrying scalars $U_2=2$ and $U_3=3$ make all three selected images integral at their respective primes. The auxiliary images are $(0,6),(0,1),(0,1)$ and are integral everywhere. Hence

$$
\delta=\log6,\qquad B_{\mathrm{aux}}=\log36,
\qquad B_{\mathrm{denom}}=0.
$$

The common index multiplier is $36$. Its products with the chosen Gram determinants are $9$ at $2$, $4$ at $3$ and $1296$ elsewhere. The common ratio multiplier is $1/1296$; its products with the chosen ratios are $1/9$ at $2$, $1/4$ at $3$ and $1/1296$ elsewhere. Each product is integral at its assigned place, so the signed ratio allowance is $B_{\mathrm{volume}}=-\log1296$.

The completed determinant obeys

$$
36\cdot\frac14\cdot\frac19=1,
$$

and the comparison is

$$
0+2\log6+\log36+0-\log1296=0.
$$

This rational model has no denominator prime beyond its two twist primes. The main example in Section 1 adds the denominator prime $5$ and allows $c<0$. The algebraic model in Section 3 adds a negative scalar conjugate and the local degree weights of a number field.

## Reproduction and formal context

Run `python3 calculations/check_gram_models.py > calculations/check_gram_models-output.json` from the return root. All checks are exact and use the Python standard library. The output contains the complete matrices, local valuations, common multipliers, prime-ideal weights and logarithmic coefficients.

The algebraic hypotheses being illustrated are stated at the supplied revision `72fead102f663d5c7a407964a13dc0cf9d977207` in:

- `grh/src/New/Reduction/Lattices/Heights.lean`, lines 37–48, the common-multiplier definition; lines 137 onward, multiplication of certificates.
- `grh/src/New/Reduction/Lattices/TwistedLattice.lean`, lines 68–76, carrying matrices; lines 99–137, the twisted-lattice data and fixed rational metric; lines 444–463, the two-slot index contribution; lines 477–508, the completed determinant and product-formula comparison.

These examples are proved by the displayed calculations and checked with exact arithmetic. The accompanying script does not compile a new Lean theorem.
