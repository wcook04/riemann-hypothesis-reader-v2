# Newcomer audit: determinant, seesaw and Theorems A–C

## Assessment

The current reader already supplies most of the mathematics that a newcomer would reasonably ask for. Its completed determinant, mixed-conjugation inequality, fixed scalar in the product formula, explicit local allowances and greedy spanning argument should be retained. The main remaining difficulty is the order in which a reader meets the objects. The guides sometimes begin one level above the reader's preparation, while their most useful finite examples sit in a later question or at the end of a long section.

This component returns nine located critiques: one minor assertion correction and eight exposition issues. It reports no new mathematical gap in the determinant or spanning argument. That is the scope of this reader audit, not a claim to have independently verified the entire claimed GRH proof. I inspected the pinned source declarations and proofs relevant to the local correspondences below; I did not run Lean or rebuild the formal development.

The component contains two unique TeX replacement suggestions, three glossary entries, five primers, four section aids, two note revisions, one new derivation question, five findings, four general writing recommendations and one literature analogue. Thirteen anchors are explicitly marked as checked and retained. The parent audit supplies the overall reading route, the distinction between the three uses of theta, and the elementary Gram/cancellation examples.

## What changes, and why

| Place | Finding | Concrete response |
| --- | --- | --- |
| Theta-lift primer, first seesaw | The opening assumes Schwartz functions, the Weil representation and dual pairs before giving a usable example. | Begin with a weighted finite matrix and its adjoint; distinguish this exchange from the specialised arithmetic seesaw. |
| Algebraic-forms primer | The finite tuple appears after the adelic description. | Lead with stabiliser-invariant coefficient vectors and a two-class norm calculation; the mass and dimension are visibly different. |
| First theta kernel | A differential jet is only made concrete in a later size question. | Put the factorial formula at the first kernel use and promote the existing minor example into a primer. |
| Pipeline note | Normalising constants arrive before the types of the three objects. | Name source tuple, intermediate automorphic form and terminal coefficient tuple first. |
| Second moment | The correlation formula is clear, but its natural scale needs a general finite-dimensional interpretation. | Derive the orbit-operator variance identity and explain why its full-orbit conclusion does not supply the economical selection. |
| Signed family height | The correct negative budget remains easy to confuse with ordinary nonnegative height. | Extract the existing ratio example into a short primer with the single multiplier (1/72). |
| Step 9 note | Exact cofactor percentages interrupt the decisive common-family cancellation. | Keep the cancellation and two-scale role in the note; retain the numbers in their existing questions. |
| Normaliser at (N) | The notation table calls (2mfb) the exponent of the normaliser, although the actual chosen error is general. | Identify (2mfb) as the available explicit witness and retain the ceiling of the chosen error. |
| Index glossary | Its warning about an infinite-sum equality in the adapted notation table is stale. | Locate that equality in the original paper; the adapted table and body already agree. |

Each critique's `fix` field is the one sentence that would have saved this reader. The detailed replacements are supplied in the appropriate reader arrays. The two TeX quotations occur exactly once in the pinned adapted master.

## Exact distinction at the level prime

The adapted notation table currently says:

> Since (b) is integral, the exponent (2mfb) of the normaliser at the level prime (N) is an integer.

Later in the same edition, the local proof carefully distinguishes an explicit allowable witness from the general normaliser. The chosen formal error is

`New.Data.divisibilityError := exists_err_gaugeLe_compositeLift.choose`

in `grh/src/New/Reduction/ShortAndEnough.lean`, lines 40–41. The exponent and rational factor are defined at lines 89–93. Since the gain at (N) is zero, the factor is

$$
 N^{-\lfloor-\mathrm{err}_N\rfloor}
 =N^{\lceil\mathrm{err}_N\rceil}.
$$

The exhibited local estimates permit (mathrm{err}_N=2mfb), which is integral. The pinned choice from existence is not identified with that witness. Theorem A's paragraph at adapted line 4515 already explains this correctly. The returned correction makes the notation table and glossary agree with that paragraph. It changes neither the allowed estimate nor the proof's error budget.

The exact calculation script checks both integral and nonintegral values: (0), (13/6), (8) and (51/10). This is a sign and rounding check; it does not evaluate the formal existence choice.

## Orbit variance derivation

This is the main new explanatory calculation. Let (G) act unitarily on a finite-dimensional Hermitian space (V), let (P:S\to V), and put (d=\dim S). Write (e_0) for the orthogonal projection onto the good target (V_0), of dimension (D>0). Assume (e_0) commutes with the group action, as in the edition. Define

