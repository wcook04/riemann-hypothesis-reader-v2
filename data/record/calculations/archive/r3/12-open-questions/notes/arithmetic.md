# Arithmetic and local complex multiplication: resolutions and remaining inputs

This report covers OQ12–OQ15 and OQ17–OQ22. All source references use the readable proof at revision `72fead102f663d5c7a407964a13dc0cf9d977207`. Original-paper line addresses refer to the supplied `paper/rh-outline.tex`, SHA-256 `6579266bc0626e2f9335274e5ca7630673100618ac49e16e1936f16025ecdb18`.

## Results at a glance

| Item | Result | Status |
| --- | --- | --- |
| OQ12 | The forced part and the 2211-digit remainder after removing 8101 are computed exactly. Trial division through every prime at most $10^8$ finds no further factor. Seventeen actual ECM curves also find none. The assertion that the remainder has an inert prime factor is still undecided. | Partial; precise factorisation problem retained |
| OQ13 | The printed bound for all $n\le10^8$ is false. There are 254 exceptions on $n\equiv1\pmod4$, the last at 1645. The corrected range $1649\le n\le10^8$ is certified with Arb intervals and a convexity argument. | Settled, with a correction |
| OQ14 | The equality count is $320030/321157=99.64908129045918\ldots\%$. All 1127 excess cases are recorded. | Settled by exact arithmetic |
| OQ15 | One may take $q=1/\sqrt5$ and the explicit error $|\varepsilon_n|\le6\,5^{-(n+1)/2}$ for $n\ge5$, $n\equiv1\pmod4$. | Proved |
| OQ17 | The unit derivative follows from the pinned factorisation. The same argument proves $v_p(\theta^{(m(p+1))}(0))=0$ for every $1\le m<p$. Proposed Lean statements and dependencies are included. | Mathematics settled; new statements uncompiled |
| OQ18 | The general characteristic-$p$ criterion gives the even case, and an explicit denominator calculation gives the localisation. A proposed even-case Lean proof and a generic localisation statement are included. | Mathematics settled; new statements uncompiled |
| OQ19 | The lemniscate theorem and recurrence have no identified formal counterpart in this source. Four context links are removed; the classical proof and the actual theta statements retain separate roles. | Scope settled |
| OQ20 | A mark is proposed for the ramified-prime paragraph at original TeX 1205. | Editorial request supplied |
| OQ21 | The class number 139 and the ten inert primes are checked. The 96.6% valuation census requires the exact algebraic model, its differential scaling, and the rule for aggregating prime-ideal valuations. These are not supplied for this computation. | Partial; missing mathematical input specified |
| OQ22 | At $p=19$, $h=1$, $a=241$, partner weight 7, the two costs are $241/19$ and 7, leaving $108/19$. A determinant-19 matrix realises the one-block cost. | Settled by an exact worked example |

## 1. The cofactor at 2001: what has been decided

Write $A_n=\operatorname{sl}^{(n)}(0)$. The exact computation uses the derivation $D=Y\,d/dx$ on $Y^2=1-x^4$. For a monomial one has

$$D^2(Yx^k)=Y\left(k(k-1)x^{k-2}-(k+2)(k+3)x^{k+2}\right).$$

Applying this twice yields a tridiagonal recurrence for the coefficients of $D^{4j+1}x/Y$ in powers of $x^4$. Those coefficients have alternating signs, so their absolute values satisfy a recurrence with three nonnegative terms. The script `arithmetic_lemniscate.py` evaluates that recurrence with exact FLINT integers.

At $n=2001$ the output has 5203 decimal digits. All 155 inert primes below 2001 attain the exponent $\lfloor2001p/(p^2-1)\rfloor$, and the power of 2 is $2^{1000}$. Set

$$B=2^{1000}\prod_{\substack{p<2001\\p\equiv3\ (4)}}p^{\lfloor2001p/(p^2-1)\rfloor},\qquad C=\frac{A_{2001}}B.$$

