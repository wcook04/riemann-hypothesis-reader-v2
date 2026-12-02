# Arithmetic open items

## 1. A new factor of the cofactor at order 2001

The exact cofactor now has the factorisation

$$C_{2001}=8101\cdot491594075114633\cdot C_{**}.$$

Both displayed factors are prime, both are congruent to $1$ modulo $4$, and each occurs to the first power. The remaining integer $C_{**}$ has $2196$ decimal digits and is composite. Its splitting types remain unresolved.

The input for the new search was

$$C_* = C_{2001}/8101,$$

the $2211$-digit integer whose decimal SHA-256 is

`3c131fececb0803f759aa94aeebaad0c58792522832210e6049bd12b3f03cedb`.

The new quotient is in `calculations/C2001_residual_after_split15.txt`; its decimal SHA-256 is

`2a22b7b468b54ab7cffd17507664692c37600fd753d8d2feb57a5bf264b05d54`.

### Exact reconstruction and primality certificate

The calculation reconstructs $A_{2001}$ from the derivation $D=Y\,d/dx$ on $Y^2=1-x^4$. The identity

$$D^2(Yx^k)=Y\{k(k-1)x^{k-2}-(k+2)(k+3)x^{k+2}\}$$

gives a three-term recurrence after applying $D^2$ twice. At order $2001$, exact division verifies $v_2(A_{2001})=1000$ and all $155$ forced inert exponents. Dividing out that product and $8101$ recovers the specified $C_*$ byte for byte.

Put $r=491594075114633$. Its primality certificate uses

$$r-1=2^3\cdot7\cdot83\cdot49613\cdot2131793.$$

Each factor on the right is prime by trial division. With base $3$, exact modular arithmetic gives

$$3^{r-1}\equiv1\pmod r,\qquad
\gcd\bigl(3^{(r-1)/q}-1,r\bigr)=1
\quad(q=2,7,83,49613,2131793).$$

The complete-factorisation Lucas criterion proves that $r$ is prime. To see the criterion directly, let $\ell$ be any prime divisor of $r$. The multiplicative order of $3$ modulo $\ell$ divides $r-1$. The five gcd conditions force the order to contain every prime power in $r-1$, so the order is $r-1$. Hence $r-1\mid\ell-1$, which forces $\ell=r$.

The independent script `calculations/verify_split_factor.py` uses only Python's standard library. It verifies the prime certificate, the identity $C_*=rC_{**}$, the exponent $v_r(C_*)=1$, the quotient hash, and a base-$2$ Fermat witness for the compositeness of $C_{**}$. The full reconstruction is in `calculations/cofactor_certificates.py`. The large Fermat residues are supplied as decimal files, so their recomputation does not rely on an undocumented probable-prime test.

### Search receipt

FLINT $3.6.0$ found $r$ in stage $1$ of an ECM curve with

$$B_1=50000,\quad B_2=5000000,\quad
(\mathrm{seed}_1,\mathrm{seed}_2)=(202612011502,139).$$

The function was called through its documented C interface in the installed shared library. A composite larger than $2^{64}$ served as a positive control and returned the exact factor $1000000007$. Three curves were completed on $C_*$, with first seeds $202612011500$, $202612011501$, and $202612011502$. Ten further curves, first seeds $202612011503$ through $202612011512$, were completed on $C_{**}$ and returned no factor. The second seed was $139$ throughout the cofactor search. Each input digest, bound, seed, return code, elapsed time and factor is recorded in the ECM JSON receipts.

These are $13$ completed curves at the stated bounds. A campaign at parameters conventionally used to search for $40$-digit factors has not been completed. For comparison, the GMP-ECM project's parameter table gives $B_1=3\cdot10^6$, $B_2\simeq5.7\cdot10^9$ and about $2350$ expected curves for a $40$-digit factor with its default polynomial. Those probabilistic estimates do not certify the absence of a factor. [GMP-ECM, README, parameter table and following probability discussion](https://github.com/sethtroisi/gmp-ecm/blob/main/README).

### Two short certificates would settle the remaining question

The question is whether any prime divisor of $C_{**}$ is congruent to $3$ modulo $4$. Full factorisation is sufficient but is not necessary.

* A divisor $D\mid C_{**}$ with $D\equiv3\pmod4$ proves existence. In the prime factorisation of $D$, at least one prime congruent to $3$ modulo $4$ has odd exponent. The divisor $D$ itself may be composite.
* A square root of $-1$ modulo $C_{**}$ proves absence. If $x^2\equiv-1\pmod{C_{**}}$ and $p\mid C_{**}$, then $x$ has order $4$ modulo $p$, so $p\equiv1\pmod4$.

Conversely, if every prime divisor of the odd integer $C_{**}$ is congruent to $1$ modulo $4$, roots of $-1$ exist modulo each prime power and the Chinese remainder theorem combines them. Thus absence of inert prime factors is equivalent to this one modular certificate. No such certificate is supplied here. The checker in `cofactor_certificates.py` accepts either kind of witness and rejects invalid witnesses in its built-in examples.

