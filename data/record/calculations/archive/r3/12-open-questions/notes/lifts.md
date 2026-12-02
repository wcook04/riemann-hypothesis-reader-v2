# Lifts, local conditions and determinant costs: OQ37–OQ51

## Evidence and verification

All source locators below refer to the pinned revision `72fead102f663d5c7a407964a13dc0cf9d977207`, under `src/proof/grh/src/` in the supplied packet. The original paper is Rubinstein v1.5.7, `paper/rh-outline.tex`; the augmented edition was also checked. The current annotation catalogue and the supplied prior-reader evidence distinguish upstream declarations from reader witnesses.

The calculations in `calculations/lifts_calculations.py` were executed with Python 3, using only the standard library. Its adjacent output contains exact integers and fractions for the algebraic calculation. Floating point is used only to display logarithmic examples. The exact command is in `calculations/lifts_calculations.command.txt`. No new Lean compilation was performed: the environment has neither `lean` nor `lake`. Suggested formal statements in `proposals/lifts-formal-statements.md` are explicitly uncompiled proposals.

The strongest new calculation is the explanation of the extra two powers of $7$ in each class-degree determinant block. It identifies the constant-class Fourier mode and gives the complete reduced matrix, rather than inferring the answer from the table.

## OQ37: both seesaw routes end on the definite space

The statement after (11.3), original TeX 1115, confuses the initial space with the codomain. The Poincaré series starts on the indefinite space $Y_0$. Applying the lower chain takes it to the definite space $Y_m$. The upper route takes the source form through $X_0,\ldots,X_m$ and then restricts to $Y_m$. Thus the equality compares two forms on the same definite space.

This is visible directly in the types. `New.Data.restrictToFormY`, `New/UpperBound/Seesaw/SeesawIdentity.lean:67–69`, has codomain forms on $Y_m$; the comparison lemma at 75–80 identifies this with the lower chain. The algebraic restriction is `New.Data.restrictToY`, `New/UpperBound/Objects/Columns.lean:779–784`, and the full upper composite is defined at 992–994. Their codomains are algebraic forms on $Y_m$.

Proposed replacement at line 1115:

> Although $\mathcal P\varphi$ starts on the indefinite space $Y_0$, both sides of (11.3) are forms on the definite space $Y_m$. The upper route expresses this form through finite class sums on $X_0,\ldots,X_m$ followed by restriction.

The current question `seesaw-common-definite-endpoint` already supplies the reader explanation. The remaining work is an anchor operation: add `passage:seesaw-definite-endpoint` at the paragraph and move or connect the explanation there. The current return parks this request on `passage:seesaw-comparison`, an existing anchor.

## OQ38: the first derivative index and the output degree

Write the local formal Taylor kernel as

$$t(z+w)=\sum_{r\ge0}\tau_r\frac{(z+w)^r}{r!}.$$

In the Fischer pairing the source monomial $w^{2i}$ acts as $\partial_w^{2i}$ followed by evaluation at $w=0$. Consequently

$$\left.\partial_w^{2i}t(z+w)\right|_{w=0}
=t^{(2i)}(z)
=\sum_{n\ge0}\tau_{n+2i}\frac{z^n}{n!}.$$

The factorial cancellation is

$$\frac{(2i)!}{(n+2i)!}\binom{n+2i}{2i}=\frac1{n!}.$$

The $2i$ powers of the source variable have been contracted. The remaining powers belong to the output variable $z$, so its degree is $n$. Selecting $n\in\{25,27,29\}$, evaluating at the map class $c-b$ and inserting the stabiliser weight $1/2$ gives (A.20), original TeX 1430–1433.

This is a coefficient identity and does not require integrating the meromorphic function $t$ over the whole Gaussian plane. It can be applied to each finite Taylor truncation. The Fock normalisation is supported by `New.Fock.fockInner_polyVector_monomial`, `Lib/Weil/Fock/PolynomialVectors.lean:186–198`: distinct monomials are orthogonal and a monomial of degree $s$ has squared norm $s!$. The calculation script verifies all nine requested pairs $2i\in\{0,2,4\}$ and $n\in\{25,27,29\}$ as exact rational identities.

