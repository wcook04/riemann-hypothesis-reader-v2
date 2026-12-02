# Arithmetic notes: mathematical and provenance audit

This contribution covers all 51 assigned anchors in Steps 6–7 and 12–14. All 113 existing questions were read, their mathematical arguments reviewed, and their calculation claims compared with the original outline, adapted edition and relevant round-five decisions. There are 51 rewritten notes, seven new questions and no removals. Eight existing answers receive substantive changes; one additional question has only its depth label normalised. The other 104 answers retain their mathematical text and receive provenance updates. Final question lists contain at most six entries, ordered from first reading through working calculations to expert comparisons.

Reading a pinned declaration and its proof is distinct from compiling or replaying it. No new Lean theorem, complete project build or instantiated admissible datum is claimed in this contribution.

## Sources read

The governing documents were START_HERE.md, WRITING.md, RETURN.md and the relevant ROUND-5.md decisions. The original and adapted TeX for the assigned passages and every current note/question were read. The principal formal comparisons used the pinned revision 72fead102f663d5c7a407964a13dc0cf9d977207:

| Source path under grh/src | Mathematical use |
| --- | --- |
| New/Derivatives/FormalGroup/Exponent.lean:188–197,392–400,420–425,566–588,702–714 | Canonical support, order, integrality, leading unit and factorisation |
| New/Spanning/SecondMoment/SpanningTheorem.lean:257–303,339–364 | Additive source-energy error, moment estimate and dimensions |
| New/Spanning/SecondMoment/FewTranslates.lean:149–152,320–381,538–555 | Near-isometry, spreading and source restriction |
| New/Reduction/MainInequality.lean:98–129 | One independent family extracted from translated short images |
| New/Determinant/Twist/LongForms.lean:214–248 | Rank hypothesis, determinant comparison and absorption |
| Lib/GaloisRep/Main/Defs.lean:189–234 and AttachedRepresentations.lean:225–255 | Frobenius filter, nontriviality and coefficient limits |

Primary-source editions, pages and access status are recorded in arithmetic-sources.md. Shared checks are credited there.

## Theta valuations

Put $q=p^2-1$, $\nu=p+1$, $v_p(\varpi)=1/q$, and $c=\varpi^\nu/p$. In the canonical factorisation

$$\theta(\varpi z)=W(z)\exp(c\Xi(z)),$$

$W(0)=1$, both series are integral, $\Xi$ has unit coefficient at degree $\nu$, and its exact support is in $z^\nu\mathcal O[[z^q]]$. In degree $m\nu$, exponential powers at most $m$ contribute. The lower bound $r v_p(c)-v_p(r!)$ strictly decreases with $r$, and its value at $r=m$ is attained by a unit. Hence the term of least valuation is unique and

$$v_p(\theta^{(m(p+1))}(0))
=v_p((m(p+1))!)-m-v_p(m!)
=v_p\left(\prod_{j=1}^m(pm+j)\right).$$

The derivative is a unit if and only if $m<p$: for $m\ge p$ the product contains $pm+p$. At $p=19$, orders $20$ and $360$ are units; order $380$ has valuation $1$. The individual theta derivative therefore cannot be assigned the lemniscate floor.

For the conditional residue-class extension, assume $0\le r\le p-1$ and $\theta^{(r)}(0)$ is a unit. Then $v_p(W_r)=r/q$. Exact support makes the term with $m$ exponential factors in degree $m\nu+r$ equal to $c^m\xi^mW_r/m!$. For $m\ge1$ the closest lower bound for another term exceeds this valuation by at least

$$\frac{p-2}{p-1}+v_p(m)-\frac rq
\ge\frac{p-2}{p-1}-\frac1{p+1}>0.$$

The $m=0$ case is the hypothesis. This proves the corresponding factorial formula with $(m\nu+r)!$. Odd initial derivatives vanish, so the initial-unit hypothesis is necessary. A congruence specifying support merely modulo $p$ would not prove this argument.

Replacing $\Xi$ by $\Xi+pR$ requires the factor $\exp(-\varpi^{p+1}R)$ in $W$. The $m$th exponential summand has scalar valuation $m/(p-1)-v_p(m!)\ge0$. Here $m$ counts powers of $R$, independently of the resulting monomial degree. The existing counterexample to confusing these indices is retained.

