# Automorphic literature audit, round 4

## 1. Result and evidence boundary

The seven proposed corrections and four reader questions are included in `RETURN.json`. They are anchored to the unchanged original marks `eq:pipeline`, `eq:vdim`, `eq:Zxi` and `eq:onelift`. The correction quotations are unique in the adapted TeX and their character intervals do not overlap. The packet checker accepts the isolated findings and questions with **0 problems**.

All eleven assigned bibliography entries retain their existing publication fields. The additions are Greenberg–Voight for the algebraic modular-form decomposition and Yamana for a direct unitary Siegel–Weil statement. Three pagination distinctions are recorded explicitly:

| Work | Published pagination | Inspected version and locator |
|---|---|---|
| Gan–Hanke–Yu | Duke Math. J. 107 (2001), 103–133 | Author PDF is paginated 101–131; equation (2.2) is on its p. 103, and Propositions 4.4–4.5 on its p. 110. |
| Gan–Qiu–Takeda | Invent. Math. 198 (2014), 739–831 | arXiv:1207.4709v3 has 59 pages; the range table and Proposition 11.1 are on p. 53. |
| Greenberg–Voight | Computations with Modular Forms (2014), 147–179 | Author file `orthohecke-240123.pdf` has 32 pages; Lemma 2.4 is on p. 5. |

Four inherited unresolved occurrences are closed by explicit proposed citation corrections. This does **not** certify their unavailable original pinpoints:

| Inherited occurrence | Original still unread | Checked source supporting the corrected use |
|---|---|---|
| `cite-026`, Gross, coefficient vectors | Candidate Chapter II §4, Propositions 4.3 and 4.5, pp. 68–69 | Greenberg–Voight §2, Lemma 2.4, author-version p. 5 |
| `cite-029`, Gross, dimension | Same candidate pages | Same lemma, followed by taking dimensions |
| `cite-031`, Siegel, theta average | Candidate introduction pp. 527–529, equations (3)–(5) | Weil §52, Theorem 5, pp. 76–77 for the formula; GQT §1.4, p. 2 for the historical attribution |
| `cite-035`, Kudla–Rallis, unitary attribution | Original introduction pp. 1–2 | GQT §1.4, p. 2 for the symplectic–orthogonal scope; Yamana Theorem 2, p. 237 for the applicable unitary identity |

The adapted text had already corrected the KR group attribution. The new proposal records the checked historical source and sharpens the unitary range. It does not present the earlier correction as a new discovery.

Gross’s publisher supplied metadata and an abstract, with a subscription/cookie response on the PDF route. JSTOR supplied an access challenge for Siegel; its indexed journal issue table of contents and publisher-deposited metadata verify the bibliography but not the mathematics. The original Kudla seesaw PDF returned HTTP 503. Its indexed first page and Kudla’s own later bibliography confirm the publication fields, including Progress in Mathematics 46 and pages 244–268. Rallis’s book was read through public front matter and the two-page Chapter 3 preview; no later theorem or full chapter is asserted to have been checked.

## 2. Finite coefficient vectors and the character correction

For a compact real group and a compact open finite level $K$, choose representatives $g_i$ of the finite double-coset space. Let

$$
\Gamma_i=G(F)\cap g_iKg_i^{-1}.
$$

Evaluation sends an equivariant modular form $f$ to $(f(g_i))_i$. Every value lies in $V^{\Gamma_i}$. Conversely, given $v_i\in V^{\Gamma_i}$, the prescription

$$
f(\gamma g_i k)=\rho(\gamma)v_i
$$

is independent of the expression of the same point: the two rational elements differ by an element of the conjugated stabiliser. This proves the isomorphism

$$
M(V,K)\simeq\bigoplus_i V^{\Gamma_i}.
$$

