# A complete two-prime determinant and height ledger

This rational example instantiates the linear algebra and the common-multiplier height definition used in Theorem C. Its purpose is to make all signs and both index factors visible in one calculation. The labels assigned to the two maps below specify which map is allowed at a prime; they do not assert the existence of an automorphic representation or a Hecke character.

## The vectors, maps and index

Use the ordinary positive definite pairing on $V=\mathbb C^2$, with the following rational vectors and maps. Set

$$
y=\frac12e_1,\qquad z=\frac13e_2,\qquad
T_1=\operatorname{diag}(2,3),\qquad T_\xi=I_2.
$$

The selected family consists of $y$. Its untwisted lift is $T_1y=e_1$, so its logarithmic squared covolume is $c=0$. Complete it to the basis $w=(y,z)$; the added untwisted lift is $T_1z=e_2$, with auxiliary archimedean cost $B_{\mathrm{aux}}=0$.

Give the two maps the abstract conductor labels $C(1)=1$ and $C(\xi)=5$. At a prime $\ell$, allow a label exactly when $\ell\nmid C(t)$. Thus both maps are allowed away from $5$, and only $T_1$ is allowed at $5$.

The scalar carrying matrices

$$
U_2=(2),\qquad U_\ell=(1)\quad(\ell\ne2)
$$

make the selected vector integral for every allowed map. At $2$, the two transformed lifts are $2e_1$ and $e_1$; away from $2$, the original two lifts $e_1$ and $e_1/2$ are integral. Therefore an index bound is $\delta=\log2$. All coordinates are rational, so this also checks every full isomorphism into an algebraic closure of $\mathbb Q_\ell$. The same carrying matrix works before the map is chosen.

## Completion and the determinant ratio

Write $G_t=\det\operatorname{Gram}(T_tw)$ and $Z(t)=\det(T_t^*T_t)$. Direct calculation gives

$$
\det\operatorname{Gram}(w)=\frac1{36},\qquad
G_1=1,\quad G_\xi=\frac1{36},\qquad
Z(1)=36,\quad Z(\xi)=1.
$$

For each map,

$$
G_t=Z(t)\det\operatorname{Gram}(w).
$$

Consequently $G_1/G_\xi=Z(1)/Z(\xi)=36$. Completion is essential: the corresponding ratio for the one-vector family $y$ is only $4$.

Choose $t(\ell)=\xi$ away from $5$ and $t(5)=1$. Put $\gamma(\xi)=3$ and $\gamma(1)=1$; these factors clear the denominators of the added vector's allowed lifts. At every prime the fixed determinant has the factorisation

$$
G_1=\bigl(\gamma(t)^2G_t\bigr)\,\gamma(t)^{-2}\,
\frac{Z(1)}{Z(t)}.
$$

## The local and global costs

The three families in that factorisation are $(1/4,1/9,36)$ away from $5$, and $(1,1,1)$ at $5$. The decisive local valuations are:

| Prime | $v_\ell(\gamma^2G_t)$ | $v_\ell(\gamma^{-2})$ | $v_\ell(Z(1)/Z(t))$ | Sum |
| --- | ---: | ---: | ---: | ---: |
| $2$ | $-2$ | $0$ | $2$ | $0$ |
| $3$ | $0$ | $-2$ | $2$ | $0$ |
| $5$ | $0$ | $0$ | $0$ | $0$ |
| Other primes | $0$ | $0$ | $0$ | $0$ |

Use the respective common multipliers

$$
H_{\mathrm{Gram}}=4,\qquad H_{\mathrm{denom}}=9,\qquad
H_{\mathrm{volume}}=\frac1{36}.
$$

Each multiplier is independent of the prime. Each multiplied family is integral at its selected prime, so every finite local allowance can be zero. The respective signed height bounds are therefore

$$
2\log2,\qquad 2\log3,\qquad -\log36.
$$

The negative third cost is permitted: the height definition allows a real archimedean bound $\alpha$, while its finite allowances must be nonnegative. Here the rational multiplier $1/36$ has archimedean logarithm $-\log36$.

The multipliers multiply to $1$, and the three local factors multiply to the single fixed determinant $G_1=1$. The product-formula inequality becomes the exact equality

$$
c+2\delta+B_{\mathrm{aux}}+B_{\mathrm{denom}}+B_{\mathrm{volume}}
=0+2\log2+0+2\log3-\log36=0.
$$

This example demonstrates how locally changing the map is compatible with one product formula. The three families may vary with the prime; the determinant to which the final product formula applies stays fixed.

## Reproduction and source comparison

Run `python3 calculations/two_prime_ledger.py` from the return root. It uses exact rational arithmetic throughout. The output is `calculations/two_prime_ledger.output.json`. Assertions check the Gram identities, every permitted-map index condition at the relevant primes, all common multipliers and the exact multiplicative identity underlying the logarithmic cancellation. All other primes see units because the numerators and denominators are supported at $2$ and $3$.

The comparison is with the definitions and lemmas at revision `72fead102f663d5c7a407964a13dc0cf9d977207`:

- `grh/src/New/Reduction/Lattices/Heights.lean:31–52`: full finite isomorphisms and the common-multiplier definition.
- `grh/src/New/Reduction/Lattices/TwistedLattice.lean:143–164`: simultaneous integrality and the index quantifiers.
- `grh/src/New/Reduction/Lattices/TwistedLattice.lean:406–463`: the two determinant losses and the height of the cleared Gram determinant.
- `grh/src/New/Reduction/Lattices/TwistedLattice.lean:468–508`: completion, the determinant ratio and the final nonnegative sum.

Constructing a genuine one-exchange automorphic example with all the specified levels, Schwartz data and seesaw scalar remains a separate task. This calculation supplies the complete elementary ledger only.
