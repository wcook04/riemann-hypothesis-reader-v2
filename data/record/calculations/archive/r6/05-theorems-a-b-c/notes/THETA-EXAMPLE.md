# The level-13 cubic source over Q(i)

## Result and scope

The requested example cannot be an instance of the pinned theta construction. The incompatibility occurs before either theta lift is defined: its splitting character cannot exist over $E=\mathbb Q(i)$. There is also a separate root-of-unity hypothesis excluding this field. This is an obstruction to the stated convention, not a nonexistence theorem for classical theta correspondence over $\mathbb Q(i)$.

The source torus, its level, cubic character, quotient masses and a finite Fourier calculation are explicit. A compatible classical splitting character can also be constructed explicitly after allowing ramification at $2$. Those data do not determine the Hermitian spaces, Schwartz functions or global theta operators. Neither nonvanishing of two specified global lifts nor a value of the chain determinant ratio has been established. The exact output deliberately records those quantities as unavailable.

## 1. A principal-unit obstruction in the pinned convention

The definition of the splitting character in `Lib/Weil/Construction/WeilData.lean`, lines 54–69, prescribes

$$
\upsilon(x)=\prod_{\tau\in\Phi}\frac{x_\tau}{|x_\tau|}
\quad\text{whenever the finite part of }x\text{ is a unit.}
$$

The character is a Hecke character, so it is trivial on principal ideles; see `Lib/ClassField/HeckeCharacter/Basic.lean`, lines 68–70. For $E=\mathbb Q(i)$, apply both requirements to the principal idele $i$. Its finite components are units. With the usual CM type the displayed rule gives $i$, whereas principal triviality gives $1$. With the other CM type it gives $-i$, again a contradiction.

A cubic finite-order character cannot fix this discrepancy. Its restriction to a group of order four is trivial, since its image would have order dividing both three and four. In particular, the level-13 cubic character below is trivial on $\mu_4$.

Two additional checks make the scope clear:

* The pinned Weil data require a primitive $5040$th root of unity. The only roots of unity in $\mathbb Q(i)$ are $\mu_4$, so this requirement fails independently.
* The same definition requires an integral element $c_0$ with $c_0+\bar c_0=1$. Every Gaussian integer has trace in $2\mathbb Z$, so this requirement also fails over $\mathbb Q(i)$.

These are elementary incompatibilities of the actual hypotheses. They do not depend on a numerical approximation or on a possible vanishing of an $L$-value.

## 2. An explicit classical repair at the dyadic prime

Classical unitary theta correspondence uses splitting characters with a prescribed restriction to the ground-field ideles; it permits finite ramification. For odd dimension over $\mathbb Q(i)/\mathbb Q$, the restriction is the quadratic character $\eta_{-4}$. This convention is stated in Yamana, *The Siegel–Weil formula for unitary groups*, p. 236. See also the character choices in Gan–Qiu–Takeda, §2.8, pp. 12–13. The construction below gives such a character and checks its restriction directly.

Put $\lambda=1+i$. The unit group of $\mathbb Z[i]/(\lambda^3)$ has four elements. The four units $1,i,-1,-i$ have distinct images, so they give all its units. Because $\mathbb Z[i]$ is a principal ideal domain, every integral ideal coprime to $\lambda$ has a unique generator $\alpha$ satisfying

$$\alpha\equiv1\pmod{\lambda^3}.$$

This choice is multiplicative: the product of two such generators is the unique such generator of the product ideal. Define its ideal character by

$$\mathfrak a=(\alpha)\longmapsto\frac{|\alpha|}{\alpha}.$$

Equivalently, the local components of a unitary idele character $\chi$ are as follows.

* At infinity, $\chi_\infty(z)=z/|z|$.
* For an odd prime ideal $\mathfrak p$, choose its unique primary generator $\pi_{\mathfrak p}\equiv1\pmod{\lambda^3}$. The local character is unramified and has value $|\pi_{\mathfrak p}|/\pi_{\mathfrak p}$ at that uniformiser.
* At $\lambda$, write a unit modulo $\lambda^3$ as $i^j$, and put $\chi_\lambda(u)=i^{-j}$. Set

$$\chi_\lambda(\lambda)=e^{-\pi i/4}.$$

The finite components are trivial on almost all local units, so their product with the infinite component is defined on the ideles. To check principal triviality, factor a nonzero Gaussian rational as

$$\alpha=u\lambda^k\prod_{\mathfrak p\nmid2}\pi_{\mathfrak p}^{n_{\mathfrak p}},\qquad u\in\mu_4.$$

At $\lambda$, each primary odd generator has character value $1$. The finite character is therefore

$$u^{-1}e^{-k\pi i/4}\prod_{\mathfrak p\nmid2}
  \left(\frac{|\pi_{\mathfrak p}|}{\pi_{\mathfrak p}}\right)^{n_{\mathfrak p}},$$