## OQ39: why the guaranteed $7$-adic increment is $27$ and the actual increment is $33$

### Recover the derivatives from the specified curve

Put $F=\mathbb Q(\alpha)$ with $\alpha^3=\alpha+1$ and take the coefficients $A,B$ from original TeX 1386. With $t=-x/y$, $s=-1/y$ and invariant differential $dz=dx/(2y)$, direct differentiation of $y^2=x^3+Ax+B$ gives

$$t'=1-2Ats-3Bs^2,\qquad s'=3t^2+As^2,$$

with $t(0)=s(0)=0$. Indeed, $x'=2y$ and $y'=3x^2+A$, so $t'=(x^3-Ax-2B)/y^2=1-2Ats-3Bs^2$ and $s'=(3x^2+A)/y^2=3t^2+As^2$. Exponential Taylor coefficients are then obtained by integer Leibniz recurrences. The script reproduces the printed $\tau_5$ before proceeding to orders $25$ and $27$.

Let $a=\tau_{25}$, $b=\tau_{27}$, $f_a=25!$, $f_b=27!$. The exact arithmetic gives

$$a/7^3\equiv\alpha^2+4\pmod7,\qquad b\equiv0\pmod{7^4},$$

and

$$v_7(f_a)=v_7(f_b)=3.$$

The three coefficients of $b$ in the integral basis $1,\alpha,\alpha^2$ have valuations $4,4,5$. The discriminant of the cubic is $-23$, so reduction at $7$ is unramified and this integral-basis calculation is appropriate for these congruences.

The entrywise guarantee used in the table is $v_7(\tau_n)\ge\lfloor7n/48\rfloor=3$ for both selected orders. Each term of $\Pi$ therefore has entry valuation at least $2\cdot3-3=3$. A three-by-three determinant built only from this information has valuation at least $9$. There are three first-degree blocks, giving the guaranteed increment $3\cdot9=27$.

### The reduced matrix has one missing mode

Over $\mathbb F_{49}=\mathbb F_7[\delta]/(\delta^2-6)$ the roots of the cubic are

$$5,\qquad1+4\delta,\qquad1-4\delta.$$

At these roots $a/7^3$ takes the values

$$1,\qquad3+\delta,\qquad3-\delta.$$

Complex conjugation reverses the class, hence every $M_n$ is Hermitian. Therefore $M_n^*M_n=M_n^2$. The term from $b$ disappears after dividing $\Pi$ by $7^3$ and reducing modulo $7$. Squaring the circulant with first column half the above values and dividing by $25!/7^3\equiv3$ yields

$$\frac{\Pi}{7^3}\equiv
\begin{pmatrix}
0&-2\delta&2\delta\\
2\delta&0&-2\delta\\
-2\delta&2\delta&0
\end{pmatrix}\pmod7.$$

Interchanging the two nonreal class labels transposes this matrix. The row sums are zero, and a principal two-by-two minor equals $4\delta^2=3$ modulo $7$. Its rank is therefore $2$, and its kernel is the constant-class line. The entrywise estimate has retained the common factor $7^3$ but forgotten this cancellation.

### The constant mode contributes two further powers

Let $T_a=\operatorname{Tr}_{F/\mathbb Q}(a)$ and $T_b=\operatorname{Tr}_{F/\mathbb Q}(b)$. On the constant-class line the eigenvalue of $\Pi$ is

$$\lambda_0=\frac{T_a^2}{4f_a}+\frac{T_b^2}{4f_b}.$$

The script finds

$$v_7(T_a)=v_7(T_b)=4,\qquad
T_a/7^4\equiv6,\quad T_b/7^4\equiv3,$$

and $f_a/7^3\equiv3$, $f_b/7^3\equiv6$. Thus

$$\lambda_0/7^5\equiv\frac{6^2}{4\cdot3}+\frac{3^2}{4\cdot6}\equiv6\pmod7.$$

The constant mode has valuation $5$. The reduced matrix is invertible on the augmentation plane, whose two-dimensional determinant has valuation $6$. Hence

$$v_7(\det\Pi)=5+6=11.$$

