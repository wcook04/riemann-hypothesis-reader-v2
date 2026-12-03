# What has been verified?

This reader follows Michael O. Rubinstein’s outline of the shorter Lean proof released by Luke Sernau and colleagues, based on the proof announced by Levent Alpöge with Claude. Rubinstein presents the argument in fifteen steps. Three arithmetic estimates for theta lifts, called A, B and C, do much of the work. His outline explains how they imply the required prime-sum bound and sketches their proofs. The short edition and its notes here are an independent adaptation. [Alpöge’s announcement](https://alpo.ge/remark.pdf) · [Rubinstein’s outline and reading guide](https://math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/)

## The formal result

For every Dirichlet character χ of every positive modulus, its L-function is nonzero when Re s > ½, apart from the pole at s = 1 for a principal character. The Lean statement leaves that point out of its domain. A second theorem says that every zero in the open strip 0 < Re s < 1 has real part ½. These statements cover imprimitive characters. The five exported results include Mathlib’s Riemann hypothesis for ζ and a version of the strip theorem for primitive characters. [Precise hypotheses in Statements.lean](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/Statements.lean) · [The five declarations in Main.lean](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/Main.lean)

Andrew Sutherland built the readable edition at commit `72fead10` using Lean 4.35.0, replayed all 803 modules through the kernel, and ran Comparator against the five challenge statements in a sandbox. The axiom report for each theorem lists propositional extensionality, classical choice and quotient soundness. The independent checkers accepted the exported proofs. These are Sutherland’s verification runs. The reader links to the declarations and explains their relationship to passages in the paper. [Verification report and build logs](https://math.mit.edu/~drew/shortgrh/) · [Axioms for all five theorems](https://math.mit.edu/~drew/shortgrh/readable-axioms.log) · [Readable-edition Comparator log](https://math.mit.edu/~drew/shortgrh/readable-lake-comparator-paranoid-remote.log)

## Why the choice of prime matters

The formal prime-sum bound holds for every positive multiple Q of 18480 and every prime d congruent to Q/2 − 1 modulo Q. For each $\varepsilon>0$ and sufficiently large real $y$, the centred remainder satisfies $R(y)\le y^{-1/2+\varepsilon}$. When ruling out a particular zero, the argument first fixes a box containing it, then chooses one prime for which *every* twist in the box is zero-free. Only then does it use the large-y threshold for that prime. To treat a character modulo q, the endpoint uses Q = 18480q. The choice and the threshold can therefore depend on the argument’s earlier parameters. [One-sided estimate and passage to the character’s modulus](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/grh/src/New/Reduction/OneSidedBound.lean#L196-L275)

## Sampling the prime remainder at fixed powers

The pointwise estimate above implies the sampled bounds by summation. The supplement explains how these bounds exclude zeros.

- Holtz’s fourth-power bound controls the continuous integral of the remainder. The supplement proves this directly using midpoint quadrature. [Fourth powers](../paper/Rubinstein-expansions.pdf#page=20)
- At fifth powers, cancellation over primes controls the difference between the sampled and continuous Mellin transforms. The two have the same poles and residues in $\operatorname{Re}s>1/2$. [Fifth powers](../paper/Rubinstein-expansions.pdf#page=21)
- For any fixed integer power, the explicit sum over zeros also gives a sufficient sampled bound. This argument controls the quadrature error using the real parts of the uncancelled poles. [Fixed-power criterion](../paper/Rubinstein-expansions.pdf#page=26)

The determinant comparison addresses the arithmetic input. Theorem C of the reading edition completes the short columns to a basis. Holtz’s comparison works on the selected span under a determinant identity. Her signed finite-place bound (A) is the arithmetic hypothesis of her Corollary 5.2. [Determinant comparison](../paper/Rubinstein-expansions.pdf#page=63) · [Holtz, Section 5](https://arxiv.org/html/2612.03144v1#S5)

## What the numerical examples settle

| Example | Result and scope |
| --- | --- |
| A zero-free box | For Q = 18480, d = 9239 and the box Re s ≥ ¾, \|Im s\| ≤ 1, interval certificates cover all 3840 twists. Conjugation reduces the calculation to 1952 orbits. Since 9239 is the first prime in the eligible progression, it is the least good prime for this box. |
| The finite remainder | For this same Q and d, √y \|R(y)\| < 23/200 throughout 10⁸ ≤ y ≤ 10¹³. Monotonicity of the weighted prime count bounds the variation between successive cutoffs on 4503 intervals. The proof of the [eventual bound](#why-the-choice-of-prime-matters) is separate. |
| Theta derivatives | At d = 9239 there are 2400 pairs formed by the ten inert primes p ≤ 71 and the even orders 2 through 480. The formula for multiples of p + 1 settles 124 of them. Of these, 118 are units and six have valuation one. The other 2276 still require the algebraic value of θ″(0) for the chosen CM lattice. |
| A large cofactor | The lemniscate example at derivative order 2001 leaves a 2196-digit composite integer after removing the forced prime part and the two known factors 8101 and 491594075114633. The residual integer is 1 modulo 4. Whether any of its prime divisors is 3 modulo 4 remains open. |

The release replay regenerated the contour enclosures for all 1952 orbits and recomputed the root-number comparison for all 3840 characters. The remainder sieve reproduced all 4504 cutoff records, with largest interval bound 0.114546501 (rounded upward). The theta count uses a factorial-valuation formula. Repeated differentiation of the lemniscate equation recovers the cofactor exactly, and a base-two Fermat witness establishes compositeness. [Certificate methods and replay instructions](../certificates/README.md) · [Exact arithmetic for the two open examples](../certificates/check_examples.py)
