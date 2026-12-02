# Steps 11–13: calculations and source receipt

The annotations use the original paper v1.5.7 and the supplied Lean revision `72fead102f663d5c7a407964a13dc0cf9d977207`. All source paths below are relative to `grh/src/` in that revision. This work reads the supplied formal source and runs finite-dimensional calculations; it does not report a new Lean compilation or formal verification of the added examples.

## Full-group moment under projection

This is an **added elementary derivation**. The formal proof uses the unprojected second moment directly and applies the projection on the preimage of the current target subspace. The following calculation gives an additional explanation of why averaging over the complete finite group repairs the failure of a termwise comparison.

Let $S,T$ be finite-dimensional complex inner product spaces, $P:S\to T$ linear, and $G$ a finite group acting on $T$ by unitary operators $U_g$. Let $e:T\to T$ satisfy

$$e=e^*=e^2,\qquad eU_g=U_ge\quad(g\in G).$$

Define the **unnormalised sum** and the orbit operator by

$$M(P)=\sum_{g\in G}\|P^*U_gP\|_{\mathrm{HS}}^2,
\qquad A=\sum_{g\in G}U_gPP^*U_g^{-1}.$$

Write $Q=PP^*$. Unitarity gives $U_g^{-1}=U_g^*$ and makes $A$ self-adjoint. In the double sum below set $k=g^{-1}h$. Each $k$ occurs for $|G|$ pairs $(g,h)$. Cyclicity of trace and the identity $\operatorname{tr}_T(PBP^*)=\operatorname{tr}_S(BP^*P)$ give

$$\begin{aligned}
\|A\|_{\mathrm{HS}}^2
&=\sum_{g,h}\operatorname{tr}_T(U_gQU_g^*U_hQU_h^*)\\
&=|G|\sum_k\operatorname{tr}_T(QU_kQU_k^*)\\
&=|G|\sum_k\operatorname{tr}_S\bigl((P^*U_kP)(P^*U_kP)^*\bigr)\\
&=|G|M(P).
\end{aligned}$$

Commutation with $e$ gives the orbit operator for the projected map:

$$A_{eP}=\sum_g U_gePP^*eU_g^*=eAe.$$

Relative to the orthogonal splitting $T=eT\oplus(1-e)T$, the compression $eAe$ retains only one diagonal block. Its squared Hilbert–Schmidt norm is therefore at most the sum of the squared norms of all four blocks of $A$. Consequently

$$M(eP)=\frac{\|eAe\|_{\mathrm{HS}}^2}{|G|}
\le\frac{\|A\|_{\mathrm{HS}}^2}{|G|}=M(P).$$

If one instead defines the group average $\overline M(P)=M(P)/|G|$, the corresponding identity has denominator $|G|^2$. The reader question consistently uses the unnormalised sum.

### The hypotheses in the arithmetic application