The common entry factor accounts for $3+3+3=9$; the constant mode raises its own contribution from $3$ to $5$. The two extra powers occur in the determinant, not in every entry. With three first-degree blocks the actual increment is $3\cdot11=33$.

### Exact determinant computation independent of the reduced matrix

An exact rational calculation checks the mode analysis without numerical eigenvalues. Define

$$U=\frac{3\operatorname{Tr}(a^2)-T_a^2}{8},\quad
V=\frac{3\operatorname{Tr}(b^2)-T_b^2}{8},\quad
W=\frac{3\operatorname{Tr}(ab)-T_aT_b}{4}.$$

These are the product of the two nonconstant eigenvalues for $M_{25}$, the corresponding product for $M_{27}$, and their mixed symmetric expression. The determinant on that plane is

$$Q=\frac{U^2}{f_a^2}+\frac{V^2}{f_b^2}+\frac{W^2-2UV}{f_af_b},\qquad\det\Pi=\lambda_0Q.$$

The exact output gives

$$v_7(Q)=6,\quad Q/7^6\equiv2,\quad\det\Pi/7^{11}\equiv5\pmod7,$$

and independently reproduces

$$\bigl(v_5,v_7,v_{11},v_{17},v_{19}\bigr)(\det\Pi)=(12,11,6,3,3).$$

The calculation establishes the additional-lift increments. It does not re-compute the nine-dimensional initial determinant $H_1$ or re-prove the general CM derivative divisibility theorem. References: original TeX 1386–1394 and 1426–1465, especially (A.22) and (A.23).

## OQ40: a complete small Gaussian exchange, with its automorphic scope stated

The admissible formal data satisfy $m\ge10000$, as proved by `New.Data.ten_thousand_le_m`, `New/Reduction/Data/Magnitudes.lean:436`. They also have $m=2\varrho+2$. A theorem with $m=1$ cannot be obtained by specialising those data. A small model can still explain the two algebraic operations.

Take $E=\mathbb Q(i)$, $V=E^2$ with standard positive Hermitian form, $\varpi=2+i$ and

$$e=(0,\bar\varpi)=(0,2-i),\qquad\langle e,e\rangle=5.$$

Then $e^\perp=E(1,0)$, and the unitary subgroup fixing $e$ is $h\mapsto\operatorname{diag}(h,1)$. These are the smallest positive ranks for a proper codimension-one restriction.

Let $d\mu(z)=\pi^{-1}e^{-|z|^2}dA(z)$ and $P(z,w)=zw^2+3z^3$. Consider the absolutely convergent integral

$$I=\int_{\mathbb C}\int_{\mathbb C}
P(z,w)e^{\bar\varpi\bar w}\bar z\,d\mu(w)\,d\mu(z).$$

Integrating in $w$ first uses the Gaussian reproducing formula:

$$\int P(z,w)e^{\bar\varpi\bar w}\,d\mu(w)
=P(z,\bar\varpi)=(3-4i)z+3z^3.$$

The remaining pairing with $z$ selects the degree-one branch, so $I=3-4i$. Integrating in $z$ first selects $w^2$ from $P$, and the remaining reproducing integral gives $\bar\varpi^2=3-4i$. The change of order agrees term by term. The restriction to the slice through the chosen vector introduces the factor $\bar\varpi^2$; dividing by this character value normalises the degree-one branch to $z$. Its squared norm factor is $|\bar\varpi^{-2}|^2=5^{-2}$.

For a homogeneous polynomial of total degree $q$, its branch of degree $r$ on $e^\perp$ has complementary degree $q-r$, and scaling the last coordinate by $\bar\varpi$ gives $\bar\varpi^{q-r}$. This explains the exponent as a difference of total weights. The formal statement of this character law is `New.Data.IsBranchingMap.mul_weylRep`, `New/UpperBound/Objects/Columns.lean:678–687`; the actual restriction inserts the inverse product of these character values at 779–784.