The quotient is an integer with 2215 digits. It is divisible by 8101 exactly once. The residual integer

$$C_*=\frac{C}{8101}$$

has 2211 digits and is stored in `calculations/arithmetic_lemniscate_C2001_after_8101.txt`. Its decimal representation without the final newline has SHA-256 `3c131fececb0803f759aa94aeebaad0c58792522832210e6049bd12b3f03cedb`. It is congruent to 1 modulo 4. That congruence permits an even number of inert prime factors, counted with multiplicity.

Exact trial division checked all 5,761,455 primes at most $10^8$ and found no further factor. A separate ECM pilot used SymPy 1.14.0's two-stage Montgomery implementation, with FLINT integers. The positive control $1000003\cdot1000033$ returned the factor 1000003. Four curves used $(B_1,B_2)=(2000,20000)$ and thirteen used $(10000,100000)$; the seeds were the integers 2026120100 through 2026120116. All 17 completed curves found no factor. The receipts give every seed, parameter and elapsed time. This is a bounded pilot. It does not constitute the requested effort for a 40-digit factor, and a failed ECM search never proves the absence of a factor of that size.

The unresolved mathematical question is now attached to one exact integer: does $C_*$ have any prime divisor congruent to 3 modulo 4? A factor of that residue class with an exact primality certificate would settle it positively. A complete prime factorisation with all factors congruent to 1 modulo 4 would settle it negatively. Neither certificate is present.

The wording of the paper can be corrected independently of that factorisation:

> For $n=2001$, the exponent of each of the 155 primes $p\equiv3\pmod4$ below 2001 is $\lfloor np/(p^2-1)\rfloor$, and $v_2(A_n)=1000$.

> Write $A_n^2=P_nC_n^2$, where $P_n$ is the square of the forced product of 2 and the inert primes, and $C_n$ is the remaining integer. For $n=2001$ the forced product has the displayed exponents. The quotient can contain additional prime factors of either residue class.

For a definition valid at every $n\equiv1\pmod4$, one can set

$$P_n=2^{n-1}\prod_{p\equiv3\ (4)}p^{2\lfloor np/(p^2-1)\rfloor}.$$

Only finitely many exponents are nonzero. The divisibility theorem and the 2-adic bound make $C_n$ an integer. This definition allows extra powers at an inert prime already in the product. The counterexample $A_{17}=2^8 3^6 7^2\cdot11\cdot211$ shows why the residual need not be supported on split primes.