$$
 M=\sum_{g\in G}\|P^*gP\|_{\mathrm{HS}}^2,
 \qquad A=\sum_{g\in G}gPP^*g^{-1}.
$$

Expanding the trace, using cyclicity, and grouping by (g^{-1}h), gives

$$
\begin{aligned}
 \|A\|_{\mathrm{HS}}^2
 &=\sum_{g,h\in G}
   \operatorname{tr}\bigl(gPP^*g^{-1}hPP^*h^{-1}\bigr)\\
 &=\sum_{g,h\in G}\|P^*g^{-1}hP\|_{\mathrm{HS}}^2
 =|G|M.
\end{aligned}
$$

Now compress to (V_0):

$$
 A_0=(e_0Ae_0)|_{V_0}
 =\sum_{g\in G}g(e_0P)(e_0P)^*g^{-1}|_{V_0}.
$$

Orthogonal compression is contractive for the Hilbert–Schmidt norm, hence

$$
 \|A_0\|_{\mathrm{HS}}^2\le |G|M.
$$

This is a statement about the complete orbit sum. It does not assert that each projected correlation term is smaller. The existing packet counterexample with (G=\{I,\operatorname{diag}(1,-1)\}), (P(1)=(1,1/4)), (e_0=\operatorname{diag}(1,0)) has the nonidentity summand increasing from (225/256) to (1). The whole sums are (257/128) and (2), respectively. The included script reproduces both facts exactly.

The projected source-energy bound, applied to the whole source, gives

$$
 \operatorname{tr}A_0
 =|G|\|e_0P\|_{\mathrm{HS}}^2
 \ge |G|(1-5b^{-4})d.
$$

The edition's mass-cancelled moment estimate is

$$
 DM\le|G|(1+9b^{-4})d^2.
$$

Set (C=DA_0/(|G|d)). Combining these two independent estimates gives

$$
 \frac{\|C\|_{\mathrm{HS}}^2}{D}\le1+9b^{-4},
 \qquad
 \frac{\operatorname{tr}C}{D}\ge1-5b^{-4}.
$$

Since (C) is positive self-adjoint,

$$
 \frac{\|C-I\|_{\mathrm{HS}}^2}{D}
 =\frac{\|C\|_{\mathrm{HS}}^2}{D}
   -\frac{2\operatorname{tr}C}{D}+1
 \le19b^{-4}.
$$

For (v\in V_0), positivity shows that (A_0v=0) exactly when (v) is orthogonal to every translated image (g(e_0P)(S)). Each such missing direction is an eigenvector of (C-I) with eigenvalue (-1). Therefore the span of all full-source translates misses at most (19Db^{-4}) dimensions.

This gives a clear reason for the scale (|G|d^2/D). In the ideal case that (P) is an isometry and the target is already good,

$$
 \frac{\|C-I\|_{\mathrm{HS}}^2}{D}
 =\frac{DM}{|G|d^2}-1.
$$

The balanced orbit has (C=I). Repeatedly using the same direction makes an eigenvalue too large and leaves another at zero, increasing the second moment.

### Why this does not replace Theorem B

All (|G|) translates can be far too expensive for the family index. Theorem B needs a set (T) satisfying a bound on (|T|\dim S), and it ultimately uses the ramified subspace (S\subset S_{\mathrm{full}}). The variance calculation supplies neither the economical selection nor the cost of that restriction. The existing greedy proof performs both jobs. Its subspace-wise energy hypothesis is stronger than the whole-source inequality used in the explanatory variance calculation.

The source estimates were checked at `SpanningTheorem.lean`, lines 251–264 and 288–303. The independent spreading theorem is `FewTranslates.lean`, lines 320–381. The displayed variance consequence is new reader exposition, not a new claimed Lean declaration.

## Jet and weighted-exchange calculations

For (F(z)=\sum_\alpha c_\alpha z^\alpha) and (P(z)=\sum_\alpha p_\alpha z^\alpha), the relevant operation is

$$
 P(\partial)F(0)=\sum_\alpha p_\alpha\alpha!c_\alpha.
$$

This is the bilinear formal operation in `Lib/GLn/SchurModule/Basic.lean`, lines 85–90. `Lib/Weil/Construction/ThetaJets.lean`, lines 88–114, defines the theta Taylor series with the reciprocal factorial and proves its cancellation under this operation. Lines 119–126 collect these derivatives into the Schur-jet matrix.

