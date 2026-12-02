# Arithmetic and analytic interfaces: referee audit

## 1. Scope and result

I read the complete adapted text of Steps 6–9 and 11–14, the closing account of classical and new ingredients, and Appendix A.1–A.5. The assigned sections are `sec-cm` (TeX 897–1164), `sec-norm` (1165–1320), `sec-det` (1321–1635), `sec-abc` (1636–1776), `sec-seesaw` (1861–1980), `sec-thmA` (1981–2141), `sec-thmB` (2142–2242), `sec-thmC` (2243–2344), the closing discussion (2398–2409), and `sec-examples` (2412–2766). These line numbers refer to the supplied adapted edition. Detailed Steps 5 and 10 are treated in the separate audit in this return.

The displayed arithmetic and linear-algebra interfaces have been substantially improved by the earlier returns. I found one surviving local numerical labelling defect in A.3. I recommend two qualifications: call the 9239 percentage a reported computation with its missing reproduction inputs stated, and identify the larger-rank convergent Rallis branch actually used. The second-moment note should display its additive subspace energy bound explicitly. I found no additional contradiction in the displayed A–C interfaces during this review.

This conclusion has a defined scope. I inspected pinned readable Lean statements and selected connecting proofs, including determinant completion, local integrality, norm normalisation, rank selection and convergent Rallis interfaces. I did not compile Lean, audit every imported dependency, or independently prove the full automorphic input. A statement match and a locally inspected proof path do not certify the entire formal project.

The JSON contribution contains exact unique quote/replacement rows, the current note hash, and a new spectral explanation. Its rows distinguish an ordered-prime correction from reproducibility and literature clarifications. The single-number cofactor issue is treated in the main report and the Steps 5 and 10 audit.

## 2. Exact arithmetic in Appendix A.3

The adapted sentence gives the valuations at $p=11$, $n=97$ as “9 and 8” immediately after describing the degree-one valuation and recovering the degree-two valuation from the norm. As an unordered pair it is correct. In the order indicated by that explanation it reverses the prime labels.

Modulo 11,

$$
X^3-X-1=(X-6)(X^2+6X+2),
$$

and the quadratic factor is irreducible. For $\mathfrak p_1=(11,\alpha-6)$ and the degree-two prime $\mathfrak p_2$, independent exact arithmetic gives

$$
v_{\mathfrak p_1}(\tau_{97})=8,\qquad
v_{\mathfrak p_2}(\tau_{97})=9,\qquad
v_{11}(\mathrm N\tau_{97})=26=8+2\cdot9.
$$

The floor is $\lfloor97\cdot11/120\rfloor=8$, so both valuations satisfy the bound. The replacement labels the primes and prints the norm check. It brings the adapted paragraph into agreement with the existing question `exact-local-valuations`.

The standalone script `calculations/arithmetic_bridge_checks.py` uses only the Python standard library. It starts from the displayed $A,B$ in $\mathbb Q[\alpha]/(\alpha^3-\alpha-1)$ and the differential $dz=dx/(2y)$. It reads no stored derivative table. Writing $\wp=z^{-2}+\sum_{k\ge1}w_kz^{2k}$ gives

$$
w_1=-A/5,\qquad w_2=-B/7,\qquad
w_k=\frac3{(k-2)(2k+3)}\sum_{i=1}^{k-2}w_iw_{k-1-i}.
$$

Exact series division computes $t=-2\wp/\wp'$, and multiplication by $n!$ gives $\tau_n$. A simple root is Hensel lifted beyond the norm valuation; this determines the exact degree-one valuation, and the norm determines the degree-two valuation. At the lifted root above 6, $\tau_{97}/11^8$ is 4 modulo 11.

The script verifies the complete printed A.3 local census over the 60 nonzero odd derivatives through 121. The minimum ideal valuation equals its floor in 50, 56, 59, 60, 60, 60 cases at $p=5,7,11,17,19,37$, respectively. Both valuations satisfy the bound in every case. The maximum ideal valuation at each of 13, 29 and 31 is 1. Thus the numerical substance of the paragraph checks; the correction concerns its ordered example.

Evidence: adapted TeX 2562–2588; current `appendix:A.3/exact-local-valuations`; the script, command and output. The earlier `round3/rubinstein-r3-08-worked-examples-return/calculations/appendix_a3.py` gives the same ordering but is not imported by the new calculation.

## 3. The reported 9239 census

The script independently enumerates 139 reduced forms of discriminant $-9239$ and finds the ten inert primes at most 71:

$$19,23,29,31,41,47,59,61,67,71.$$

These exact arithmetic checks do not reproduce the 96.6% equality statistic. Rescaling the lattice gives