**Evidence.** Original TeX 540–555, 576–577 and 1326–1332; `calculations/arithmetic_lemniscate.py`, its JSON, exact integer files and log; `arithmetic_ramp_verify.json`; `arithmetic_ecm_pilot.json`. The ECM implementation and its parameter meanings are documented in [SymPy's number theory reference](https://docs.sympy.org/latest/modules/ntheory.html#sympy.ntheory.ecm.ecm).

## 2. An effective coefficient estimate from the pole lattice

Let

$$\varpi=\frac{\Gamma(1/4)^2}{2\sqrt{2\pi}},\qquad R=\frac{\varpi}{\sqrt2}.$$

The poles of the lemniscate sine are

$$\omega_{a,b}=\frac{\varpi}{2}(a+bi),\qquad a,b\in2\mathbb Z+1,$$

and all residues have absolute value 1. More specifically, at $\varpi((1+i)/2+r+si)$ the residue is $-i(-1)^{r+s}$. The supplied earlier source proves these statements in Proposition Le2, lines 11515–11556. The same pole locations follow from the Jacobi representation $\operatorname{sl}(z)=2^{-1/2}\operatorname{sd}(\sqrt2z,2^{-1/2})$, the period and pole table in [DLMF §22.4](https://dlmf.nist.gov/22.4), and the lemniscatic value of the elliptic integral in [DLMF 19.20.2](https://dlmf.nist.gov/19.20.E2).

Integrate $\operatorname{sl}(z)/z^{n+1}$ over squares whose sides stay a fixed positive distance from the pole lattice. The function is bounded on those sides by periodicity up to sign, while the integrals tend to zero. For $n\ge2$ the resulting sum of pole contributions is absolutely convergent. The four poles of modulus $R$ contribute

$$4(-1)^{(n-1)/4}R^{-n-1}$$

when $n\equiv1\pmod4$. The next poles have $a^2+b^2=10$, hence modulus $\sqrt5 R$.

Define $\varepsilon_n$ by

$$\frac{A_n}{n!}=4(-1)^{(n-1)/4}R^{-n-1}(1+\varepsilon_n).$$

For $n\ge5$ in this progression, the remaining poles give

$$|\varepsilon_n|\le\frac14\sum_{\substack{a,b\text{ odd}\\a^2+b^2>2}}\left(\frac2{a^2+b^2}\right)^{(n+1)/2}.$$

The shell with $\max(|a|,|b|)=m$, $m\ge3$ odd, has $4m$ points, and $a^2+b^2\ge m^2+1$. Extracting the largest remaining ratio, $1/5$, gives

$$|\varepsilon_n|\le 5^{-(n-5)/2}\sum_{\substack{m\ge3\\m\text{ odd}}}\frac{8m}{(m^2+1)^3}
\le 8\,5^{-(n-5)/2}\left(\frac1{3^5}+\int_1^\infty\frac{dx}{(2x+1)^5}\right)
=\frac{1375}{243}\,5^{-(n+1)/2}<6\,5^{-(n+1)/2}.$$

Thus $q=1/\sqrt5$ is effective, with a uniform constant. In particular, with $b_n=6\,5^{-(n+1)/2}<1$,

$$\left|\log\frac{A_n^2}{n!}-\left(\log n!+\log16-2(n+1)\log R\right)\right|
\le\frac{2b_n}{1-b_n}.$$

This is the error estimate used in the interval certificate. It also turns the informal residual expansion into

$$\Delta(n)=\frac12\log n+K-E(n)+\frac1{12n}+\eta_n,\qquad K=\frac12\log(2\pi)+\log\frac{16}{R^2},$$

where

$$|\eta_n|\le\frac1{360n^3}+\frac{2b_n}{1-b_n}.$$

Here $E(n)$ is the error in the exact prime-ramp asymptotic of original TeX 1299. The bound on the Stirling remainder is the alternating remainder bound for positive real arguments. The certificate below uses the interval evaluation of $\log\Gamma(n+1)$ directly.

## 3. The $10^8$ scan: a correction and a certificate

The paper defines

$$\Delta(n)=\log\frac{A_n^2}{n!}-\sum_k\Lambda(k)(1-\chi_4(k))\left(\frac nk-1\right)_+-2n\log\frac2\pi.$$

The claim in original TeX 1324 that $|\Delta(n)|<0.17\sqrt n$ throughout $n\le10^8$ already fails in its table. At $n=101$ the exact coefficient calculation and Arb intervals give

$$\Delta(101)=3.1378893217550085400\ldots,\qquad \frac{|\Delta(101)|}{\sqrt{101}}=0.3122316573909032232\ldots.$$

The new complete scan covers the 25,000,000 positive integers $n\equiv1\pmod4$ at most $10^8$. It finds 254 violations. The last is $n=1645$:

| $n$ | $\Delta(n)$ | $|\Delta(n)|/\sqrt n$ |
| --- | --- | --- |
| 5 | $2.0203246588177860601\ldots$ | $0.9035166547471279069\ldots$ |
| 101 | $3.1378893217550085400\ldots$ | $0.3122316573909032232\ldots$ |
| 1485 | $9.4897775620312270812\ldots$ | $0.2462593937456340614\ldots$ |
| 1645 | $6.9262694326205124913\ldots$ | $0.1707719079089211772\ldots$ |
| 1649 | $6.8315389607326498087\ldots$ | $0.1682318503470718993\ldots$ |
| 2001 | $4.4053391723721402303\ldots$ | $0.0984817611701610381\ldots$ |

The exploratory C++ scan finds the overall maximum of the scaled absolute residual at $n=5$. The displayed values are independently enclosed by Arb at 160 bits. The asserted maximum is an observation from the numerical scan; the corrected inequality on the full interval has the separate interval certificate described next.

### The certificate

Put $r(y)=\mathrm{ramp}(y)$ and

$$F(y)=\log\Gamma(y+1)+\log16-2(y+1)\log R-2y\log(2/\pi).$$

Each summand of $r$ is a nonnegative multiple of a positive part of an affine function. Therefore $r$ is convex. Away from its break points,

$$r'(y)=\sum_{k\le y}\frac{\Lambda(k)(1-\chi_4(k))}{k}.$$

Also

$$0<F''(y)=\sum_{j\ge0}\frac1{(y+1+j)^2}
\le\frac1{(y+1)^2}+\frac1{y+1}<\frac1y.$$

On a block $[a,b]$ with $a>0$, the tangent to $r$ at $a$ bounds $r$ from below and its chord bounds it from above. Since $F''<1/a$, the gap between the chord of $F$ and $F$ is at most $(b-a)^2/(8a)$. Hence $D=F-r$ satisfies

$$\min(D(a),D(b))-\frac{(b-a)^2}{8a}\le D(y)
\le\max\left(D(a),F(b)-r(a)-(b-a)r'_+(a)\right).$$

For an admissible integer $n\in[a,b]$, the true $\Delta(n)$ differs from $D(n)$ by at most $2b_a/(1-b_a)$ from the pole estimate. Finally, $\sqrt n\ge\sqrt a$. All endpoint values, slopes, errors and comparisons are evaluated with Arb balls; a block is accepted only when its enclosing interval lies strictly within $(-0.17\sqrt a,0.17\sqrt a)$.

The certificate checks each admissible order through 100001 separately, then 19384 blocks with length approximately $\sqrt a$. It has no unresolved comparison. The smallest certified positive margin on the blocks is more than 26.12. The output includes the individual exceptional orders and a CSV of every certified block.

The corrected sentence can therefore read:

> On the progression $n\equiv1\pmod4$, the bound $|\Delta(n)|<0.17\sqrt n$ has been verified for $1649\le n\le10^8$; below 1649 it has 254 exceptions, the last at 1645.

This finite computation makes no assertion about $n>10^8$.

**Evidence.** `arithmetic_ramp_scan.cpp` and JSON; `arithmetic_ramp_verify.py` and JSON; `arithmetic_ramp_certificate.py`, JSON, log and block CSV. The certificate's CSV hash is recorded in its JSON.

## 4. The 99.6% figure and every exceptional pair

The natural finite population consists of pairs $(n,p)$ with $n\equiv1\pmod4$, $1\le n\le6001$, and an inert prime $p\le n$. The restriction on $n$ excludes identically zero derivatives. For each pair the program first divides the exact integer $|A_n|$ by $p^{\lfloor np/(p^2-1)\rfloor}$ and checks that the remainder is zero. It then divides out any additional powers of $p$.

There are 321157 pairs. Equality holds in 320030 and strict inequality in 1127. Thus the equality percentage is $99.64908129045918\ldots\%$, which rounds to the printed 99.6% at one decimal place. The complete exceptional set is in `arithmetic_lemniscate_excess_cases.csv`; its columns give $n$, $p$, forced exponent, actual exponent and excess.

The first exceptions are $(n,p)=(13,11)$, with valuation 2 instead of 1; $(25,3)$, with 10 instead of 9; and $(49,3)$, with 19 instead of 18. At $(73,3)$ the excess is 2. The largest excess in this census is 6 at a prime 3 case; the complete CSV identifies every occurrence. All 155 inert primes below 2001 attain the bound for $A_{2001}$.

The computation is finite evidence for the sharpness frequency. The divisibility theorem for all orders remains the theorem cited in original TeX 540–595 and in the supplied earlier source.

## 5. A family of unit derivatives of the normalised theta function

Let $C$ be a lattice with complex multiplication by the integers of $\mathbb Q(\sqrt{-d})$, with $d\equiv7\pmod8$ and the normalisation used in the pinned formal proof. Let $p$ be inert. Since $2$ splits, $p>2$. The source gives a rescaling $\varpi$ with

$$v_p(\varpi)=\rho=\frac1{p^2-1},\qquad c=\frac{\varpi^{p+1}}p,$$

and a factorisation

$$\theta(\varpi z)=W(z)\exp(c\Xi_1(z)).$$

The coefficients of $W$ are integral. The definition of $\Xi_1$ selects exactly the degrees congruent to $p+1$ modulo $p^2-1$. Its degree-$p+1$ coefficient, call it $\xi$, is a unit, and $W(0)=1$ follows from $\theta(0)=1$.

Set $N=p+1$. The first two possible positive degrees of $\Xi_1$ are $N$ and $N+(p^2-1)=pN$. Consequently, for every integer $m$ with $1\le m<p$,

$$\Xi_1(z)=\xi z^N+O(z^{mN+1}).$$

The coefficient of degree $mN$ in the factorisation is therefore

$$\sum_{j=0}^{m}[z^{(m-j)N}]W\;\frac{(c\xi)^j}{j!}.$$

Since $m<p$, every $j!$ in this sum is a unit. Also $v_p(c)=1/(p-1)-1<0$. The term $j=m$ has valuation $m v_p(c)$, while each term with $j<m$ has larger valuation because its coefficient in $W$ is integral. Thus the valuation of the sum is $m v_p(c)$, with no cancellation possible. Undoing the rescaling gives

$$v_p([z^{mN}]\theta)=m v_p(c)-mN\rho=-m.$$

The inequality $mN<p^2$ gives $v_p((mN)!)=\lfloor mN/p\rfloor=m$. Therefore

$$v_p\left(\theta^{(m(p+1))}(0)\right)=0\qquad(1\le m<p).$$

The requested order $p+1$ is the case $m=1$. The family strengthens the obstruction to transferring the elliptic-function floor bound to individual derivatives of this theta function. For example, at $p=19$ the derivative of order 360 is a unit, while the proposed floor $\lfloor360\cdot19/(19^2-1)\rfloor$ would be 19.

**Pinned inputs.** `grh/src/New/Derivatives/FormalGroup/Exponent.lean`: the definitions at 191–197, factorisation at 240–252, vanishing at 392–400, unit coefficient at 566–588, and choice of the exact scale at 702–714. `grh/src/Lib/CM/Integrality/LogTheta.lean`: constant term at 154–155. `grh/src/Lib/CM/FormalGroup/PrimeNotation.lean`: the inert rescaling at 108–111.

The proof above is a mathematical consequence of these inputs. The statements in `proposals/arithmetic_lean_statements.md` have not been compiled. A new proof term needs coefficient extraction from the exponential, the strict ultrametric valuation step, and the factorial computation. The full pinned `.olean` dependency cache and its Lean toolchain are absent here. Earlier witness logs supplied in the packet do not check these new statements.

## 6. Even powers and localisation in the partner lemma

For even $h$, the inert Frobenius acts trivially on $\sqrt{-d}$ and sends $\zeta$ to $\zeta^{p^h}$. Thus

$$F_p^h=g_{p^h},\qquad \alpha(\tau)^{p^h}\equiv\alpha(p^h\tau)\pmod p.$$

The general formal criterion in `PrimeDecomposition.lean` 495–526 applies to every exponent. Select its identity case, with sign 1. Its second generator condition becomes $(-1)^h\sqrt{-d}=\sqrt{-d}$, which follows from evenness. Applying the criterion to the quotient of the ring of integers by $(p)$ gives

$$p\mid y^{p^h}-g_{p^h}(y)\qquad(y\in\mathcal O_E).$$

A proposed Lean proof is supplied beside the statement. It follows the existing odd-case proof at lines 755–774 and changes the sign and conjugation inputs.

For localisation, write $\alpha=y/s$ with $y\in\mathcal O_E$, $s\in\mathbb Z$ and $p\nmid s$. Put $q=p^h$. The integer-ring congruence gives $y^q-F_p^h(y)=p u$. Fermat's theorem gives $s^{q-1}\equiv1\pmod p$, so $1-s^{q-1}=p v$ for some integer $v$. Then

$$\alpha^q-F_p^h(\alpha)=\frac{y^q-s^{q-1}F_p^h(y)}{s^q}
=p\,\frac{u+vF_p^h(y)}{s^q}.$$

The quotient after $p$ belongs to $R_p$. This is one witness before choosing an embedding, so every coordinate uses the same witness. The ring identification follows from `adjoin_betaKInE_zetaInt_eq_top`: because $p$ is odd, adjoining $\sqrt{-d}$ over $\mathbb Z_{(p)}$ also adjoins $(1+\sqrt{-d})/2$.

This settles the two missing mathematical steps in (6.6). A new even-case wrapper and a localised statement still need compilation before the paper's full Lemma 6.1 can receive an exact formal verdict. The existing odd-case declaration should keep its partial role until then.

## 7. The lemniscate statements and the formal proof

Theorem 6.2 concerns the integers $A_n$ attached to $\mathbb Q(i)$. Proposition 6.4 concerns their characteristic-$p$ recurrence and its explicit multiplier. The current proof's `CMLattice` theory instead assumes a prime discriminant $d\equiv7\pmod8$ and uses the normalised theta function described above.

The two contextual targets formerly attached to Proposition 6.4 and its display have these actual conclusions:

| Formal target | Conclusion |
| --- | --- |
| `natCast_dvd_pow_sub_galOfPlaceInt_star`, PrimeDecomposition 755–757 | Odd-power Frobenius congruence on the ring of integers of $E$ |
| `localPrimeSum_add_le_mul_tsum_partnerTerm_add`, JetExponent 417–425 | Comparison of the local prime sum with partner terms and explicit losses |

Neither statement proves the recurrence of the $A_n$ or its binomial multiplier. The four context links are therefore removed from those two anchors. Their legitimate uses at the partner and ramp passages remain. The supplied earlier source itself says that its lemniscate section is illustrative and is outside the Lean development, at lines 11334–11341 and 12867 onward. The source search receipt records the search for a direct declaration.

## 8. The ramified prime and its proposed mark

The paragraph at original TeX 1205 treats the prime $d$ separately. The proposed mark is `passage:ramified-prime-d`. It belongs to the whole item beginning “The ramified prime $d$”, with page 39 as the human locator. The reader can then link this item from Lemma 6.1, (6.9), and the definition of the weighted finite prime sum. Until that mark is added, the material remains attached to the neighbouring existing anchor `eq:rampmin` or `eq:qsplit`.

## 9. What the 96.6% computation still needs

The supplied claim at original TeX 618 names $d=9239$ and the elliptic parameter $t=-2\wp/\wp'$. An exact enumeration of reduced primitive quadratic forms of discriminant $-9239$ gives class number 139. Euler's criterion gives precisely the following ten inert primes at most 71:

$$19,23,29,31,41,47,59,61,67,71.$$

These calculations are reproduced by `arithmetic_local_checks.py`. They do not determine the reported valuation percentage. To reproduce it one needs an exact Weierstrass model over a specified number field, the invariant differential which fixes the analytic scale, and a rule for measuring the valuation at the primes of that field above each rational prime. A minimum over those primes differs from a valuation of the norm divided by the field degree.

The scale is mathematically consequential. For a nonzero scalar $c$,

$$t_{c\Lambda}(z)=c\,t_\Lambda(z/c),\qquad t_{c\Lambda}^{(n)}(0)=c^{1-n}t_\Lambda^{(n)}(0).$$

Thus changing the scale shifts its valuation by $(1-n)v_p(c)$. A model with good reduction and a minimal invariant differential at the tested primes would remove this ambiguity locally; the coefficients and the selected valuation convention still have to be supplied or derived.

There is also a denominator in the percentage to specify. The Laurent expansion of $\wp$ gives

$$t(z)=z+\frac{g_2}{10}z^5+\frac{3g_3}{28}z^7+O(z^9),$$

so $t^{(3)}(0)=0$ for every Weierstrass lattice. There are 121 odd orders from 1 to 241, and omitting this identically zero order leaves 120 candidate orders. The claim should state whether zero values are excluded and how many of the resulting pairs attain equality. The return does not infer those missing counts from the rounded percentage.

## 10. A ramp with both determinant costs visible

Use the inert prime $p=19$ of $\mathbb Q(\sqrt{-9239})$, odd height $h=1$, order $a=241$ and partner weight $\kappa=7$. The leading gain and the two possible costs are

$$\frac a{p^h}=\frac{241}{19},\qquad\text{cost at the $a$-side}=\frac{241}{19},\qquad\text{cost at the partner}=7.$$

Paying the partner cost leaves

$$\frac{241}{19}-7=\frac{108}{19}.$$

The one-block operation can be made explicit:

$$U=\begin{pmatrix}19&0\\8&1\end{pmatrix},\qquad v=\begin{pmatrix}2\\3\end{pmatrix},\qquad Uv=\begin{pmatrix}38\\19\end{pmatrix},\qquad\det U=19.$$

Each of seven blocks costs one power of 19, hence total cost 7. If the partner weight were 13, the alternative cost $241/19$ would be cheaper and the ramp would be zero. At height $h=3$, the choices $a=20577=3\cdot19^3$ and $\kappa=2$ give costs 3 and 2 and ramp 1. These are local examples; the global construction separately chooses residues and weights and then restricts the prime sum to its prescribed congruence class.

**Formal support.** `NullFrames.lean` 41–63 gives the one-block determinant cost; 68–85 preserves previously imposed congruences during successive operations; 361–391 makes the simultaneous choice. The exact numerical examples are in `arithmetic_local_checks.json`.

## Reproduction

Run from the return's `calculations` directory with Python 3.12, python-flint 0.9.0 and SymPy 1.14.0. A C++17 compiler is needed only for the exploratory scan.

```bash
python arithmetic_lemniscate.py --limit 6001 --output-prefix arithmetic_lemniscate > arithmetic_lemniscate.log
g++ -O3 -std=c++17 arithmetic_ramp_scan.cpp -o /tmp/arithmetic_ramp_scan
/tmp/arithmetic_ramp_scan 100000000 > arithmetic_ramp_scan.json
python arithmetic_ramp_verify.py --limit 100000000 > arithmetic_ramp_verify.log
python arithmetic_ramp_certificate.py > arithmetic_ramp_certificate.log
python arithmetic_local_checks.py > arithmetic_local_checks.log
python arithmetic_ecm_pilot.py --seconds 120 > arithmetic_ecm_pilot.log
```

The last command is timed, so a slower machine may complete fewer curves. For an identical ECM replay, use each parameter and seed in the recorded receipt with `max_curve=1`. The certificate and exact census are deterministic. The certificate establishes its displayed finite inequality by ball arithmetic and the analytic bounds proved above; it is not a Lean kernel check.