The script computes two exact examples. For (F=e^{2z+3w}) and (P=z^2w-zw^2), the result is (2\cdot6-2\cdot9=-6). For the minor operator (\partial_{11}\partial_{22}-\partial_{12}\partial_{21}) on (e^{2z_{11}+z_{12}+3z_{21}+4z_{22}}), it is (8-3=5). These expose the factorial convention without pretending to instantiate the automorphic coefficient representation.

The weighted seesaw example already in the packet is independently reproduced. With source weights ((1/2,1/3)), target weights ((1/2,1/4,1/6)), kernel

$$
 K=\begin{pmatrix}2&1\\-1&3\\4&-2\end{pmatrix},
 \quad f=(3,-2),\quad h=(1,2,-1),
$$

one obtains (Tf=(7/3,-7/2,22/3)), (T^*h=(-1/6,7/3)), and both weighted pairings equal (-65/36). This is a promotion and verification of existing reader material, not a new seesaw proof. The specialised theorem still needs the compatible data and uniform scalar.

## Primary sources and what they support

1. [Greenberg and Voight, *Lattice methods for algebraic modular forms on classical groups*, author version, Lemma 2.4, p. 5](https://jvoight.github.io/articles/orthohecke-240123.pdf). Evaluation identifies forms with the direct sum of stabiliser invariants. This supports the finite tuple primer. The two-class weights are an illustrative model, not an asserted arithmetic example.

2. [Ichino, *Theta lifting and Langlands functoriality*, ICM 2022, Sections 2.1 and 2.3, pp. 1873 and 1875](https://ems.press/content/book-chapter-files/33182?nt=1). The first passage defines theta lifting as an integral transform; the second exchanges an absolutely convergent double integral for compatible nested dual pairs. The weighted-matrix explanation is its elementary model. The source does not establish this packet's arithmetic specialisation.

3. [Mixon, Needham, Shonkwiler and Villar, *Three proofs of the Benedetto–Fickus theorem*, Proposition 1 and proof, author PDF p. 2](https://www.math.colostate.edu/~clayton/research/papers/BenedettoFickus.pdf). The frame-potential lower bound follows by expanding the squared distance of the frame operator from a scalar identity. This supports the literature analogy for the orbit variance, not the automorphic input estimates. The paper attributes that bound to Welch. [The bibliographic record](https://arxiv.org/abs/2112.02916) confirms the 2023 chapter and [published DOI](https://doi.org/10.1007/978-3-031-41130-4_14).

## Repairs already present and deliberately retained

The relevant Round 5 determinant, Theorems A–C and glossary/guide reports were read before formulating the critiques. The current edition already handles the following:

- The upper and lower estimates use one selected family, with (n\le D) and (h\ge0) giving the correct cancellation sign.
- The positive conjugate Gram determinant and a scalar conjugate of the Gram determinant are distinguished; the mixed inequality supplies the needed bound.
- Completion to a target basis is required for the determinant-ratio identity. The current rectangular counterexamples explain why a selected minor alone is insufficient.
- The one-lift comparison uses a compression when the comparison operator does not preserve the image.
- The product formula concerns a fixed untwisted completed determinant, while local twists and comparison ratios can vary.
- The complete (mathbb Q(i)) example displays all five charges, including the negative comparison budget.
- Projection can increase an individual correlation term; the complete group sum is what compression controls.
- The near-isometry condition is a source-energy bound on every subspace, with additive error; it need not bound every singular value individually.
- The projection-denominator example retains the module length and distinguishes it from a least scalar denominator.
- The prime-(N) proof itself already distinguishes the explicit witness from the existence-chosen normaliser.

No duplicate request to prove those repaired points has been returned. The rewritten primers bring selected examples closer to first use.

## Validation and files

`calculations/newcomer_linear_algebra.py` uses exact rational arithmetic from Python's standard library. Its output records successful checks for the weighted adjoint, derivative factorials, three orbit models, the projection counterexample, the negative signed budget and the ceiling convention. The script asserts the identities and prints `all exact checks passed` only on completion.

`calculations/newcomer_linear_algebra.command.txt` records the exact invocation, and `calculations/newcomer_linear_algebra.output.json` contains the complete output. The original packet's return checker reports `0 problems` for this component, including all reader links, anchors, hashes and quoted replacement locations. `calculations/determinant_component_validation.json` records those checks and unique quotation counts. No edition section is overwritten; this job returns proposed edits through `findings` as required.