which is the inverse of $\alpha/|\alpha|$. Thus $\chi$ is trivial on every principal idele. It also satisfies $\chi(\bar x)=\chi(x)^{-1}$: conjugation preserves the primary congruence at odd primes, and $\bar\lambda=-i\lambda$ gives the same identity at $\lambda$.

The finite conductor is exactly $\lambda^3$. It is at most this ideal by construction. It cannot divide $\lambda^2$, since $-1\equiv1\pmod{\lambda^2}$ but $\chi_\lambda(-1)=-1$.

For completeness, restriction to the ground field can be checked place by place.

| Place of $\mathbb Q$ | Restriction of $\chi$ | Value of $\eta_{-4}$ |
|---|---|---|
| Infinity | $x\mapsto\operatorname{sgn}(x)$ | $\operatorname{sgn}(x)$ |
| Odd split prime $p\equiv1\pmod4$ | Unramified, value $1$ at $p$ | $1$ at $p$ |
| Odd inert prime $p\equiv3\pmod4$ | Unramified, value $-1$ at $p$, since $-p$ is primary | $-1$ at $p$ |
| $2$ | Value $1$ at $2=-i\lambda^2$, and $(-1)^{(u-1)/2}$ on odd $u$ | The same values |

Consequently $\chi|_{\mathbb A_\mathbb Q^\times}=\eta_{-4}$. Powers $\chi^d$ give the parity restriction required for spaces of dimension $d$. This checks the central-character condition for a proposed classical construction. The polynomial Fock weights and the local Schwartz vectors for particular lifts still have to be selected and checked.

## 3. The source torus and the cubic character

Let $T=\mathrm U(1)$ for $\mathbb Q(i)/\mathbb Q$. Let $K_0$ be its full finite integral stabiliser and let $J$ be the kernel of reduction at $13$, with the same full integral subgroup elsewhere. Since

$$13=(3+2i)(3-2i),$$

the split reduction identifies $K_0/J$ with $\mathbb F_{13}^{\times}$. At the prime $(3+2i)$, one has $i\equiv5\pmod{13}$, so the global units have image $\{1,5,8,12\}$.

Class number one gives $T(\mathbb A_f)=T(\mathbb Q)K_0$. Indeed, a norm-one idele has an ideal with conjugate exponents of opposite signs; a generator for one half of that ideal, divided by its conjugate, removes all valuations. Also $T(\mathbb Q)\cap K_0=\mu_4$. It follows that

$$T(\mathbb Q)\backslash T(\mathbb A_f)/J
  \simeq\mathbb F_{13}^{\times}/\mu_4\simeq\mathbb Z/3\mathbb Z.$$

The classes and the character are

| Representative | Residue class | $\xi$ |
|---|---|---|
| $1$ | $\{1,5,8,12\}$ | $1$ |
| $2$ | $\{2,3,10,11\}$ | $\zeta_3$ |
| $4$ | $\{4,6,7,9\}$ | $\zeta_3^2$ |

The label $2$ here denotes a norm-one finite idele with local split components $(2,2^{-1})$ at $13$. The rational scalar $2$ itself is not a point of $T(\mathbb Q)$.

The character has zero trace over $K_0/J$ and is nontrivial on the tame residue group. The same is true of $\xi^2$, while $\xi^3=1$. Thus it is an illustrative two-fold tame twist; it is not an admissible twist for the pinned large chain, which requires $m\ge10000$ and nontrivial powers throughout the indicated range. See `New/Reduction/Data/Magnitudes.lean`, lines 435–436, for that lower bound.

The one-sided conductor factor in the chain notation is $q_\xi=13$. The base-changed Hecke character $x\mapsto\xi(x/\bar x)$ is ramified at both primes above $13$, each to exponent one, and consequently has full conductor norm $169$.

## 4. Measures and exact source norms

Fix $\operatorname{vol}(K_0)=1$, $\operatorname{vol}(T(\mathbb R))=1$, and counting measure on $T(\mathbb Q)$. The quotient volume at full level is $1/|\mu_4|=1/4$. Since $[K_0:J]=12$ and no nontrivial fourth root of unity lies in $J$, each of the three principal-level classes has mass $1/12$.

For the three character vectors $1,\xi,\xi^2$, the Gram matrix is therefore

$$\operatorname{Gram}_{\mathrm{Haar}}=\frac14 I_3.$$

If one instead uses the unweighted sum over the three classes, it is $3I_3$. Multiplying the integral by $[K_0:J]=12$ effects that conversion. Multiplying the output of a theta operator by $12$ would multiply its squared norm by $144$, so these two changes cannot be interchanged.

Gan–Qiu–Takeda use self-dual additive measures and Tamagawa group measures, together with their stated compact-group conventions, in §2.5, p. 11. A comparison with the fixed stabiliser-volume convention above must retain the corresponding measure factors; none has been silently set equal to one.

## 5. A finite Fourier calculation and its exact limit of relevance

Define

$$G(\xi)=\sum_{a\in\mathbb F_{13}^{\times}}\xi(a)e^{2\pi ia/13}.$$

