# A retained-rank bound of $1-20b^{-4}$ within the same translate budget

## Statement and scope

Assume the two estimates printed in Theorem B, with relative second-moment error $9b^{-4}$ and additive near-isometry error $5b^{-4}D_X$, together with

$$D\le |G|\deg\operatorname{mass}(E,r),\qquad \frac f{N-1}\le b^{-8},\qquad b\ge3.$$

There is a set of distinct translates $T\subset G$ such that

$$|T|D_X<5D\log(1+2b^2),\qquad
\dim\sum_{g\in T}g\mathfrak p(S)\ge(1-20b^{-4})D.$$

Since $\dim S\le D_X$, this also gives the translate budget stated in Theorem B. This is a written consequence of the existing inputs. No new compiled declaration is asserted. The earlier packet recorded a deficit $144b^{-4}+O(b^{-8}\log b)$ obtained by replacing both errors by $9b^{-4}$ and imposing a fixed multiplicative contraction threshold. Retaining the different errors and solving the resulting affine recurrence improves that consequence.

## The increment

Put $\epsilon_0=b^{-4}$. If the current span $F$ has missing proportion $\vartheta=1-\dim F/D$, the trace calculation in the paper gives a translate whose correlation with $F$ is at most

$$D_X\sqrt{(1-\vartheta)(1+9\epsilon_0)}.$$

On its preimage of $F$, the near-isometry lower bound costs at most $5\epsilon_0D_X$. Rank–nullity therefore gives an increment of at least

$$D_X\left(1-5\epsilon_0-\sqrt{(1-\vartheta)(1+9\epsilon_0)}\right).$$

The arithmetic–geometric mean inequality gives

$$\sqrt{(1-\vartheta)(1+9\epsilon_0)}
\le\frac{2-\vartheta+9\epsilon_0}{2},$$

so the increment is at least $D_X(\vartheta-19\epsilon_0)/2$. The number $19$ is $2\cdot5+9$.

## Solve the affine recurrence

Let $\alpha_*=D_X/(2D)$. The kernel argument already gives

$$D\ge(1-5\epsilon_0)D_X,$$

hence $0<\alpha_*\le[2(1-5\epsilon_0)]^{-1}<1$ for $b\ge3$. Also $19\epsilon_0<1$. Stop once $\vartheta\le19\epsilon_0+b^{-5}$. Prior to that point every increment is strictly positive, so each chosen translate is new. The missing proportions satisfy

$$\vartheta_{j+1}-19\epsilon_0\le
(1-\alpha_*)(\vartheta_j-19\epsilon_0).$$

Starting from $\vartheta_0=1$ and using $1-\alpha_*\le e^{-\alpha_*}$, at most

$$J=\left\lceil\frac{5\log b}{\alpha_*}\right\rceil$$

choices give

$$\vartheta_J\le19\epsilon_0+(1-19\epsilon_0)e^{-\alpha_*J}
\le19\epsilon_0+b^{-5}.$$

If the stopping condition is reached earlier, use that smaller set. The ceiling costs at most $D_X$ in $|T|D_X$, giving

$$\frac{|T|D_X}{D}\le
10\log b+\frac{D_X}{D}\le
K_b:=10\log b+(1-5b^{-4})^{-1}.$$

For $b\ge3$, $(1-5b^{-4})^{-1}<2<5\log2$. Thus

$$K_b<10\log b+5\log(2+b^{-2})=5\log(1+2b^2).$$

## Restrict the same translates to the ramified source

The quotient-space argument in Theorem B bounds the loss by

$$|T|(D_X-\dim S)
\le |T|D_X\frac f{N-1}
\le K_bb^{-8}D.$$

The set $T$ is the one already chosen. No second selection or change of source dimension is made. For $b\ge3$,

$$K_b<10\log b+2\le10(b-1)+2\le\frac{b^4}{2}.$$

The final inequality follows from $b^3\ge27$, so $b^4/2\ge(27/2)b>10b-8$. Consequently the final deficit is at most

$$19b^{-4}+b^{-5}+K_bb^{-8}
\le\left(19+\frac13+\frac12\right)b^{-4}
=\frac{119}{6}b^{-4}<20b^{-4}.$$

The stronger retained rank also reduces the completion allowance to

$$n'(2x_1^2b^2+b)\le D\left(40x_1^2/b^2+20/b^3\right).$$

This last inequality is an immediate consequence for the newly selected family. The original formal comparison keeps its original hypotheses and constant.

## Exact source locations

- Adapted edition: Section 13, Theorem B, items (1), (3), (4), and its final source-codimension paragraph; Section 8, equation `eq:Dbounds`.
- Pinned source: `proof/grh/src/New/Spanning/SecondMoment/SpanningTheorem.lean`, the near-isometry and second-moment theorems at lines 257–279.
- Pinned source: `proof/grh/src/New/Spanning/SecondMoment/FewTranslates.lean`, the existing greedy translate argument, with its different stopping rule.
- Arithmetic check: `calculations/arithmetic_checks.py`, exact boundary inequalities and 20 recurrence/ceiling sanity cases. These numerical cases supplement the proof above.