$$
t_{c\Lambda}(z)=c\,t_\Lambda(z/c),\qquad
t_{c\Lambda}^{(n)}(0)=c^{1-n}t_\Lambda^{(n)}(0),
$$

so a valuation changes by $(1-n)v_p(c)$. Reproduction therefore requires the model and invariant differential. It also needs the aggregation rule over primes above $p$ and the treatment of zero derivatives. In particular $t^{(3)}(0)=0$: there are 121 odd orders through 241 and 120 after removing this universal zero.

The current question `normalisation-for-the-9239-census` already records these limits. The proposed main-text replacement gives the reported statistic the same status. It does not claim the percentage is false. Evidence: adapted TeX 1149, that current question, and the independent arithmetic checks.

## 4. The projected source bound and its spectral meaning

The second moment is an estimate for the unprojected $P$. Projection enters separately through the condition on $A=e_0P$:

$$
\|A\,\mathrm{pr}_U\|_{\mathrm{HS}}^2\ge\dim U-\eta d_X
\quad\text{for every source subspace }U.
$$

The initial error is $\eta=5b^{-4}$, subsequently enlarged to $(8b^2)^{-1}$. The source calls the condition [IsNearIsometry](#lean:New.IsNearIsometry). The adapted proof already states it correctly. The phrase alone can suggest a lower norm bound on every unit vector, which this definition does not supply; the revised note prints the actual inequality.

If $\lambda_i$ are the eigenvalues of $A^*A$, including zeros, then

$$
\sup_U\bigl(\dim U-\|A\,\mathrm{pr}_U\|_{\mathrm{HS}}^2\bigr)
=\operatorname{tr}(I-A^*A)_+
=\sum_i(1-\lambda_i)_+.
$$

To see this, write the deficit as $\operatorname{tr}(Q_U B)$ for $B=I-A^*A$. In an eigenbasis of $B$, each diagonal entry of an orthogonal projection lies in $[0,1]$. The maximal trace is therefore the sum of the positive eigenvalues, attained by their eigenspace. This proves the equivalence with a bound on total deficiency below 1.

The condition allows a kernel of dimension at most $\eta d_X$ and gives no upper singular-value bound. The orthogonal projection $\mathbb C^{1000}\to\mathbb C^{999}$ satisfies it at $\eta=1/1000$. The calculation verifies this example. The spectral reformulation is an elementary deduction supplied in this audit, not a newly compiled Lean lemma.

The greedy argument correctly uses the condition on $U_g=(e_0gP)^{-1}F$, including its kernel. A small norm overlap is converted into an upper bound on $\dim U_g$, and the exact dimension increment is $d_X-\dim U_g$. No injectivity of the Poincaré map is required.

Evidence: `grh/src/New/Spanning/SecondMoment/FewTranslates.lean:149–152,320–381`; `SpanningTheorem.lean:252–303,339–364`; adapted TeX 2151–2242. All Lean references are to revision `72fead102f663d5c7a407964a13dc0cf9d977207`.

## 5. Rallis rank branch and convergence

The comparison lifts have ranks $r$ and $r+t=6r$, hence $2r<r+t$. The applicable analytic branch is the larger-rank convergent range. Gan–Qiu–Takeda lists $m>2(n+\epsilon_0)$ there, with $\epsilon_0=0$ for unitary groups. Its Theorem 1.3 itself assumes the smaller interval $n<m\le2n$ and the stated cuspidality and previous-lift conditions. The proposed paragraph identifies the branch actually used.

Primary literature: Gan, Qiu and Takeda, arXiv:1207.4709v3, Theorem 1.3, pp. 6–7, and §11.4, p. 53, https://arxiv.org/pdf/1207.4709v3.

The pinned [New.SiegelWeil.inner_product_formula](#lean:New.SiegelWeil.inner_product_formula) assumes the strict rank inequality, rapidly decreasing source forms and a clean Schwartz datum. It concludes absolute integrability and the Petersson pairing identity with the target quotient volume. Its proof establishes integrability of the weighted theta expression before Fubini. The supplied analytic interchange is justified at that interface.

The specialised [exists_hasSum_rallisTerm_inner_singleLift](#lean:New.Data.exists_hasSum_rallisTerm_inner_singleLift) invokes the strict rank inequality and sharp block datum. [exists_hasSum_inner_singleLift](#lean:New.Data.exists_hasSum_inner_singleLift) supplies a Hecke series with its nonzero constant fixed before the tame character. [exists_adjoint_singleLift_comp_eq](#lean:New.Data.exists_adjoint_singleLift_comp_eq) gives the operator identity. These are the needed sorts of interfaces for a Gram determinant comparison; the literature citation alone does not supply the specialised normalisations.

Evidence: `grh/src/Lib/SiegelWeil/RallisInner/Doubling.lean:519–578`; `grh/src/New/Determinant/Norms/AdjointThetaLift.lean:938–1022`; adapted TeX 1575–1610.

## 6. Positive interface checks

| Interface | Check and implication | Evidence |
| --- | --- | --- |
| CM period | Squared jet scale equals $\Omega^{-1}$; finite-place algebraic factors and complex conjugates use the required normalisation. The classical Gamma evaluation is distinguished from the class-summed Kronecker source statement. | `New/Derivatives/Vacuum/Scale.lean`, especially line 140; `Lib/CM/ChowlaSelberg.lean:581,650–735`; Steps 6–7. |
| Units | Gram bounds consistently use squared norms and factorial denominators. A.3 averages over all three embeddings, including both complex embeddings. | Steps 7–8, A.2–A.3. |
| Ramified prime | All powers of the ramified prime occur with weight $\log d$. A.3 explicitly retains this for 23. | Step 6; adapted TeX 2590–2595. |
| Conjugated Gram forms | The positive Gram determinant of conjugated coordinates is separated from the algebraic conjugate of the scalar determinant. The mixed pairing and exterior-power inequality preserve the exponent. | Adapted TeX 1540–1552; `New/Reduction/IntegralTargetForms.lean`. |
| Basis completion | The theta ratio is applied after completing to a target basis. The plane example correctly rules out using the full-space ratio for a proper subfamily. | Adapted TeX 1554–1573; `New/Determinant/Twist/LongForms.lean:136–248`. |
| Local pairing | Two carrying matrices at conjugate places work for the same permitted twist. Their determinant costs give $2\delta$. | Adapted TeX 1569–1573; complete `New/Reduction/IntegralTargetForms.lean`. |
| Theorem A dimension | The local error first uses the full source dimension and is then bounded by twice the ramified source dimension. | `New/Reduction/ShortAndEnough.lean:242–296,338–379`. |
| Theorem B translates | The same finite set supplies both rank and the translate count multiplying the index allowance. Restricting to ramified forms is charged afterwards. | `ShortAndEnough.lean:410–441`; `SpanningTheorem.lean:339–364`; Step 13. |
| Level window | Its lower endpoint supplies the size saving; its upper endpoint controls $(N^k-1)^f$ in the moment estimate. | `eq:logN`, Steps 12–13. |
| Mass cancellation | The same positive $\deg\,\mathrm{mass}(E,r)$ occurs in the dimension numerator and moment denominator. Its numerical value is unnecessary. | `SpanningTheorem.lean:283–303`; adapted TeX 2170–2186. |
| Theorem C height | The signed family certificate is distinguished from a nonnegative absolute Weil height. Completion, denominators and inverse determinant costs retain their signs. | `LongForms.lean:136–248`; Step 14 and end of Step 8. |
| Main amount | The later use of $h$ has a positive lower bound. | `New/Reduction/PrimeSums.lean:265–295`. |
| Example scope | $d=23$ satisfies the Chowla–Selberg/class-sum hypotheses but fails the full auxiliary modulus conditions. | Current `appendix:A.3/d23-scope`; `New/Reduction/Data/FieldsAndPlaces.lean:64–74`. |

The A.1 pole argument and A.2 triangular determinant argument were read. I found no missing finite-cutoff hypothesis in the A.1 bound. A.2 explicitly leaves a residual factor row containing primes of either splitting type, so its percentages describe an extraction, not a complete inert-prime factorisation. The stronger cofactor inference in Step 9 is corrected separately in the main report.

The literature review also inspected Gan–Hanke–Yu, equation (2.2), Proposition 2.13 and the lattice section, and Shin's Annals paper, abstract and Theorem 1.2. These support the cited mass and automorphic background with their own hypotheses and normalisations. Neither supplies by citation alone the specialised integral lattice or comparison-operator denominator statement. The adapted account appropriately assigns those to the formal development.

Primary sources: https://web.math.princeton.edu/~jonhanke/Web-02/Mass-Formula-of-Shimura/shimura-mass.pdf and https://annals.math.princeton.edu/wp-content/uploads/annals-v173-n3-p09-p.pdf. No secondary exposition was used as authority for an operator or valuation identity.

## 7. Verification record

The new arithmetic script completed with `CHECKS PASSED`; its exact command and output accompany it. All three proposed paper quotes were checked against the adapted TeX and occur exactly once. The note hash was read from `CURRENT/annotations-index.json`. The final integration results are recorded in VALIDATION.md.

The outcomes are separate: A.3's finite census was reproduced; its ordered valuation example needs relabelling; the 9239 percentage remains an attributed unreproduced statistic; and the inspected operator interfaces have the stated hypotheses. No fresh Lean build or complete formal audit is claimed.
