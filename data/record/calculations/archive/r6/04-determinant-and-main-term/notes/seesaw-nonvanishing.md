# A common nonzero source for the selected seesaw

## Result and quantifiers

Fix admissible data at sufficiently large scale, and use the Bessel functional and archimedean point selected for Theorem B. Let $S$ be the ramified source space and $\mathcal P:S\to\mathcal A_0$ the unprojected Poincaré map. Then

$$
\exists\varphi\in S\quad \mathcal P\varphi\ne0
\quad\text{and}\quad
\forall\xi\text{ $m$-fold},\quad
\Theta_\xi\mathcal P\varphi\ne0.
$$

For the scalar supplied by the seesaw theorem and any finite coefficient data witnessing its identity, the same source also satisfies $\mathcal L_\xi\varphi\ne0$ for every $m$-fold twist. Thus the existential seesaw has nonzero content for the actual data used in the dimension argument. The source is chosen before the twist.

This conclusion concerns admissible large-rank data. It does not give coordinates for the source, a value of the unfolding constant or a numerical two-lift example.

## Proof

Write $d_T$ for the dimension of the good target forms. Theorem B gives $d_T>0$ and a finite set $T$ of elements of the finite level group such that

$$
\dim\sum_{s\in T}\operatorname{im}(s\mathfrak p)
\ge (1-4/b^2)d_T>0.
$$

Here $b>2$ at the stated large scale, and

$$
\mathfrak p=c_Bc_{\mathrm{ss}}^{-1}|G|e_0\mathcal P|_S.
$$

If $\mathcal P|_S=0$, every term in the sum is zero, contradicting its positive dimension. Choose $\varphi\in S$ with $\mathcal P\varphi\ne0$.

The injectivity result for the lower chain has domain the entire space of principal-level forms on $Y_0$. In particular it applies directly to $\mathcal P\varphi$, before the good projection. The same nonzero image therefore survives every $m$-fold twist. Forgetting the target level subtype gives the lower-chain map in the seesaw equation. As subtype inclusion is injective, this passage preserves nonvanishing. The equality

$$
\Theta_\xi\mathcal P\varphi=c_{\mathrm{ss}}\mathcal L_\xi\varphi
$$

then forces $\mathcal L_\xi\varphi\ne0$.

No equivariance argument that attempts to invert the good projector is needed. The projector can have a kernel; only the positive span of its translated images is used.

## The zero branch of the scalar construction

The proof first obtains a common unfolding scalar $c_0$, and then a scalar $C$ expressing the unfolded tensor in translates of the integral vacuum. Put $d=H_M^{2m}$. Its final rescaling uses the reciprocal unit of $c_0C/d$ when that number is nonzero, and the unit $1$ otherwise. The returned scalar is its inverse.

If $c_0=0$, the unfolded lower map is zero. If $C=0$, the admissible-combination expression for the unfolded tensor is a finite sum of zero tensors, so the unfolded lower map is again zero. Consequently $c_0C=0$ would make every lower map vanish. The trivial twist is $m$-fold, since its support is empty. Its nonzero lower output from the preceding proof excludes this case. For the selected Bessel data,

$$
c_0C\ne0,\qquad c_{\mathrm{ss}}=c_0C/H_M^{2m}.
$$

The general theorem permits arbitrary Bessel functionals, including zero. Its zero branch remains necessary at that generality.

## Actual pinned source statements read

All paths below are relative to `sources/proof/grh/src`, revision `72fead102f663d5c7a407964a13dc0cf9d977207`.

| Source | Lines | Statement used |
|---|---:|---|
| `New/Reduction/ShortAndEnough.lean` | 164–186 | `seesawConst`, `scaledInclusion`, `projectedPoincare`, and `normalizedPoincare` define the common scalar and projected maps. |
| Same file | 191–205 | `coe_normalizedPoincare` identifies the translated normalised map. |
| Same file | 448–453 | `enough_forms` states positive target dimension and the lower bound on the span of translated ramified images. |
| `New/Determinant/Chain/ChainNorms.lean` | 794–804 | `lowerChainAtLevel_injective` holds for every `MFoldTwist`; its domain is all principal-level forms. |
| `New/UpperBound/Size/ArchimedeanSize.lean` | 469–473 | `coe_lowerChainAtLevel_apply` identifies the underlying algebraic form with the lower chain. |
| `New/UpperBound/Seesaw/SeesawIdentity.lean` | 540–581 | `exists_lowerChainUpTo_poincareAt_eq` supplies the unfolding scalar and equality. |
| Same file | 584–611 | `exists_isAdmissibleCombination_seesawDatum` supplies the common vacuum scalar. |
| Same file | 624–660 | `seesaw_identity` states the full quantifier order and performs the scalar rescaling. |
| `New/UpperBound/Seesaw/AdmissibleCombinations.lean` | 647–668 | `normUnit_smul` shows how the zero-product branch is represented by the zero admissible combination. |

## Formal verification scope

`calculations/seesaw_nonzero.lean` compiles four independent linear-algebra statements:

1. A positive-dimensional span of postcomposed images forces the original map to be nonzero.
2. One nonzero input for a linear map survives a whole family of injective linear maps, including varying target spaces.
3. A scalar identity transfers nonvanishing to the other output.
4. A nonzero output excludes a zero scalar.

The exact successful invocation, source hash, environment, exit code and dependency versions are in `calculations/seesaw_nonzero.compile.json`; the `#print axioms` output is in `calculations/seesaw_nonzero.output.txt`. It contains only `propext`, `Classical.choice` and `Quot.sound`, with no `sorryAx`. The command exited 0. These statements use the pinned Mathlib revision `56a005855ea17e0b0958f73ec801ae140b0a1679` and Lean `4.35.0`.

The file does not import the project's unbuilt `New` modules. The project application above is a paper deduction from the displayed, inspected source statements. No successful elaboration of a wrapper importing the full project is claimed. Earlier full-Mathlib and oversized-import attempts failed; the successful receipt belongs to the final, minimal-import source hash.