The accompanying script checks the product coefficients in $\mathbb Z[\zeta_3]$ exactly. In $G(\xi)\overline{G(\xi)}$, the coefficient of $e^{2\pi it/13}$ is $12$ for $t=0$ and $-1$ for each $t\ne0$. Hence

$$|G(\xi)|^2=12-\sum_{t=1}^{12}e^{2\pi it/13}=13.$$

The normalised phase is approximately

$$\frac{G(\xi)}{\sqrt{13}}
 =0.25262040749347425+0.9675654653395971i.$$

For the unitary Fourier transform with positive exponential, extended by $\xi(0)=0$,

$$\mathcal F\xi=\frac{G(\xi)}{\sqrt{13}}\,\bar\xi,
\qquad \mathcal F^2\xi(a)=\xi(-a)=\xi(a).$$

These are two nonzero finite Fourier transforms. They do not evaluate two global theta lifts: the local factor omits all other places, the real oscillator representation, the lattice sum, the quotient integrals and the matching of splittings. In particular it does not evaluate $Z(1)/Z(\xi)$, $s(\xi)$ or the seesaw scalar.

## 6. What a complete global evaluation must specify

| Item | Established here | Required for the global chain |
|---|---|---|
| Field and source level | $\mathbb Q(i)$, principal level $13$ | Keep these choices or state any change |
| Source characters | $1,\xi,\xi^2$, with exact conductor and norm | Choose the source subspace for the determinant |
| Splitting characters | Explicit dyadically ramified $\chi$ with the required ground-field restriction | Assign the correct powers to every dual pair and verify compatibility in the seesaw |
| Hermitian and skew-Hermitian spaces | Not selected | Matrices, signatures, local invariants, embeddings and polarisations |
| Additive character | Not selected for a global computation | A character of $\mathbb A_\mathbb Q/\mathbb Q$ and its trace pullback, with self-dual local measures |
| Schwartz functions | Only a finite residue character is evaluated | Every local function, including the dyadic factor and the real polynomial Gaussian |
| Group measures | Source convention fixed | Target quotient volumes and every level index |
| Nonvanishing | Source and finite Fourier transforms are nonzero | Both specified global lifts, including local archimedean occurrence and the relevant global criterion |
| Determinants and exchange scalar | Unavailable | Actual matrices, positive Gram determinants, matched one-lift ratios and the scalar in the same conventions |
| Numerical certification | Exact elementary arithmetic only | Truncation and rounding bounds for every infinite sum or integral used |

Kudla's basic seesaw identity is §1, Definition 1.3 and equation (1.14), p. 249, with a discussion of the cusp-form restriction on p. 250. It exchanges integrals using matched kernels; it does not by itself establish that a chosen coordinate is nonzero.

Rallis, *Injectivity properties of liftings associated to Weil representations*, Proposition 1.1, pp. 149–150, treats the symplectic–orthogonal setting under $m>2(k+k')+2$ and a cuspidality hypothesis. Its Theorem 1.6, p. 156, is a statement for an anisotropic quadratic form of dimension $m>6$ and a lift to $\mathrm{Sp}_1$. Neither is an immediate unitary rank-one nonvanishing theorem.

Gan–Qiu–Takeda, Theorems 1.3–1.4, pp. 6–7 of arXiv:1207.4709v3, require the stated range $n+\epsilon_0<m\le2(n+\epsilon_0)$, lower-lift vanishing and, for their nonvanishing converse, the listed additional cases or a possible change at real places. A rank-one to rank-one pair has $m=n=1$ and lies outside that strict range. For the comparison lifts of ranks $r$ and $6r$ in Theorem C, the same theorem also does not apply. Yamana's Theorem 2, p. 237, supplies the unitary Siegel–Weil identity in its convergent range; matching this with the precise formal comparison operator still requires the measures, Schwartz data and level factors above.

## Reproduction and source links

From the return root, run `python3 calculations/level13_checks.py`. The exact command and complete output are in the adjacent `.command.txt` and `.out.json` files. The calculation uses only the Python standard library. Its finite group and Gaussian-integer checks are exact; the displayed complex phase is explicitly marked approximate.

Primary sources used for this note:

* Kudla (1984), [author scan](https://wiki.epfl.ch/waldspurger/documents/1984%20kudla.pdf), pp. 249–250. Page text was checked through the searchable primary scan; direct download failed during this session.
* Rallis (1984), [Numdam scan](https://www.numdam.org/item/CM_1984__52_2_139_0.pdf), Proposition 1.1, pp. 149–150; Theorem 1.6, p. 156. The proposition pages were inspected as rendered pages.
* Gan–Qiu–Takeda, [arXiv version 3](https://arxiv.org/pdf/1207.4709v3), Theorems 1.3–1.4, pp. 6–7; §2.5, p. 11; §11.4, p. 53. Page locators refer to this version.
* Yamana (2013), [publisher PDF](https://msp.org/pjm/2013/264-1/pjm-v264-n1-p11-s.pdf), splitting convention p. 236 and Theorem 2, p. 237.

Research copies of source articles are not part of the return.
