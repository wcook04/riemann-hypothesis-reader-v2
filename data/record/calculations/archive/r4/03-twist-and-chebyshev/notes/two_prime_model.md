# A two-prime product-formula comparison

The example attains equality in
$$
0\le c+2\delta+n'(b_{\mathrm{short}}+b_{\mathrm{denom}})
+b_{\mathrm{volume}},
$$
the [formal family comparison](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/Lattices/TwistedLattice.lean#L467-L508). It shows how the index, completing vector and twist-volume ratio account for the same completed Gram determinant.

## The vectors and lifts

Give $V=\mathbb C^2$ its standard hermitian pairing and take
$$
\Theta_1=I_2,\qquad
\Theta_t=\operatorname{diag}(1/2,3),\qquad
y=(1/2,0),\qquad z=(0,1/9).
$$
Both lifts are injective, and $y,z$ form a basis, so $n=n'=1$.

At each finite embedding $\iota\mid p$, give both target spaces the coordinate lattice $\mathcal O_\iota^2$ and allow both twists. The pairing is integral when its first vector is integral at $\bar\iota$ and its second at $\iota$: conjugating the first vector puts both coordinate factors in $\mathcal O_\iota$. The coordinate pairing matrix is the rational identity matrix. These are the [twisted-lattice hypotheses](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/Lattices/TwistedLattice.lean#L110-L134).

## The local index and completion

At $p=2$, use the one-by-one matrix $U_\iota=(4)$. It gives
$$
4\Theta_1y=(2,0),\qquad4\Theta_ty=(1,0),
$$
and $v_2(\det U_\iota)=2$. At every other prime use $U_\iota=(1)$. Thus the local exponents are $e_2=2$ and $e_p=0$ for $p\ne2$, with
$$
\delta=\sum_pe_p\log p=2\log2.
$$
The same matrix serves both allowed twists at each embedding, as the [index definition](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/Lattices/TwistedLattice.lean#L156-L164) requires.

Take $\gamma(1)=9$ and $\gamma(t)=3$. Then
$$
\gamma(1)\Theta_1z=\gamma(t)\Theta_tz=(0,1),
$$
which is integral at every finite embedding. Select $t$ at every such embedding.

## The three height witnesses

Write $G(\xi)$ for the Gram determinant of the completed pair and $Z(\xi)=\det(\Theta_\xi^*\Theta_\xi)$. Direct calculation gives
$$
G(1)=\frac1{324},\qquad G(t)=\frac1{144},\qquad
Z(1)=1,\qquad Z(t)=\frac94.
$$
The [factorisation used by the comparison](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/Lattices/TwistedLattice.lean#L491-L503) is therefore
$$
G(1)
=\bigl(\gamma(t)^2G(t)\bigr)\gamma(t)^{-2}\frac{Z(1)}{Z(t)}
=\frac1{16}\cdot\frac19\cdot\frac49.
$$

For a constant positive rational family $q$, choose the common multiplier $H=q^{-1}$. Then $Hq=1$ at every finite embedding, so every finite exponent can be zero. Every complex automorphism fixes $H$, giving the archimedean cost $\log H=-\log q$. This verifies the [height definition](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/Lattices/Heights.lean#L38-L49) for every finite subset of primes. It is the [reciprocal-constant construction](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/Lattices/Heights.lean#L129-L137).

| Factor $q$ | Common multiplier $H$ | Height bound |
|---|---:|---|
| $\gamma(t)^2G(t)=1/16$ | $16$ | $2\delta=4\log2$ |
| $\gamma(t)^{-2}=1/9$ | $9$ | $b_{\mathrm{denom}}=2\log3$ |
| $Z(1)/Z(t)=4/9$ | $9/4$ | $b_{\mathrm{volume}}=2\log3-2\log2$ |

The multipliers multiply to $324$, the reciprocal of $G(1)$.

## Equality in the comparison

The selected vector has squared norm $1/4$, and the completing vector has squared norm $1/81$. Rationality makes these bounds valid at every complex automorphism. Hence
$$
c=-2\log2,\qquad b_{\mathrm{short}}=-4\log3.
$$
The vectors are orthogonal, so adjoining the completing vector attains the Gram-determinant upper bound. Substitution gives
$$
\begin{aligned}
c+2\delta+(b_{\mathrm{short}}+b_{\mathrm{denom}})
+b_{\mathrm{volume}}
&=-2\log2+4\log2-4\log3+2\log3\\
&\quad+2\log3-2\log2\\
&=0.
\end{aligned}
$$
The scalar product formula is
$$
\log(1/324)+2\log2+4\log3=0.
$$
All rational factors are supported at $2$ and $3$; every other prime contributes zero.

## Reproducible calculation

The [exact calculation](../calculations/chebyshev_checks.py) uses rational arithmetic to check the local integralising matrices, completed Gram determinants, volume factors, height multipliers and logarithmic coefficients. The [recorded output](../calculations/chebyshev_checks.output.json) contains all inputs and successful assertions.

This is a finite-dimensional instance of the mathematical hypotheses of the formal comparison. The calculation verifies its rational identities; a new Lean instance was not compiled. The arithmetic construction supplies its own family and estimates.