The new arithmetic script checks 7,007 factorial/digit/product identities and the displayed unit intervals and residue gaps. The unchanged round-five theta_valuation_checks.py was also freshly rerun: 104 exact formal coefficient experiments and 7,000 integer identities pass. Its test field is an Eisenstein model. Neither computation is a numerical CM theta evaluation or a formal replay.

## Frobenius, fields and periods

Arithmetic Frobenius acts by the $p$th power on residue fields. On the compositum it is $g_{-p}c$, where $g_a$ fixes $K$ and acts on $\zeta$ by the $a$th power. Thus the odd partner sign and conjugation arise from one generator calculation, and the even case follows as well. The common ring $R_p$ gives one algebraic witness before an embedding is chosen. Its integral-basis description follows from coprime discriminants and the invertibility of $2$ at odd $p$.

The fresh arithmetic script verifies the partner examples $d=9239$, $q=4490640$, $p=19$, and restricted prime $258721$. It independently computes the lemniscate recurrence through order65, including the first five nonzero derivatives, the split-prime-five congruence and the order-eight counterexample to dropping oddness.

The period comparison keeps the Gamma representative, chosen algebraic differential, conjugate lattice areas and Taylor scale distinct. Lerch contributes the conductor derivative; the odd functional equation cancels it and gives