In [the pinned spanning theorem](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Spanning/SecondMoment/SpanningTheorem.lean#L339-L364), lines 342–343 prove that the representation of the finite group preserves the inner product. Lines 344–345 prove that every group element commutes with the represented good-type idempotent. Line 360 makes that idempotent a symmetric projection. Thus the three assumptions above hold for $e=e_0$.

The formal route appears in [the preimage argument](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Spanning/SecondMoment/FewTranslates.lean#L320-L381). It retains the unprojected moment in its hypothesis, finds a translate with small overlap and applies the near-isometry to the preimage of the current span. This proof does not require a separate lemma asserting $M(eP)\le M(P)$.

### Why the existing termwise counterexample stays

Take $G=\{I,\operatorname{diag}(1,-1)\}$, $Pz=(z,z/4)$ and $e=\operatorname{diag}(1,0)$. The two unprojected summands are $289/256$ and $225/256$. Both projected summands are $1$. The nonidentity summand increases, but the complete sum decreases from $257/128$ to $2$. These values and both orbit-sum identities are checked with exact rational arithmetic in the supplied script, output key `projection_before_or_after_summing`.

Paper evidence: p. 39, `paper/rh-outline.tex:1223-1227` for the unprojected moment; p. 40, lines 1229–1234 for the orbit-sum identity and spreading paragraph. The current display title refers to projected translates although the displayed map is unprojected. The correction finding changes only that title; the current note already makes the mathematical distinction correctly.

## The two source conditions at $N$

The **ramified complex source space** is

$$S=\bigcap_{w\mid\pi_N}\ker\left(1+T_w+\cdots+T_w^{N-2}\right)
=\operatorname{im}\prod_{w\mid\pi_N}(1-T_w).$$

Here $T_w^{N-1}=1$. The sum is the unnormalised projection onto the $T_w$-invariant vectors. Because the local scalar operators commute, the intersection is the image of the product of differences. This restriction loses complex dimension. The source proves a loss of at most the fraction $f/(N-1)\le b^{-8}$.

The separate **local integrality condition** restricts the integral source module so that the appropriate power of the local operator at $N$ has integral values. Its colength measures the exponent of $N$ in a determinant divisor; the logarithmic cost multiplies this exponent by $\log N$. For example, $p^2\mathbb Z_p e_1+p^3\mathbb Z_p e_2$ has full rational rank two and colength five in $\mathbb Z_p^2$. This distinction separates the rank loss charged to Theorem B from the local index cost charged to Theorem A(b).

Source evidence:

- `New/UpperBound/Size/ShortColumns.lean:735-761`: finite-order scalar translations, the ramified subspace and its image description.
- The same file, lines 942–957: the dimension bound and $f/(N-1)\le b^{-8}$.
- `New/UpperBound/Divisibility/ColengthAtLevel.lean:248-288`: the integral submodule and the exponent bound $e\le mfb\dim S_{\mathrm{full}}$ for its determinant divisor.
- `New/Reduction/ShortAndEnough.lean:410-441`: restriction of the chosen translates from the full source to the ramified source.
- Paper p. 36, lines 1109–1113; p. 39, line 1206; p. 40, line 1234.

The exact four-cycle calculation gives a three-dimensional zero-average subspace in dimension four. Two independent four-cycles give dimension nine in dimension sixteen. This illustrates the kernel/image description; it is not numerical instantiation of the arithmetic parameters. The script also checks the paper's $p=5$ matrix example: determinant five and transformed vector $(10,5)$.

## How the upper level window enters the moment comparison

Set $L=\log b$ and

$$\lambda=m\log\bar\kappa+(m-1)G_0-\frac{15}{2}L.$$

The exact source window is $\lambda\le\log N\le\lambda+\sqrt L$. The intermediate ratio of the main and identity contributions to the second moment is

$$\mathcal R_N=\frac{d_B(N^k-1)^f\operatorname{mass}(E,k)}
{\deg\operatorname{mass}(E,r)|\overline U|}.$$

For $N\ge2$ and $k\ge1$, the elementary estimate $-\log(1-t)\le2t$ for $0\le t\le1/2$ gives

$$0\le -f\log(1-N^{-k})\le\frac{2f}{N}.$$

Therefore

$$-\frac{2f}{N}\le f\log(N^k-1)-fk\lambda\le fk\sqrt L,$$

and in particular the absolute displacement is at most $fk\sqrt L+2f/N$. After combining this with the degree and mass estimates, the source proves

$$\left|\log\mathcal R_N-\left[fk\left(\log M-\frac{15}{2}L\right)
+\log\bigl(d_B((k-1)!)^f\bigr)\right]\right|\le\frac{fkL}{4},$$

then $b^{11kf}\le\mathcal R_N\le(M/b^6)^{kf}$. This allowance belongs to an intermediate scale comparison. The much smaller factor $1+9/b^4$ is the eventual correlation estimate after the unfolding estimates have been completed.

Source evidence: `New/Spanning/Unfolding/FillingAdmissible.lean:599-722`, with the ratio at 604–621, the level-window and logarithm estimates at 649–656, the aggregate allowance at 671–687, and the final interval at 692–722. The level itself is fixed in `New/Reduction/Data/LevelAndTwists.lean:198-231`. Paper p. 38, lines 1173–1182.

## Evidence for the nine revised notes

| Anchor | Paper evidence | Pinned formal evidence |
| --- | --- | --- |
| `step:11` | pp. 25–26, lines 780–810; pp. 35–36, lines 1093–1115 | `New/UpperBound/Objects/PoincareMap.lean:145-202`; `New/UpperBound/Seesaw/SeesawIdentity.lean:612-660` |
| `passage:seesaw-comparison` | p. 36, lines 1109–1115 | `New/UpperBound/Objects/Columns.lean:672-695, 779-784` |
| `eq:normalizedP` | pp. 35–36, lines 1101–1106 | `New/Reduction/ShortAndEnough.lean:168-204`; `New/UpperBound/Objects/LabelsAndIndexTypes.lean:348-399` |
| `eq:seesaw` | p. 36, lines 1108–1115 | `New/UpperBound/Seesaw/SeesawIdentity.lean:612-660` |
| `eq:hmain` | p. 36, lines 1121–1129 | `New/UpperBound/Size/ArchimedeanSize.lean:169-215`; `New/Reduction/PrimeSums.lean:285-295` |
| `eq:Abudget` | p. 37, lines 1139–1172 | `New/UpperBound/Size/ArchimedeanSize.lean:169-183`; `New/Reduction/ShortAndEnough.lean:254-286` |
| `eq:logN` | p. 38, lines 1173–1182 | `New/Reduction/Data/LevelAndTwists.lean:198-231`; `New/Spanning/Unfolding/FillingAdmissible.lean:599-722` |
| `eq:rampmin` | pp. 38–39, lines 1196–1200 | `New/Derivatives/Divisibility/NullFrames.lean:38-99` |
| `passage:second-moment` | pp. 39–40, lines 1223–1236 | `New/Spanning/SecondMoment/FewTranslates.lean:149-158, 320-429`; `New/Reduction/ShortAndEnough.lean:410-441` |

The Schur-derivative question uses matrix variables, so the displayed minor differential operator is not an alternating combination of two identical commuting mixed derivatives. Its direct source is `Lib/Weil/Construction/ThetaJets.lean:119-126`, together with the Schur polynomial matrix in `Lib/GLn/SchurModule/Basic.lean:332-356`. The row-length norm charge is in `New/UpperBound/Size/ArchimedeanSize.lean:187-231`.

## Primary-literature access receipt

Accessed on 1 December 2026.

| Primary work and URL | Exact passage inspected | Access outcome and use |
| --- | --- | --- |
| Gan, Qiu and Takeda, *The regularized Siegel-Weil formula (the second term identity) and the Rallis inner product formula*, [arXiv:1207.4709v3](https://arxiv.org/pdf/1207.4709v3) | §1.1, p. 1; §1.3, equation (1.1), p. 2; §§1.4–1.5, pp. 2–3 | Full PDF retrieved and these passages read. Equation (1.1) exchanges the orders of theta integration. The following discussion explains the need to justify that interchange and the role of convergence and regularisation. This supports the revised classical-seesaw question. |
| Stephen S. Kudla, *Seesaw dual reductive pairs*, 1984, [EPFL scan](https://wiki.epfl.ch/waldspurger/documents/1984%20kudla.pdf) and [alternate scan](https://wiki.epfl.ch/tan/documents/1984%20kudla-1.pdf) | Indexed opening, pp. 244–245, introducing seesaw pairs and §1 | Search returned the indexed primary text. Direct PDF retrieval timed out for both copies. The receipt claims inspection of that opening only. The detailed integral interchange in the revised question is supported by the retrieved GQT PDF and the supplied paper/source. |

The additional local reading obstacles recorded during the review in `RETURN.json` concern first use of the Poincaré map and ramification, argument restriction versus branching of polynomial values, the factors of the normalised map, fractional valuation congruences, and the passage from a second-moment estimate to rank. The correction finding concerns the title of the second-moment display, not a new assertion of a gap in the proof.