## 2. The zero derivatives in the $d=9239$ census

The odd derivative of order $3$ is the only zero among the orders through $241$. In fact it is the only zero odd derivative through $1667$. This assertion is independent of the period scale and follows from the class number and a weighted polynomial calculation.

### Universal derivative recurrence

Set $q=z^2$ and write

$$\wp(z)=z^{-2}U(q),\qquad U(q)=\sum_{k\ge0}c_kq^k.$$

From $\wp''=6\wp^2-g_2/2$ one obtains

$$c_0=1,\quad c_1=0,\quad c_2=g_2/20,\quad c_3=g_3/28,$$

and, for $k\ge4$,

$$c_k=\frac{6}{(2k+1)(2k-6)}\sum_{i=1}^{k-1}c_ic_{k-i}.$$

For $t=-2\wp/\wp'$,

$$\frac{t(z)}z=\frac{U(q)}{U(q)-qU'(q)}=\sum_{k\ge0}Q_kq^k.$$

Coefficient comparison gives

$$Q_0=1,\qquad Q_k=c_k+\sum_{i=1}^k(i-1)c_iQ_{k-i}.$$

All these are polynomials over $\mathbb Q$ in $g_2,g_3$. Give $g_2$ weight $2$ and $g_3$ weight $3$. Each $c_k$ and $Q_k$ has weight $k$. Every coefficient is nonnegative. The polynomials $c_2,c_3$ are nonzero, and for $k\ge4$ the summand $c_2c_{k-2}$ proves inductively that $c_k$ is nonzero. Since $Q_k$ contains $c_k$, it too is nonzero for every $k\ge2$. One has $Q_1=0$.

The derivative of order $n=2k+1$ is

$$t^{(n)}(0)=n!Q_k(g_2,g_3).$$

The first values are $1,0,12g_2,540g_3,3024g_2^2,596160g_2g_3$ at orders $1,3,5,7,9,11$. The exact script supplies every polynomial through order $241$ and verifies the defining quotient identity at every coefficient.

### Class number rules out further zeros

Suppose $g_2g_3\ne0$. In a polynomial of weight $k$, any two exponent pairs $(a,b)$ satisfy $2a+3b=k$. Their differences have the form $(3r,-2r)$. Removing a nonzero monomial therefore expresses $Q_k$ as a nonzero polynomial in

$$x=\frac{g_2^3}{g_3^2}=\frac{27j}{j-1728}$$

of degree at most $\lfloor k/6\rfloor$. Clearing powers of $j-1728$ gives a nonzero polynomial in $j$ of the same degree bound. The substitution is a nonconstant fractional linear transformation, so it cannot turn a nonzero polynomial into the zero rational function.

For an elliptic curve with full CM by the order of discriminant $-9239$, the Hilbert class polynomial is irreducible and has degree $h(-9239)=139$. The class number is independently checked by listing all reduced primitive positive definite forms. [Sutherland, *Ring class fields and the CM method*, Corollary 21.2, printed p. 4](https://math.mit.edu/classes/18.783/2023/LectureNotes21.pdf) supplies the degree statement. In particular $j\ne0,1728$.

If $n\le1667$ is odd, then

$$\left\lfloor\frac{n-1}{12}\right\rfloor\le138<139.$$

No nonzero polynomial of that degree can vanish at this $j$. Hence $t^{(n)}(0)\ne0$ for every odd $1\le n\le1667$ other than $n=3$. The same proof applies to any CM discriminant with class number $h>1$, for odd $n<12h+1$.

### Consequences for the percentage

The ten inert primes at most $71$ are

$$19,23,29,31,41,47,59,61,67,71.$$

The derivative of order $3$ produces ten zero cases. Under the usual convention $v_p(0)=+\infty$, these satisfy the finite lower bound strictly. The rounded percentage alone permits different sample definitions:

| Sample | Number of pairs | Equality count that rounds to $96.6\%$ |
| --- | ---: | ---: |
| All odd $n\le241$, all ten primes | $1210$ | $1169$ |
| The same sample with the ten zero cases omitted | $1200$ | $1159$ |
| Only pairs with $p\le n$ | $991$ | $957$ |

The count in each row is uniquely determined by rounding to one decimal place, conditional on that sample definition. These are arithmetic consequences of the reported percentage, not reproduced equality counts. The polynomial file fixes the zero set and supplies the derivatives that a valuation computation must evaluate.

### Remaining data needed for a valuation census

A reproducible census must identify the exact number field, the algebraic invariants $g_2,g_3$, the invariant differential, and the prime ideals used above each rational prime. For a short model $y^2=x^3+Ax+B$ with differential $dx/(2y)$, substitute $g_2=-4A$, $g_3=-4B$ into the supplied polynomials. The convention for aggregating prime-ideal valuations must be recorded: a minimum and a normalised norm valuation are different operations.

Period scaling matters through

$$t_{c\Lambda}^{(n)}(0)=c^{1-n}t_\Lambda^{(n)}(0),\qquad
v_p(t_{c\Lambda}^{(n)}(0))=v_p(t_\Lambda^{(n)}(0))+(1-n)v_p(c).$$

Unit rescalings preserve the entire census. Requiring a minimal invariant differential at a place of good reduction fixes this local ambiguity up to a unit; the supplied text must also identify that convention or establish that its differential differs from it by a unit at the tested primes. The algebraic inputs and aggregation convention for the reported computation are still absent. Therefore the $96.6\%$ valuation claim remains unverified.

## 3. Unit derivatives of the normalised theta function

For an inert prime $p$, put $N=p+1$ and $v_p(\varpi)=1/(p^2-1)$. The pinned factorisation is

$$\theta(\varpi z)=W(z)\exp(c\Xi_1(z)),\qquad
c=\varpi^{p+1}/p,$$

where $W$ is integral, $W(0)=1$, and the exact exponent $\Xi_1$ has support in degrees congruent to $p+1$ modulo $p^2-1$. Its coefficient $\xi$ at degree $N$ is a unit. These statements occur in the definitions and factorisation at `Exponent.lean:191–252`, the vanishing statement at `392–400`, and the unit-coefficient theorem at `566–588`.

For $1\le m<p$, the next possible exponent degree after $N$ is $N+(p^2-1)=pN>mN$. Thus

$$[z^{mN}]\theta(\varpi z)=
\sum_{j=0}^m W_{(m-j)N}\frac{(c\xi)^j}{j!}.$$

Every $j!$ is a unit. Since $2$ splits and $p$ is inert, $p>2$, and

$$v_p(c)=\frac1{p-1}-1<0.$$

The final term is the unique term of least valuation, equal to $mv_p(c)$. Undoing the scaling gives $v_p([z^{mN}]\theta)=-m$. Since $mN<p^2$ and $\lfloor mN/p\rfloor=m$, one has $v_p((mN)!)=m$. Therefore

$$v_p\bigl(\theta^{(m(p+1))}(0)\bigr)=0\qquad(1\le m<p).$$

The mathematics is settled by this coefficient proof. A compiled theorem assembling the inputs remains missing. `calculations/lean/UnitDerivativeTargets.lean` supplies complete formal goal definitions and the reduction from the family goal to its first member. It supplies no proof of the coefficient assembly and asserts no new theta-unit theorem. The remaining formal operations are coefficient extraction from the exponential, the strict ultrametric comparison, and the factorial valuation. The file is explicitly marked uncompiled.

## 4. Even Frobenius powers and localisation

The general characteristic-$p$ generator criterion already allows the identity with sign $1$. For even $h$ and an inert $p$, its quadratic-generator condition is $(-1)^h=1$. Applied to $\mathcal O_E/(p)$, it yields

$$y^{p^h}-g_{p^h}(y)\in p\mathcal O_E.$$

The existing odd theorem uses conjugation with sign $-1$. `calculations/lean/EvenFrobenius.lean` gives a complete proposed proof of the even counterpart with the same quotient construction and pinned names.

Localisation requires an algebraic step that can be isolated once. Suppose $x u=a$, $u$ is a unit, and $F$ is a ring endomorphism. Then

$$
(x^q-F(x))u^qF(u)
=(a^q-F(a))F(u)-F(a)(u^q-F(u)).
$$

If both parentheses on the right are divisible by $p$, so is the left. The factor $u^qF(u)$ is a unit and can be cancelled. `calculations/lean/LocalisedFrobenius.lean` supplies this lemma and a localisation corollary in full. The conclusion is divisibility in the localisation, which retains the required integrality condition.

For the paper, $R_p=\mathbb Z_{(p)}[\zeta,\sqrt{-d}]$ is the localisation of $\mathcal O_E$ at rational denominators prime to $p$. Indeed $\mathcal O_E=\mathbb Z[\zeta,(1+\sqrt{-d})/2]$ and $2$ is a unit there. The automorphism preserves those denominators, so the corollary applies. One can form the common witness $(\alpha^{p^h}-F_p^h\alpha)/p$ in $R_p$ before taking any embedding.

The two proposed proof files have not been elaborated: the available workspace has neither `lean` nor `lake`. The mathematical assembly is complete; acceptance of these specific proof scripts remains a compilation task against `leanprover/lean4:v4.35.0` and the supplied dependency revision. No proposed name has been added to the catalogue of existing formal declarations.

## Reproduction

Run the commands beside the scripts from `calculations/`. The reconstruction uses python-flint; the universal-polynomial calculation and independent split-factor verifier use Python's standard library. The ECM wrapper locates the installed FLINT shared library and records its exact SHA-256. The ECM output files identify the inputs separately before and after removal of the new factor. `calculations/lean/compile.status.json` records the unavailable compiler and the status of each proposed source file.