$$|\omega_{\mathrm{CS}}|^2
=2\pi^2\exp\left(\gamma-\frac{L'}L(1,\chi_d)\right).$$

The common finite-prime unit corrects the areas. The different factor then gives

$$\Omega=\frac{|\omega_{\mathrm{CS}}|^2}{\pi\,\mathrm{rd}_E},
\qquad
\mathrm{rd}_E=\sqrt d\,q\prod_{\ell\mid q}\ell^{-1/(\ell-1)}.$$

The classical period-class identity alone does not supply the common unit. The stronger arithmetic area input remains separately identified. In the Gaussian preview, including the ramified powers of $2$ changes the linear coefficient from $\log(8/\pi^2)$ to $\log(4/\pi^2)$; the full geometric-sum derivation is retained.

## Rank and source restriction

Let $D_X$ be the full source dimension, $D$ the target dimension and $e=b^{-4}$. The source-energy error is additive, $5eD_X$, while the moment error is relative, $9e$. At missing target share $t$, mean overlap is at most

$$D_X\sqrt{(1-t)(1+9e)}
\le D_X(1-t/2+9e/2).$$

Subtracting the source-energy allowance gives a rank increment at least $D_X(t-19e)/2$. With $\rho=D_X/(2D)$,

$$t_{j+1}-19e\le(1-\rho)(t_j-19e).$$

The kernel estimate $D\ge(1-5e)D_X$ implies $0<\rho<1$ for $b\ge3$. Taking $J=\lceil\log(2b^4-38)/\rho\rceil$ reaches missing share $39e/2$ and gives the ceiling budget

$$|T|D_X\le2D(1+\log(2b^4-38)).$$

Every preterminal choice adds rank, so it is a new translate. Restricting the source loses at most $b^{-8}|T|D_X\le De/2$. To prove this last inequality for every $b\ge3$, put $u=b^4\ge81$: the function $u-4(1+\log(2u-38))$ is increasing and is positive at81 because $\log124<5$. The fresh script supplies a rational Taylor lower bound proving $e^5>124$. The final retained rank is therefore $(1-20b^{-4})D$.

The sharper budget is within the printed $5D\log(1+2b^2)$ budget: their difference is bounded below by $D(3\log2+2\log b-2)>0$ for $b\ge3$. This is a paper deduction from the pinned analytic estimates; the exported formal spanning statement retains the printed $1-4/b^2$ conclusion.

## Main amount and cancellation

Write $L=\log b$, $\mathcal E=faL^4$, $t=m\,\mathrm{rem}$ and $\rho=n/D$. The intermediate determinant inequality and size bound give

$$D(h-\mathcal E-2b)\le c+2\delta,\qquad
c\le n(h-t+\mathcal E),$$

hence

$$nt\le-(D-n)h+(D+n)\mathcal E+2Db+2\delta.$$

The first term is nonpositive using only $h\ge0$ and $n\le D$. The construction bound $h\ge x^4fa$ is not required for the coefficient45; the retained rational comparison is $39991/891<45$.

The sharper translate budget and $\dim S\le D_X$ give

$$\delta\le4D(1+\log(2b^4-38))faL^3.$$

Consequently

$$\frac t{\mathcal E}\le
1+\frac{1+8(1+\log(2b^4-38))/L+2/(fxL^4)}{\rho}.$$

At $L\ge35$, one has $b\ge64$, $\rho\ge999/1000$, $\log(2b^4-38)<4L+1$ and $2/(fxL^4)<1/1000$. Thus

$$\frac t{\mathcal E}\le
1+\frac{33+16/35+1/1000}{999/1000}<35.$$

The exact rational value and positive gap are in the fresh output. Therefore $m\,\mathrm{rem}\le35faL^4\le faL^5$ for $L\ge35$, retaining every standing construction, admissibility, positivity, moment, index and completion hypothesis. This does not establish that an admissible construction is available at $L=35$.

## Completion, chain errors and level-prime allowance

The exact completion charge is $(D-n)(2x_1^2b^2+b)$. Improved rank bounds it by $D(40x_1^2/b^2+20/b^3)$ without changing any twist or carrying-matrix choice. Dividing the three positive contributions for one lift by $\mathcal E/m$ gives at most $12/L^2$, $8/L$ and $40/L^4$. Their sum at $L=10$ is $231/250<1$, and all decrease thereafter. The total chain costs at most $D\mathcal E$ while its main terms sum to $-Dh$.

The exhibited level-prime error $2mfb$ need not be identified with the error chosen by an existential formal theorem. The valid general normaliser is $N^{\lceil\mathrm{err}_N\rceil}$; $N^{2mfb}$ describes the explicit witness. Colength carries $D_X$, whereas the pointwise valuation loss does not.

## Primary literature scope

The revised literature question states finite-depth Rubin hypotheses, the proved Coates–Sinnott twisted-class-group annihilator, classical Taylor–Wiles auxiliary-prime selection and the separate local strengths of Shin and Chenevier–Harris. An annihilator alone cannot bound length uniformly: $(\mathcal O/\pi)^r$ is a counterexample. Additional detecting relations remain necessary. Hida is an analogue of the unitary denominator theorem, with his weight, conductor and prime exclusions intact. Chenevier–Harris’s off-prime conclusion uses a monodromy comparison, and is kept at that strength.

## Fresh calculations and historical evidence

Freshly executed:

- calculations/arithmetic-r6-checks.py and its output: independent exact checks above.
- calculations/arithmetic/inherited/theta_valuation_checks.py and theta_valuation_checks.fresh.json: unchanged round-five script, freshly passed.
- calculations/arithmetic/inherited/independent_checks.py and independent_checks.fresh.json: unchanged round-five script, exact finite checks and explicitly labelled numerical diagnostics; it overlaps the root review’s replay.

The copied cm_gram_checks.py requires python-flint, absent from both available interpreters. Its attempt stopped at import before running assertions. The receipt records this, and no fresh Arb interval result is claimed. Earlier certified period intervals and complete CM censuses remain inspected historical results. The local-valuations CSV for $d=9239$ was deliberately omitted from the supplied archive according to OMITTED.md; its summaries and independent-verifier report remain available. No complete census was rerun by this contribution.

Absent legacy filenames include steps_5_8.py, cm_checks.py, theta_polynomial.py, period_checks.py, cm_period_checks.py, forms_budget_checks.py, level_spanning.py, lifts_calculations.py, analytic_reader_linear_models.py, appendix_a1_a2.py, cm-normalisations.py, theorem_a_checks.py, arithmetic_local_checks.py, seesaw-forms-models.py, arithmetic_bridge_checks.py and twisted_ledger.py. Their old execution locators have been removed from question evidence. Correct derivations and useful examples remain, supported by current paper/formal sources, fresh checks where applicable and explicitly identified historical records.

## Retained question inventory

The following table lists all113 current questions. “Retained” means the mathematical answer is unchanged; scope and quantifiers were reviewed and stale evidence paths replaced. The eight revised answers concern the unit interval, source restriction, greedy example, sharper rank, completion, main amount, selected level-prime error and literature. The depth-only change preserves its answer.


| Anchor / question ID | Judgement | Reviewed question |
| --- | --- | --- |
| step:6 / ar3-cm-lattice | Retained; evidence refreshed | What does complex multiplication mean for the lattice used here? |
| eq:alpha / ar3-three-fields | Retained; evidence refreshed | What are the separate jobs of $K$, $E$ and the field containing the derivative coefficients? |
| eq:alpha / coordinates-well-defined | Retained; evidence refreshed | The expansion has $q$ coefficients but $E$ has degree $\varphi(q)$ over $K$. What is determined by $\alpha$? |
| eq:alpha / field-degree-at-d | Retained; evidence refreshed | Why are $K$ and $\mathbb Q(\zeta)$ disjoint, so that $E$ has degree $2\varphi(q)$? |
| lem:partner / r4-cm-partner-permutation | Retained; evidence refreshed | Does the word partner mean that the coordinates form two-element pairs? |
| lem:partner / r3-num-small-partner-sign | Retained; evidence refreshed | Can the sign and the outer conjugation be seen in one exact element? |
| lem:partner / inert-prime-nineteen | Retained; evidence refreshed | What does the lemma give at $d=9239$, $p=19$ and $\tau=1$? |
| lem:partner / restricted-prime-example | Retained; evidence refreshed | Is there an example with $p^h\equiv1\pmod Q$, so that the partner of a residue $\tau\equiv1$ lies in the class $-1\pmod Q$? |
| lem:partner / both-parities-from-generator-criterion | Retained; evidence refreshed | Which formal statements give the full lemma, with both parities and the ring $R_p$? |
| passage:frobenius-partner / where-the-bar-went | Retained; evidence refreshed | Why does the formal congruence between paired embeddings at a finite place carry no complex conjugation? |
| eq:Rp / ar3-finite-place | Retained; evidence refreshed | What is a finite place, and how is congruence modulo $p$ read in the complex coordinates? |
| eq:Rp / localization-carries-congruence | Retained; evidence refreshed | How does the congruence on algebraic integers extend to $R_p$? |
| eq:partnerE / common-integral-witness | Retained; evidence refreshed | Why does the lemma ask for one $\beta\in R_p$ serving every residue? |
| eq:partnerE / even-exponent-from-generators | Retained; evidence refreshed | How does the argument give the even-$h$ case? |
| eq:qsplit / ramified-not-eligible | Retained; evidence refreshed | Why is being prime to $q$ insufficient at the ramified prime $p=d$? |
| passage:lemniscate-triplication / first-derivatives-by-hand | Retained; evidence refreshed | How do the differential equations give the first derivative table? |
| sec:cm:theorem:1 / sharp-floor-needs-more-than-mod-p | Retained; evidence refreshed | How much divisibility follows from the congruence argument alone? |
| sec:cm:theorem:1 / r4-cm-integral-scale-induction | Retained; evidence refreshed | Why does the height-two multiplication law give an integral series at the claimed scale? |
| sec:cm:theorem:1 / exact-attainment-census | Retained; evidence refreshed | What population and exact count give the stated $99.6\%$? |
| sec:cm:theorem:1 / inert-factors-above-index | Retained; evidence refreshed | Can an inert prime larger than $a$ divide $A_a$? |
| sec:cm:theorem:1 / silverman-height-coordinate | Retained; evidence refreshed | How does the formal-group height statement in Silverman apply to the coordinate $T=\operatorname{sl}(z)$? |
| sec:cm:theorem:1 / oddness-exception-sharp-model | Retained; evidence refreshed | Does the sharp bound hold for every power series in $\operatorname{sl}(z)$ with integer coefficients? |
| prop:lemncong / formal-model-scope | Retained; evidence refreshed | Which part of the lemniscate calculation has a counterpart in the formal proof? |
| eq:lemncong / split-prime-five-complete | Retained; evidence refreshed | What does the recurrence prove at the split prime $5$? |
| passage:normalized-theta / ar3-jacobi-theta | Retained; evidence refreshed | How is this sigma-function definition related to the usual Jacobi theta series? |
| passage:normalized-theta / why-a-theta-function | Retained; evidence refreshed | Why does the proof differentiate $\theta$ rather than an elliptic function, and where does $\sqrt{j!}$ come from? |
| passage:normalized-theta / recursive-theta-integrality | Retained; evidence refreshed | Why does the factor $(\sqrt{-d})^{n/2}$ clear the derivatives of even order? |
| eq:thetadef / ar3-half-period | Retained; evidence refreshed | What is the half-period $t_0$, and what does the condition $\wp_\Lambda''(t_0)=2$ fix? |
| eq:thetadef / ar3-gaussian-periodicity | Retained; evidence refreshed | Why does the exponential in the translated sigma function give Gaussian growth? |
| passage:theta-normal-form / exponent-mod-p-suffices | Retained; evidence refreshed | Why is the exponent needed only modulo $p$? |
| passage:theta-normal-form / r5-exponential-power-index | Retained; evidence refreshed | Why is the exponential summation index different from the degree of a coefficient? |
| passage:local-derivatives / ar3-ideal-class-lattices | Retained; evidence refreshed | Why do several lattice shapes occur when the CM field $K$ is fixed? |
| passage:local-derivatives / nineteen-ramp-costs | Retained; evidence refreshed | What do the two costs in a single partner ramp look like numerically? |
| passage:local-derivatives / resolution-selects-partner | Retained; evidence refreshed | Why does Frobenius leave only the partner variable, and no mixture of variables? |
| passage:local-derivatives / normalisation-for-the-9239-census | Retained; evidence refreshed | Which normalization and counting conventions reproduce the $d=9239$ valuation percentage? |
| passage:local-derivatives / normal-form-to-jet-gain | Retained; evidence refreshed | What is proved between the one-variable normal form and the bound on the local prime sum? |
| passage:local-derivatives / r4-only-zero-third-derivative | Retained; evidence refreshed | Why is order $3$ the only zero odd derivative in the census? |
| eq:normalform / ar3-integral-series | Retained; evidence refreshed | What does it mean here for a power series to be $p$-integral? |
| eq:normalform / theta-twenty-at-nineteen | Retained; evidence refreshed | Can the unit derivative $\theta^{(20)}(0)$ be checked at the inert prime $19$? |
| eq:normalform / individual-derivative-scope | Retained; evidence refreshed | Why is $\theta^{(p+1)}(0)$ a unit at an inert prime? |
| eq:normalform / unit-derivatives-through-first-flat-block | Revised answer | What does the normal form determine at every derivative order divisible by $p+1$? |
| eq:normalform / theta-valuations-digit-sums | Retained; evidence refreshed | How fast do these individual theta valuations grow? |
| step:7 / ar3-finite-jets-and-rows | Retained; evidence refreshed | What is a jet, and why does the size bound contain one factorial for each row? |
| step:7 / r3-num-factorial-row-charge | Retained; evidence refreshed | How do the row factorials and the half exponent work for one Schur diagram? |
| step:7 / norm-square-row-charge | Retained; evidence refreshed | How does the formal jet bound produce the charge $\log j!+j\log(M/\Omega)$? |
| eq:normpreview / factorial-in-several-variables | Retained; evidence refreshed | What is the corresponding weight for a Taylor term of multi-index $\alpha$? |
| eq:normpreview / factorial-finite-primes | Retained; evidence refreshed | Why does dividing by $n!$ not give a free improvement in the divisibility estimate? |
| eq:normpreview / ramified-two-ramp | Retained; evidence refreshed | Why must the powers of $2$ be included in the ramp in (7.4)? |
| eq:normpreview / regular-term-in-the-ramp | Retained; evidence refreshed | How does the regular term of a Dirichlet series determine the linear ramp coefficient? |
| passage:period-scale / formal-scale-chain | Retained; evidence refreshed | Which formal statements carry the scaling law from the period to the charge $j\log(M/\Omega)$? |
| eq:CS / algebraic-factor-and-valuations | Retained; evidence refreshed | Why is a CM period known only up to an algebraic factor insufficient for the comparison of size with divisibility? |
| eq:CS / r4-lit-units-and-residue | Retained; evidence refreshed | Where does the factor $2h_K/e_K$ in the period calculation come from? |
| eq:CS / conjugate-curve-lattice | Retained; evidence refreshed | How is the conjugate period lattice defined? |
| eq:CS / one-unit-all-conjugates | Retained; evidence refreshed | How does the class sum produce one unit that works at every conjugate? |
| eq:lerch / l-zero-check-d23 | Retained; evidence refreshed | Can the value $L(0,\chi_{23})=3$ be checked with integers? |
| eq:lerch / r4-cm-lerch-imprimitive-modulus | Retained; evidence refreshed | Does the character-summed Lerch identity require a primitive character? |
| eq:period / area-identity-and-period | Retained; evidence refreshed | How does the formal area identity compare with the period of $\omega\mathcal O_K$? |
| eq:period / certified-d23-period-check | Retained; evidence refreshed | What numerical values check the normalisations at $d=23$? |
| eq:LeanOmega / ar3-trace-different | Retained; evidence refreshed | What is the different, and why does a discriminant occur in a norm estimate? |
| eq:LeanOmega / scale-linear-constant | Retained; evidence refreshed | Where does the extra $1$ in $\log(M/\Omega)=1+c_1+\log(M\,\mathrm{rd}_E/(2\pi))$ come from? |
| eq:LeanOmega / r4-map-period-field-level | Retained; evidence refreshed | How does $\Omega$ change when the cyclotomic level $q$ grows while $d$ stays fixed? |
| eq:LeanOmega / different-to-root-discriminant | Retained; evidence refreshed | How does the different of $E$ produce the root discriminant in $\Omega$? |
| eq:LeanOmega / different-norm-power | Retained; evidence refreshed | Why is the different factor $\|s_0\|^2=\mathrm{rd}_E/\sqrt d$? |
| passage:short-forms / index-uniform-in-twist | Retained; evidence refreshed | What arithmetic information does the index bound carry to the later steps? |
| passage:short-forms / ar3-local-colength-example | Retained; evidence refreshed | What does local colength measure in a small example? |
| passage:short-forms / ramified-source-and-integral-preimage | Retained; evidence refreshed | How does mean-zero ramification relate to integrality after the operator at $N$? |
| eq:sinfty / ar3-schur-derivatives | Retained; evidence refreshed | What is a Schur derivative in the kernel estimate? |
| eq:hmain / r4-main-amount-size-versus-error | Revised answer | How large is the common main amount compared with the error that survives its cancellation? |
| thm:A / short-forms-spanning-quantifier | Retained; evidence refreshed | Why is part (a) a spanning statement and not a length bound for every integral source form? |
| thm:A / index-from-local-colength | Retained; evidence refreshed | Where does the index allowance $2fa(\log b)^3$ per source dimension come from, and how does it differ from the codimension charged in Theorem B? |
| eq:Abudget / budget-zero-lift | Retained; evidence refreshed | How is the logarithmic budget read when a translated lift vanishes? |
| eq:Abudget / three-factors-of-two | Retained; evidence refreshed | Do the factors of $2$ in the normalisation, in part (b) of Theorem A and in Theorem C have the same source? |
| eq:Abudget / r3-floor-normalisation | Retained; evidence refreshed | How do the integer exponents in $c_B$ clear denominators while retaining the size saving? |
| eq:Abudget / formal-budget-accounting | Depth only; answer retained | Does the formal proof follow (12.8) term by term? |
| eq:logN / short-level-bracket-bound | Retained; evidence refreshed | How does the choice of $N$ remove $ma(\log\bar\kappa+G_0)$ with an error only of order $a\log b$? |
| eq:logN / upper-level-second-moment-window | Retained; evidence refreshed | How does the upper window for $\log N$ control the second-moment ratio? |
| eq:logN / r3-num-level-window-two-primes | Retained; evidence refreshed | Can increasing the level help the size estimate while exhausting the second-moment allowance? |
| eq:thetaprod / theta-product-to-kernel | Retained; evidence refreshed | How does this theta product represent the Taylor series of an actual standard datum? |
| eq:rampmin / ar3-fractional-valuation | Retained; evidence refreshed | What does a congruence modulo $p^{1/p^h}$ mean? |
| eq:rampmin / nineteen-two-determinant-costs | Retained; evidence refreshed | What are the two costs in one numerical example? |
| eq:rampmin / ramp-simultaneous-directions | Retained; evidence refreshed | Can the cheaper choice be made at every coupling at once, when the same directions occur in several couplings? |
| passage:ramified-prime-d / r3-ramified-prime-weight | Retained; evidence refreshed | Why does the ramified prime $d$ contribute every power with weight $\log d$? |
| passage:ramified-prime-d / r3-ramified-partner-congruence | Retained; evidence refreshed | Which congruence prevents two distinguished rows from meeting at $d$? |
| passage:prime-N-colength / prime-n-colength-per-source-dimension | Revised answer | How do the source colength and the denominator at $N$ produce different factors? |
| passage:enough-translates / ramified-codimension-per-translate | Revised answer | Why can each translate be charged at most the source codimension, even when the translated images overlap? |
| passage:enough-translates / greedy-contraction-numerical-example | Revised answer | What does the greedy translate count look like with concrete dimensions? |
| passage:second-moment / near-isometry-additive-source-error | Retained; evidence refreshed | Why is the near-isometry error $\varepsilon\dim S_{\mathrm{full}}$, and what does it allow $e_0P$ to lose? |
| passage:second-moment / spreading-rate-two-fifths | Retained; evidence refreshed | How does the greedy choice give the constant $5/2$, including the last integral step? |
| passage:second-moment / trace-overlap-calculation-r3 | Retained; evidence refreshed | How does the correlation moment bound the overlap with an arbitrary subspace? |
| eq:secondmoment / ar3-cyclic-moment-example | Retained; evidence refreshed | What does a small second moment look like in a finite-dimensional model? |
| eq:secondmoment / projection-not-termwise-contraction | Retained; evidence refreshed | Could one insert $e_0$ into $P^*gP$ and argue that projection makes every summand smaller? |
| eq:secondmoment / spectral-meaning-of-subspace-energy | Retained; evidence refreshed | What does the subspace energy bound say about the singular values? |
| thm:B / r4-ramification-loss-sharp-model | Retained; evidence refreshed | Why is the source codimension multiplied by the number of translates? |
| thm:B / r4-rank-count-tradeoff | Revised answer | Can the same estimates give a smaller missing proportion with the printed translate budget? |
| step:14 / r3-num-completion-four-vectors | Retained; evidence refreshed | How can individually expensive completing vectors fit into the error? |
| step:14 / false-lifts-and-congruence-obstructions | Retained; evidence refreshed | What is a false lift in the projection estimate? |
| step:14 / literature-selmer-and-galois-inputs | Revised answer | Which published results do the odd-class, even-class and Galois-representation inputs of item (5) compare with? |
| step:14 / r5-retain-missing-dimension | Revised answer | What does the determinant argument prove before it uses the nearly full rank? |
| passage:lower-bound / completion-at-finite-and-infinite-places | Retained; evidence refreshed | How do the completing forms enter at the finite and the infinite places? |
| passage:lower-bound / long-forms-height-of-ratio | Retained; evidence refreshed | Where does the main amount $h$ enter the chain comparison? |
| passage:lower-bound / main-pair-four-factor-cost-r3 | Retained; evidence refreshed | Where do the term $6\mathcal B$ and the gain $-u$ of one main pair come from? |
| passage:exchange-scalar / two-exchange-products-r3 | Retained; evidence refreshed | Why does the exchange scalar cost at most $Db$, and why does the completion scalar have a different count? |
| passage:projection-denominators / ar3-selmer-group | Retained; evidence refreshed | What is a Selmer group, and what does its length measure here? |
| passage:projection-denominators / ar3-selmer-to-denominator | Retained; evidence refreshed | How does a short Selmer group control a projection denominator? |
| passage:projection-denominators / projection-denominator-model | Retained; evidence refreshed | How do congruences measure projection denominators, and why is a length bound sufficient? |
| passage:projection-denominators / hida-congruence-hypotheses | Retained; evidence refreshed | What does Hida prove, and how does his theorem compare with the denominator bound? |
| passage:local-twists / ar3-place-above-prime | Retained; evidence refreshed | Why can the local twist depend on an embedding above $\ell$, rather than only on $\ell$? |
| passage:local-twists / signed-height-bound | Retained; evidence refreshed | What does a height bound for the family $Z(1)/Z(\xi_\iota)$ mean, and how can the bound $D(b+\mathcal E-h)$ be negative? |
| passage:local-twists / local-twist-one-global-number | Retained; evidence refreshed | What fails if each local bound uses its own twisted Gram determinant without the ratio correction? |
| passage:local-twists / two-index-contributions | Retained; evidence refreshed | Why is the index charged twice, and must the twists at conjugate embeddings agree? |
| passage:local-twists / ar3-common-multiplier | Retained; evidence refreshed | Why must the multiplier in the height bound be common to all finite places? |
| passage:local-twists / twists-from-short-selmer-groups | Retained; evidence refreshed | How does the formal proof produce the twists of item (6), and why must one twist serve every lift? |
| passage:galois-attachment / r5-attachment-limits-and-traces | Retained; evidence refreshed | How do tolerance-dependent Frobenius sets still determine exact traces? |