The exact statement is [Greenberg–Voight, Lemma 2.4, author-version p. 5](https://jvoight.github.io/articles/orthohecke-240123.pdf). The preceding Proposition 2.3 gives class-set finiteness and explicitly attributes that proposition to Gross. The same page explains finite stabilisers by arithmetic discreteness inside the compact real group. Borel’s [Theorem 5.1, printed p. 19](https://www.numdam.org/article/PMIHES_1963__16__5_0.pdf) supplies finite adelic class sets; it is not a substitute for the separate finite-stabiliser argument.

The dimension has a useful refinement. The Reynolds average

$$
P_\Gamma=\frac{1}{|\Gamma|}\sum_{\gamma\in\Gamma}\rho(\gamma)
$$

is an idempotent with image $V^\Gamma$. Hence

$$
\dim M(V,K)
=(\dim V)\operatorname{mass}(K)
+\sum_i\frac{1}{|\Gamma_i|}\sum_{\gamma\ne1}\operatorname{tr}\rho(\gamma).
$$

For a single class with order-two stabiliser, the trivial and sign representations both have coefficient dimension one and mass $1/2$, but their invariant dimensions are one and zero. This exact example explains why a mass formula alone cannot supply a dimension formula for general coefficients. The final level’s trivial stabilisers eliminate the character correction. The new question therefore adds mathematical content beyond the existing question about scaling mass by a level index.

## 3. The mass in the Siegel–Weil normalisation

Let $\mu_K$ assign volume one to $K$ and the compact real group. The class cell represented by $L_i$ has measure $1/|\Gamma_i|$, giving

$$
M_K=\mu_K([G])=\sum_i |\Gamma_i|^{-1},\qquad
I_K=\sum_i |\Gamma_i|^{-1}\theta_{L_i}.
$$

[Gan–Hanke–Yu, equation (2.2)](https://web.math.princeton.edu/~jonhanke/Web-02/Mass-Formula-of-Shimura/shimura-mass.pdf) defines mass as precisely this quotient volume. The probability measure is $\nu=\mu_K/M_K$, so

$$
I_\nu=M_K^{-1}I_K.
$$

[Weil §51, pp. 75–76, and §52, Theorem 5, pp. 76–77](https://archive.ymsc.tsinghua.edu.cn/pacm_download/117/5988-11511_2006_Article_BF02391774.pdf) explicitly use total quotient volume one. Under that theorem’s hypotheses, $I_\nu=E$, and therefore $I_K=M_KE$. The adapted paragraph states the unnormalised weighted sum without identifying this conversion. The proposed replacement supplies it and retains the specialised complementary-rank exchange as a separate part of the construction.

For ordinary scalar theta series, each constant term is one. Thus the weighted sum has constant term $M_K$, while the probability average has constant term one. This gives a simple independent check on the direction of the mass factor.

For a **fixed** linear map $T:S\to V$, scaling the source and target inner products by $a>0$ and $b>0$ changes its adjoint to $(b/a)T^*$. Its Gram operator scales by $b/a$, and its determinant in source dimension $D$ scales by $(b/a)^D$. Holding the map fixed is part of this elementary statement: if a lift is defined using an integral whose measure also changes, the map’s own scaling must be included separately. This explains why measure conventions cannot be discarded in the determinant argument.

## 4. The actual unitary range and two meanings of convergence

In [GQT, version 3](https://arxiv.org/pdf/1207.4709v3), $n$ is the source rank, $m$ is the target rank and $r$ is the target Witt index. Write that Witt index as $w$ when comparing with the outline, where $r$ already denotes a rank. The auxiliary pair in the pinned construction has

$$
n=r_{\mathrm{outline}},\qquad m=6r_{\mathrm{outline}},\qquad w=0.
$$

The target is definite. GQT §1.7 gives the theta convergence criterion $w=0$ or $m-w>n$ for the unitary case. Its §11.4 table explicitly includes $m>2n$ in the convergent branch.

Both Theorem 1.3 and Proposition 11.1 assume $n<m\le2n$. The sentence beginning part (ii) of Proposition 11.1 does not remove its opening rank bound. Consequently that proposition’s “convergent” case is not the literal proposition for the ratio $m/n=6$. This is a source-range distinction, not evidence against the construction’s larger-rank formula.

A direct primary unitary statement is [Shunsuke Yamana, Theorem 2, p. 237](https://msp.org/pjm/2013/264-1/pjm-v264-n1-p11-s.pdf), in *Pacific Journal of Mathematics* 264(1) (2013), 235–256, DOI [10.2140/pjm.2013.264.235](https://doi.org/10.2140/pjm.2013.264.235). Setting its division algebra to the field gives the ordinary unitary case. The theorem covers $m-w>n$, with proportionality factor one, and explicitly identifies $m>2n$ as the range already treated by Weil.

Yamana’s introduction also makes two convergence questions distinguishable. The theta integral converges for anisotropic integration groups, even at small rank. The defining Eisenstein sum converges for $\operatorname{Re}s>n/2$, whereas its Siegel–Weil point is $s_0=(m-n)/2$. Hence absolute convergence of that sum at the evaluation point requires $m>2n$. At smaller ranks the identity may involve analytic continuation. In the case $m\le n$ with $w=0$, Yamana’s continued Eisenstein value equals twice the convergent theta integral under his normalisations. Thus compactness of the theta-integration quotient alone does not establish every assertion about the Eisenstein sum or its scalar. The auxiliary ratio six lies safely within both absolute convergence inequalities.

The pinned formal operator theorem was inspected in `grh/src/Lib/SiegelWeil/RallisInner/Doubling.lean`, lines 116–126 and 520–535. Its hypotheses are the rank inequality, rapid decay of both source forms and a clean datum. It gives an absolutely convergent matrix-coefficient integral multiplied by the target quotient volume. The specialised Hecke series is `New.Data.exists_hasSum_inner_singleLift`, lines 981–1000 of `New/Determinant/Norms/AdjointThetaLift.lean`. These statements carry the extra data of the construction; Yamana’s theorem is cited only for the underlying unitary Siegel–Weil identity.

## 5. Source records and verification

The consolidated audit records contain the full source URLs, SHA-256 values, pagination notes and access limits. The following formula pages were also inspected as images: Weil p. 77; GQT p. 53; Greenberg–Voight p. 5; Yamana p. 237; Rallis pp. 149–150; and the Chapter 3 preview opening p. 49.

The Borel and GHY citation corrections concern disjoint parts of the genus/class paragraph. Every new reader question uses existing `#ref:` targets or ordinary primary-source URLs. The proposed new bibliography keys `GV` and `YamanaSW` are confined to TeX corrections.

The supplied transcript lines 1303–2453 were read. They reinforce exact source anchoring, useful mathematical explanations for readers without Lean and working reference links. No additional binding instruction relevant to this automorphic audit was absent from the packet.

The return contains the proposed corrections, reader questions and consolidated audit records. Research PDFs, screenshots and complete extracted texts are excluded; their URLs and hashes identify the inspected sources.