The global automorphic seesaw requires a common theta kernel, compatible Schwartz data, Haar measures and convergence or regularisation. Under absolute convergence its pairing identity comes from changing the order in the common double integral. Primary references checked were Gan, Qiu and Takeda, *The regularized Siegel–Weil formula (the second term identity) and the Rallis inner product formula*, [arXiv:1207.4709v3](https://arxiv.org/pdf/1207.4709v3), §1.3, equation (1.1), and Ichino, *Theta lifting and Langlands functoriality*, [ICM 2022 chapter](https://ems.press/content/book-chapter-files/33182?nt=1), §2.3, p. 1875. These references establish the general exchange mechanism. The packet's specific normalisations require its further data.

The example above is a fully calculated Gaussian and branching analogue. An explicit global $m=1$ Poincaré/Schwartz example with all the packet's measures and local factors remains unprovided, and the admissible formal parameter set excludes that specialisation. That is the retained mathematical scope gap for this item.

## OQ41: ramification and integrality after the operator at $N$

For each prime $w\mid\pi_N$, let $Z_w$ denote the central action of its chosen scaling generator. It satisfies $Z_w^{N-1}=1$. The formal ramified source space is

$$S_{\mathrm{ram}}=\bigcap_{w\mid\pi_N}
\ker\left(\sum_{i=0}^{N-2}Z_w^i\right).$$

The sums are unnormalised means; division by $N-1$ over $\mathbb C$ leaves the kernel unchanged. The commuting finite-order actions are semisimple, and this space is also

$$S_{\mathrm{ram}}=\operatorname{im}\prod_{w\mid\pi_N}(1-Z_w).$$

These are `New.Data.ramifiedSourceForms` and `New.Data.ramifiedSourceForms_eq_range`, `New/UpperBound/Size/ShortColumns.lean:735–761`. The dimension estimate at 944–945 is

$$\dim S_{\mathrm{ram}}\ge\left(1-\frac f{N-1}\right)\dim S_{\mathrm{full}}.$$

At a selected local place the mean-zero property gives a presentation $\varphi=\psi-\rho(x)\psi$ with a unit scalar $x$ supported at that place; see `New.Data.mem_ramified_of_mem_ramifiedSourceForms`, `New/UpperBound/Divisibility/SetupAtLevel.lean:245–274`.

The integral module $\mathcal A'$ is a separate preimage condition:

$$\mathcal A'=(U_N^{m/2})^{-1}\mathcal A^L.$$

Here $\mathcal A^L$ is the integral source module at the shifted lattice. This is `New.Data.upIntegralForms`, `SetupAtLevel.lean:321–327`, and the definition is independent of the twist. A complex linear mean-zero condition alone does not ensure membership in an integral lattice. The local valuation theorem requires both hypotheses: `New.Data.gaugeLe_compositeLift_at_N`, `ValuationAtLevel.lean:516–519`, assumes ramification and membership in $\mathcal A'$, and bounds the lifted coordinates by $N^{2mfb}$.

## OQ42: reader witnesses need their own source provenance

The three-block determinant identity is elementary and correctly isolated in the existing note:

$$\det\bigl(X^*\operatorname{diag}(P^k,P^k,P^k)X\bigr)
=\det(X^*X)(\det P)^{3k}.$$

It follows from multiplicativity of the determinant, the determinant of a block diagonal matrix, and $\det(P^k)=(\det P)^k$. The source-to-Gram calculation supplying $X$ and $P=\Pi$ is an additional mathematical step.

The current packet retains metadata for `RHOutline.chainGramDet`, `OutlineExamples.lean:130–134`, with source hash `c5f52199450b9563be177e6e74861da453e2af4a0a311a3d51e5fe99ca374cea` and prior check report hash `dd763f0cdbfdfea37c7cd4b4b2955ee558ad755eb43a98845e4e6c27e3e22a24`. The receipt records the expected foundational axioms and labels the check as prior. The source bytes of that file are absent from this packet, and the declaration is absent from the pinned upstream declaration catalogue. The current deferred build log is not a new successful check.

The reader can support this witness by introducing a separate reader-source catalogue that records repository/revision, source bytes and hash, declaration range, import environment, checked statement and the prior or fresh status of its receipt. A proposed entry is provided in `proposals/lifts-reader-witness.json`; it is pending retrieval of the source. Adding an upstream link for the absent declaration would conceal this distinction. No such link is emitted in the return.

## OQ43–OQ44: title and mathematical anchors

The display at `eq:secondmoment` concerns the scaled Poincaré map $P$; the good-form projection $e_0$ does not appear in it. Its title should be **The second moment of the scaled Poincaré map**. The exact formal second-moment statement is `New.Data.sum_hilbertSchmidtNorm_scaledPoincare_sq_le`, `New/Spanning/SecondMoment/SpanningTheorem.lean:270–274`. The projected almost-isometry is a different statement at 257–259. The existing note already explains this distinction and is retained.

Add the following original-paper anchors, whose texts were checked:

| Proposed anchor | Original TeX | Content |
|---|---:|---|
| `def:covolume` | 971 | Uniform conjugate Gram-determinant bound and comparison with the rational determinant |
| `def:index` | 972 | Place-dependent integral change of family, uniform in admissible twists |
| `thm:C` | 982–985 | $D(h-3fa(\log b)^4)\le c+2\delta$ for a sufficiently large independent family |

The index definition includes the two quantifiers that applications need: the matrix may depend on the embedding, and it works for every twist of conductor prime to the local prime. The factor $2\delta$ comes from the two determinant factors in a Gram change $H\mapsto U^*HU$. The existing `step:14` and `passage:lower-bound` can carry the annotation until the new marks are registered. The proposed IDs are coordinated with the Theorem C comparison work on OQ35.

## OQ45: the upper window for $\log N$

Let $R$ be the main second moment divided by the identity second moment, $d_B$ the number of Bessel coordinates, $\deg_B$ the Bessel degree and $|\bar U|$ the reduced unipotent order. The exact identity is

$$R=\frac{d_B(N^k-1)^f\operatorname{mass}(E,k)}
{\deg_B\operatorname{mass}(E,r)|\bar U|}.$$

This is `New.Data.mainSecondMoment_div_identitySecondMoment_eq`, `New/Spanning/Unfolding/FillingAdmissible.lean:604–607`. Put $L=\log b$ and write the allowed prime window as $\log N=\lambda+\eta$, with $0\le\eta\le\sqrt L$. The contribution of its level factor is

$$f\log(N^k-1)=fk\lambda+fk\eta+f\log(1-N^{-k}).$$

The last term lies between $-2f/N$ and $0$, using the source estimate at 653–656. Thus the level-window perturbation is bounded in absolute value by $fk\sqrt L+2f/N$. The proof reserves this amount explicitly in the remainder estimate at 671–675. After the degree and mass formulae cancel their factorials, the result at 628–632 is

$$\left|\log R-\left[fk\left(\log M-\frac{15}{2}L\right)
+\log\bigl(d_B((k-1)!)^f\bigr)\right]\right|\le\frac14fkL.$$

The resulting usable range, at 692–694, is

$$b^{11kf}\le R\le(M/b^6)^{kf}.$$

The allowed upper-window multiplicative variation can be as large as $\exp(fk\sqrt L)$; it is not a relative error of order $b^{-4}$. The window maintains the broad moment-ratio admissibility inequalities. Separate unfolding bounds then establish the small relative second-moment error used in Theorem B. This distinction avoids attributing the wrong quantitative role to the prime-window choice.

## OQ46: the prime-$N$ colength per source dimension

Write $D_X=\dim_{\mathbb C}S_{\mathrm{full}}$. The exact local statement supplies an integer $e$ such that

$$e\le mfbD_X,\qquad
\operatorname{ColengthDvd}(\mathcal A,\mathcal A',N^e).$$

For every finite integral source family, there is a square integral matrix carrying it into $\mathcal A'$ whose determinant divides $N^e$. Its valuation is therefore at most $e$. The logarithmic index contribution is at most $mfbD_X\log N$, or $mfb\log N$ per source dimension.

The proof constructs $e=\ell(\varrho+2)$, where $\ell$ is the sum of the degrees in the final coordinate. The two inequalities

$$k\ell\le D_Xfa,\qquad (\varrho+2)a\le mbk$$

give $e\le mfbD_X$ after multiplication and division by $k>0$. This is `New.Data.exists_colengthDvd_upIntegralForms_pow`, `New/UpperBound/Divisibility/ColengthAtLevel.lean:273–288`.

The loss $2mfb$ in the local gauge estimate belongs to a separate denominator-clearing scalar. The index effect of choosing the source submodule is the bound above. Add `passage:prime-N-colength` to original TeX 1206 and attach this exact lemma; the return parks the explanation on Theorem A.

## OQ47: numerical greedy contraction

Take an illustrative target dimension $D=10000$, source dimension $d_X=100$, and $b=10$. These are inputs to the abstract numerical inequality, not admissible global RH parameters. The contraction factor is

$$1-\frac{2d_X}{5D}=\frac{249}{250},\qquad\text{stopping share }\frac2{b^2}=\frac1{50}.$$

Starting from $\alpha_0=0$, the unfilled share is bounded, while it exceeds the threshold, by $(249/250)^j$. The calculation gives:

| Steps | Geometric upper envelope for the unfilled share |
|---:|---:|
| 0 | 1 |
| 100 | 0.669783 |
| 250 | 0.367142 |
| 500 | 0.134794 |
| 750 | 0.0494884 |
| 977 | 0.0199239 |

The exact rational geometric comparison first crosses the threshold at $977$. The simpler exponential estimate $e^{-j/250}$ gives the sufficient count $\lceil250\log50\rceil=979$. Thus $|T|d_X\le97900$, within the paper's coarser allowance

$$5D\log(1+2b^2)=50000\log201\approx265165.$$

The actual dimension sequence is integer-valued and may finish earlier. This example supplies a certificate of a sufficient count, rather than claiming equality for some unconstructed family of maps. The formal one-step and exponential statements are `New.IsSpread.exists_codim_le`, `New/Spanning/SecondMoment/FewTranslates.lean:407–410`, and `New.IsSpread.exists_codim_le_max`, 435–438. The later restriction to ramified sources accounts for another allowed loss of $2D/b^2$, producing the final $4D/b^2$ target.

## OQ48: count the exchange factors before spending the budget

The determinant identity in `New/Determinant/Chain/NormOfChain.lean:396–401` has scalar

$$S(\xi)=\operatorname{Nm}(Q)^{e/2}
\prod_{1\le i<j\le m}q_{ij}(\xi).$$

Every quotient ratio is a product of at most $t$ inverse critical-value ratios, each of height at most $x_1$ in a small-ratio family. The conductor norm factor is a local unit because the conductor is prime to the local prime; its inverse real half-power also has local norm one. Thus the height charge is at most one $tx_1$ for each pair. The exact number of surviving pairs is

$$\sum_{i=1}^m(m-i)=\binom m2.$$

The published formal bound uses the convenient estimate $\binom m2\le m^2$ and obtains $m^2tx_1$; see `New.Data.HasSmallRatios.heightLe_inv_rpow_mul_prod_quotientRatio`, 436–446. The paper's square-grid exchange description explains the quadratic scale. The final scalar retains a triangular collection of factors. This allows the sharper bound $\binom m2tx_1$ without changing the mechanism.

For the displayed $m^2tx_1\le b$, use $m^2\le4x$, $t=5r$, $r\le3x^5$, so

$$m^2tx_1\le60x^6x_1.$$

The pinned scale relations $x^{10^6}\le x_1$ and $x_1^{10^6}\le b$, with the very large admissible $x$, imply $60x^6\le x_1$, and hence $60x^6x_1\le x_1^2\le b$. The formal proof invokes its general scale-bound mechanism at `New/Determinant/Twist/LongForms.lean:193`; `New/Reduction/Data/Sizes.lean:46–55,69–76` gives the displayed scale inequalities. The rank bound appears in `New/Reduction/Data/Magnitudes.lean:425–426` and $t=5r$ in `AdmissibleData.lean:203`.

After raising $S$ to target dimension $D$, this contributes $Db$ to the determinant-ratio height. The $m$ one-step bounds contribute the remaining $D(fa\log^4b-mku)$, as shown at `LongForms.lean:180–200`.

## OQ49: both quadratic-chain costs have two powers of logarithm to spare

Let $L=\log b$ and write the two implicit absolute constants as $C_\infty,C_f$. Since $a=xb$ and $m^2\le4x$,

$$\frac{C_\infty fm^2bL^2}{faL^4}
=C_\infty\frac{m^2}{xL^2}\le\frac{4C_\infty}{L^2},$$

and

$$\frac{C_f fm^2bL}{faL^3}
=C_f\frac{m^2}{xL^2}\le\frac{4C_f}{L^2}.$$

Both fit if $L^2\ge4\max(C_\infty,C_f)$. For a unit illustrative constant, $L=10,100,1000$ gives ratios at most $0.04,0.0004,0.000004$. The unknown constants in the paper's $O$ notation have been retained; the illustration does not assign them a value. The precise scale relation is `New.Data.m_sq_mem_Icc`, `New/Reduction/Data/Sizes.lean:69–76`. This establishes the scale comparison in original TeX 1259. It is distinct from verifying every local operator estimate whose constants feed the comparison.

## OQ50: replace the cofactor sentence by the actual family inequality

The last sentence of original TeX 1477 says that the cofactor is bounded from both sides by the same quantity. The compared object is a family covolume. With $\mathcal E=fa(\log b)^4$ the inequalities give

$$nm\,\mathrm{rem}\le(n-D)h+(n+3D)\mathcal E+2\delta.$$

Because $n\le D$ and $h\ge0$, the term $(n-D)h$ can be discarded. The lower and upper appearances of the common baseline have coefficients $D$ and $n$, so literal equality of their terms requires the special case $n=D$ or $h=0$.

Proposed replacement:

> The common amount $h$ need not be computed: both bounds concern the same family covolume, and $(n-D)h\le0$ removes it from the resulting inequality for $m\cdot\mathrm{rem}$.

The current annotation `passage:example-cofactor` and its question `cofactor-discarded-term` already explain the correct deduction and are retained. The derivation is original TeX 989–1003 and the formal application is `New/Reduction/MainInequality.lean:130–156`.

## OQ51: the four factors behind the main-pair height

Put

$$B=\frac{fa(\log b)^3}{mk},\qquad
J=\sum_\tau\operatorname{jetSize}(\kappa_\tau),\qquad
F=\sum_\tau\operatorname{primeSum}(\kappa_\tau,\tau),\qquad u=J-F.$$

Here $B$ is the denominator budget and $u$ the idle-direction amount. For a fixed main pair, write $\phi_1$ for its untwisted rank-one lift, $\phi_\iota$ for the lift twisted at the local embedding $\iota$, and $\rho_\iota$ for the auxiliary ramified empty-row ratio. Choose two test forms $\Xi_\iota,\Xi'_\iota$, and put

$$A_\iota=\langle\Xi_\iota,\phi_\iota\rangle
\langle\phi_\iota,\Xi'_\iota\rangle,
\qquad
P_\iota=\langle\operatorname{pr}_{\phi_\iota}\Xi_\iota,
\operatorname{pr}_{\phi_\iota}\Xi'_\iota\rangle
=\frac{A_\iota}{\|\phi_\iota\|^2}.$$

The inverse main-pair ratio is a conductor norm power times

$$\|\phi_1\|^2\,P_\iota\,\rho_\iota^{-2}\,
\frac{\rho_\iota^2}{A_\iota}.$$

The conductor factor has nonnegative integral exponent $2z-1$, so its local norm is at most one; coprimality makes it one. The four height certificates are:

| Factor | Height bound | Reason |
|---|---:|---|
| $\|\phi_1\|^2$ | $B-J$ | Comparison with an empty-row algebraic part; the unknown period constant cancels |
| $P_\iota$ | $B$ | The regular-family projection denominator bound |
| $\rho_\iota^{-2}$ | $2x_1$ | Two copies of the ramified inverse-ratio bound |
| $\rho_\iota^2/A_\iota$ | $2B+F$ | Two test-pairing estimates, with the multiplier $c_0\bar c_0$ |

Adding the charges gives the sharper intermediate bound

$$4B+2x_1-J+F=4B+2x_1-u\le6B-u,$$

using $x_1\le B$. The idle-direction amount appears because the negative archimedean jet sum in the first factor combines with the positive finite-prime sum in the fourth. It is not a separate estimate appended after the ratio calculation.

The first certificate is `New.Data.heightLe_norm_trivialLift_sq`, `New/OneLift/HeckeValues/AlgebraicPartSize.lean:469–475`. The other three and the exact factorisation occur in `New.Data.heightLe_inv_ratio`, `New/OneLift/HeckeValues/TwistedValueHeights.lean:860–964`, with the decisive bounds at 909–936 and the algebraic identity at 945–960.

The height here is the family certificate `New.HeightLe`, `New/Reduction/Lattices/Heights.lean:41–48`. Its archimedean component may be negative. Thus an intermediate charge $B-J<0$, or even a negative total bound, is compatible with its definition. It is not the nonnegative absolute logarithmic Weil height of a single number.

## Completion status

The mathematical derivations for OQ38, OQ39, OQ41, OQ45–OQ49 and OQ51 are supplied with exact source spans. OQ37, OQ43, OQ44, OQ46 and OQ50 include precise anchor, title or paper-text proposals. OQ42 includes the requirements and a provenance entry for a separate reader-witness catalogue; the source bytes and a fresh check remain absent. OQ40 includes a complete Gaussian exchange and branching example, together with the proved obstruction to specialising admissible data to $m=1$; a fully normalised global small-rank automorphic example remains open.

## Independent check of the Hankel and period calculations

The general formal-series Hankel derivation in `notes/periods-grams-and-counting.md` was checked independently. The differential identity for powers of the lemniscatic sine, the boundary term in its formal Laplace transform, the coefficients $12,240,1260,\ldots$, the contracted Jacobi recurrence and the final determinant sign all agree. The finite continued fraction was separately expanded through degree $20$ in `calculations/lifts_crosscheck.py`; its $21$ coefficients agree with the signed derivatives through order $81$. This supplements the general proof rather than replacing it with finite cases.

The same script independently derives the five A.3 derivative norms through order $121$ using the polynomial differential system for $t,s$, instead of the Weierstrass-series quotient used in `period_intervals.py`. All five exact integer norms agree. The returned Arb intervals also satisfy the residual decomposition

$$\mathrm{residual}=\mathrm{smooth\ term}-\mathrm{prime\ error}+\mathrm{pole\ correction}.$$

The residue formula, period scaling and signs in the decomposition were checked algebraically. The unique overlap of the modular-invariant balls selects the branch using the paper's known CM identification; overlap itself is a numerical consistency check. No all-order tail bound or boundedness claim for the residual is inferred from these finite checks.

## Check of the finite ramp certificate and the unit-theta family

The interval argument in `notes/arithmetic.md`, §§2–3, and its implementation in `arithmetic_ramp_certificate.py` were checked for coverage and the direction of every bound. On the progression $n\equiv1\pmod4$, each prime $p\equiv3\pmod4$ enters the accumulated ramp when $n=p+2$. The auxiliary list supplies precisely its odd powers of exponent at least $3$, and all powers of $2$. Other prime powers have zero weight. Checkpoints remain on the progression; after the individual checks through $100001$, consecutive closed blocks meet at their endpoints and finish at $99999997$, the last admissible order below $10^8$.

The tangent of the convex ramp gives its lower bound, its chord gives its upper bound, and $0<F''<1/a$ on $[a,b]$ limits the convexity gap of $F$ by $(b-a)^2/(8a)$. The implementation uses outward endpoints of the Arb evaluations in the required directions, then adds the decreasing pole-error bound at $a$. A direct Python check also confirmed that adding to an Arb value produces a new object, so the stored endpoint slope remains unchanged while the global prime sum grows. No full scan was repeated during this independent check.

The unit-theta argument in §5 also has the required strictness. In the pinned discriminant class, $2$ splits, so an inert prime satisfies $p>2$ and $v_p(c)=1/(p-1)-1<0$. The exponent series has possible positive degrees $p+1,p(p+1),\ldots$. For $1\le m<p$, only its first term contributes through degree $m(p+1)$. Since $W(0)=1$, the summand with exponential power $m$ has strictly smaller valuation than every summand with smaller power. Undoing rescaling gives coefficient valuation $-m$, while $m(p+1)<p^2$ gives factorial valuation $m$. Their sum is zero, proving the stated family of unit derivatives. The endpoint $m=p$ falls outside this argument because both the next exponent-series term and a nonunit factorial can enter.
