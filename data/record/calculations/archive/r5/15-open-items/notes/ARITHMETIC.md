# Arithmetic return

## What this return settles

The shifted determinant at `a=501` has the inert prime factor **4091**, to exponent one. It is the least prime factor of the residual obtained after removing primes at most 3000. At `a=101` the residual has the split prime factor **12253**, also to exponent one; its least inert prime factor exceeds **100,000,000**. These assertions follow from exact reconstruction and exhaustive trial division, independently of the earlier decimal tables. ECM then isolated the inert prime **12,554,781,093,092,723** from the `a=101` residual. Its contribution is certified below, together with a second split factor.

The question about the 2196-digit residual of `C_2001` remains unresolved. The new search receipt identifies every completed curve and its parameters. A failed factor search gives no exclusion above the exact trial-division range.

The finite weighted Gram identity and the finite ultrametric and factorial lemmas have been checked with pinned Lean 4.35.0 and Mathlib revision `56a005855ea17e0b0958f73ec801ae140b0a1679`, under the project's options. `WeightedGram.lean` contains two checked declarations and `DominantCoefficient.lean` four; their complete `#print axioms` receipts contain no `sorryAx`. The all-size Hankel identity, its denominator criterion, the shifted power of two, and the final theta coefficient assembly have separate Lean targets with explicit admitted proofs. Successful elaboration of such a target would check its statement, not prove it. Per-file commands, output and compile JSON distinguish these statuses.

## 1. The cofactor at order 2001

The differential recurrence reconstructs the signed derivative `A_2001` exactly, with 5203 decimal digits. It verifies `v_2(A_2001)=1000` and the 155 forced inert valuations, removes the two known split primes 8101 and 491594075114633, and reproduces the 2196-digit residual with decimal SHA-256

`2a22b7b468b54ab7cffd17507664692c37600fd753d8d2feb57a5bf264b05d54`.

The sieve checks all 5,761,455 primes at most 100,000,000 and finds no divisor. This reproduces the stronger input claim about the preceding cofactor `C_*`; it is not a new factor-size bound. The residual is composite, as witnessed by its exact base-2 Fermat residue being different from 1.

Two kinds of finite certificates settle the splitting question:

1. An exact divisor `D` with `D ≡ 3 mod 4` proves that an inert prime occurs. The divisor itself need not be prime.
2. An integer `x` with `x²+1 ≡ 0 mod C**` proves that every prime divisor of the odd residual is `1 mod 4`. Indeed, modulo any prime divisor, `x` has multiplicative order four. Conversely, if all prime divisors are `1 mod 4`, roots of minus one exist at every prime power and combine by the Chinese remainder theorem.

Finding a split factor leaves the same question for the quotient. For example, 65 has only split factors, while 5·3·7 has a split factor and also inert factors; both contain the split prime 5. Thus the instruction in `ROUND-4.md` that either residue class of an ECM factor settles the question must be replaced by the two certificate conditions above. A split factor alone is not a negative certificate.

The FLINT ECM interface and the interpretation of its return values were verified against its official documentation. Its output may be composite, so the factor ledger separately proves primality where it calls a factor prime. The failed curves give no probabilistic or deterministic absence claim. The source's suggested campaign of roughly 2400 curves at `B1=3,000,000` was not executed. The concrete result is 12 additional completed curves at `B1=50,000`, `B2=5,000,000`, with first seeds 202612011513 through 202612011524 and second seed 139. Eleven were retained before an environment restart; the final curve was resumed separately. All returned no factor. The receipts are `ecm_round5.json` and `ecm_round5_resumed.json`; the earlier packet had ten completed curves on this same residual, so the combined total is 22 at these bounds.

## 2. Two shifted determinants

Write

$$D_{s,\ell}=\det(A_{4\ell+1+4i+4j})_{0\le i,j<s},\qquad
Q_a=\frac{D_{8,(a-1)/4}}{\prod_{p\le3000}p^{v_p(D_{8,(a-1)/4})}}.$$

The script computes the derivatives by two independent recurrences through order 637, then uses fraction-free elimination with every division checked. It reproduces the exact determinants at `a=5,101,501` and the hashes of both residuals.

Exhaustive division through `10^8` gives

$$Q_{101}=12253\,R_{101},\qquad Q_{501}=4091\,R_{501},$$

where the displayed factors each have exponent one and neither quotient has a prime factor at most `10^8`. Here `12253 ≡ 1 mod 4`, `R_101 ≡ 3 mod 4`, `4091 ≡ 3 mod 4`, and `R_501 ≡ 1 mod 4`. Consequently:

- 4091 is the least prime factor of `Q_501`, and hence its least inert prime factor.
- `Q_101` has an inert prime factor exceeding `10^8`. The congruence provides existence even before a prime is isolated.
- No conclusion about the splitting types of `R_501` follows from its residue 1 modulo 4.

After removing 12253, the second ECM curve found the split prime 15503691064220753. Five further curves on its quotient found the inert prime 12554781093092723. Exact division gives

$$Q_{101}=12253\cdot15503691064220753\cdot12554781093092723\cdot R_{101},$$

where every displayed prime occurs once and `R_101` has 450 digits and is 1 modulo four. Complete-factorisation Lucas certificates, recursively verified using only integer powers and gcds, establish all four new primes in the two examples. There are 32 nodes in the combined prime-certificate tree.

The inert factor at `a=101` adds

$$2\log(12554781093092723)\in[74.137755903066638191,\,74.137755903066638192]$$

to the logarithm of the squared determinant. The factor 4091 at `a=501` adds

$$2\log4091\in[16.633089435858797130,\,16.633089435858797131].$$

The resulting known inert shares are enclosed in `[50.401340837840718328,50.401340837840718329]` percent and `[51.580900347745080801,51.580900347745080802]` percent. The log verifier uses 192-bit dyadic intervals and an explicit positive tail bound for the atanh series. The residuals are not fully factored, so these are lower bounds for the total inert share.

The factors are attached to the exact determinant residuals; they are not factors of `C_2001`.

### All shifts have an exact power of two

Put

$$\mu_k=(-1)^k A_{4k+1},\quad \nu_k=\mu_k/4^k,\quad
\gamma_h=h^2(4h^2-1),\quad \lambda_j=\gamma_{2j-1}\gamma_{2j}.$$

The path recurrence makes each `ν_k` an integer. Pairing consecutive path steps gives a tridiagonal matrix `T` with

$$T_{j,j}=\gamma_{2j}+\gamma_{2j+1},\qquad
T_{j+1,j}=1,\qquad T_{j-1,j}=\lambda_j,$$

and `ν_k=(T^k)_{0,0}`. Every coefficient needed below involves finitely many paths. In particular a truncation of size `s+ℓ` suffices for the leading `s×s` block of `T^ℓ`.

Let `h_0=1`, `h_j=λ_1⋯λ_j`, and use the diagonal pairing `⟨e_i,e_j⟩=δ_ij h_i`. The matrix `T` is self-adjoint for this pairing. The monic polynomials defined by

$$P_0=1,\quad P_1=x-T_{0,0},\quad
P_{j+1}=(x-T_{j,j})P_j-\lambda_jP_{j-1}$$

satisfy `P_j(T)e_0=e_j`. The change from monomials to the `P_j` has determinant one. Therefore

$$\det(\nu_{\ell+i+j})_{i,j<s}
=\left(\prod_{j=1}^{s-1}\lambda_j^{s-j}\right)
\det\big((T^\ell)_{i,j}\big)_{i,j<s}.$$

This is the leading block of the power of the full matrix; replacing it by the power of its leading block would be wrong for positive shifts. The argument is a specialised instance of the monic-polynomial and moment method described by Krattenthaler, *Advanced determinant calculus*, §2.7, Theorems 11–13, printed pp. 20–21. The specialised coefficients and modular calculation are explicit here.

For odd `h`, `γ_h ≡ 3 mod 4`; for even `h`, `γ_h ≡ 0 mod 4`. Hence

$$T\equiv3I+S\pmod4,$$

where `S` is the lower shift. The leading block of `T^ℓ` is lower triangular modulo four, with determinant `3^{sℓ}` modulo four. It is therefore odd. Since

$$v_2(\lambda_j)=2+2v_2(j),$$

and extracting `4^{ℓ+i+j}` contributes `2sℓ+2s(s-1)` to the valuation, one obtains

$$v_2(D_{s,\ell})=2s\ell+3s(s-1)+2\sum_{j=1}^{s-1}(s-j)v_2(j).$$

The odd part of every `λ_j` is 1 modulo four. Reinstating the sign `(-1)^{sℓ}` gives the further congruence

$$D_{s,\ell}/2^{v_2(D_{s,\ell})}\equiv1\pmod4.$$

At `s=8` the exponent is `16ℓ+200`, giving 216, 600 and 2200 at the three shifts. The exact script checks 84 pairs, `1≤s≤12` and `ℓ∈{0,1,2,3,5,25,125}`. Those checks test the implementation; the preceding calculation proves the formula for every size and shift.

### The factorial metric and denominator

For every square rational matrix `X` and integer degrees `n_j`,

$$\det\big(X\operatorname{diag}(1/n_j!)X^{\mathsf T}\big)
=\frac{(\det X)^2}{\prod_jn_j!}.$$

Determinant multiplicativity proves this without an independence hypothesis. The complete Lean proof is `WeightedGram.lean`.

For shift one, the path vectors have highest coordinates `1,3,…,2s-1`, giving

$$D_{s,1}=(-1)^s\prod_{i=0}^{s-1}(4i+2)!\,(4i+3)!.$$

Each prime factor is at most `4s-1`. In the squared product divided by `∏(4i+5)!`, all possible denominator factors except the final `4s+1` cancel. The integer `4s` divides `(4s-2)!` for `s≥2`; if `4s+1` is composite, it divides `(4s-1)!`. If it is prime, it occurs once in the final denominator and does not divide any numerator. The remaining case `s=1` is `H=6/5`. Thus the reduced denominator is `4s+1` exactly when that number is prime, and is 1 otherwise. The supplied source states this theorem with its actual recurrence-defined sequence and checks the finite instances through `s=20`; completing its all-size Lean proof remains an explicit target.

## 3. Exact theta valuations at every multiple

The canonical exponent in `New.Derivatives.FormalGroup.Exponent` has three properties at an inert prime: its coefficients are integral, its coefficients below degree `r=p+1` vanish exactly, and its coefficient in degree `r` is a unit. The normal form is

$$\theta(\varpi z)=W(z)\exp(c\Xi(z)),\qquad
v_p(\varpi)=\frac1{p^2-1},\quad c=\varpi^{p+1}/p,$$

with integral `W` and `W(0)=1`. Since `p` is odd, `v_p(c)=1/(p-1)-1<0`.

In degree `mr`, only the exponential powers `0≤j≤m` contribute. The `j=m` coefficient is `c^m ξ^m/m!`, where `ξ=[z^r]Ξ` is a unit. For `j<m` the integral remaining factor shows that its valuation is at least `jv_p(c)-v_p(j!)`. Its difference from the candidate least valuation is

$$(j-m)v_p(c)+v_p(m!)-v_p(j!)>0.$$

Thus there is one term of strictly least valuation, even when `m≥p` and `m!` is not a unit. Higher exponent coefficients cannot create a competing term. Removing the scale and multiplying by `(mr)!` yields

$$v_p\big(\theta^{(m(p+1))}(0)\big)
=v_p((m(p+1))!)-m-v_p(m!).$$

The arithmetic can also be written

$$v_p((m(p+1))!)-m-v_p(m!)
=v_p(m!)+v_p\binom{(p+1)m}{m}.$$

This makes nonnegativity explicit and proves that the derivative is a unit exactly when `0≤m<p`: in the initial block the valuation is zero, while for `m≥p` the summand `v_p(m!)` is positive. The coefficient proof is valid at `m=0`, with the constant term 1.

`DominantCoefficient.lean` isolates the finite strict-maximum norm lemma and exact factorial arithmetic. `ThetaValuationTargets.lean` preserves the full quantifiers over the pinned CM lattice, inert prime, p-adic place and every `m`. Its missing operations are coefficient extraction for the formal exponential and assembly with the permitted canonical scale. These are named proof obligations, not extra arithmetic assumptions.

The arithmetic script checks the factorial and binomial identity and the unit range for 9,519 pairs, using every odd prime at most 71 and every `0≤m≤500`. These checks concern the factorial expression; they do not substitute for evaluation of an unnormalised theta model.

## 4. The discriminant-9239 percentage

The exact enumeration gives class number 139 and the ten inert primes

$$19,23,29,31,41,47,59,61,67,71.$$

For odd orders `1≤n≤241` there are 1210 prime-order pairs. The order-three derivative vanishes identically, producing ten zero cases. The weighted polynomial argument already in the edition shows that it is the only zero odd derivative through order 1667: the nonzero polynomial in the CM `j`-invariant has degree at most `⌊(n-1)/12⌋<139`. Sutherland's *Ring class fields and the CM method*, Corollary 21.2, printed p. 4, gives the irreducibility and degree statement used here.

The equality proportion requires a specified model and differential. If the lattice is multiplied by `c`, then

$$t_{c\Lambda}^{(n)}(0)=c^{1-n}t_\Lambda^{(n)}(0),$$

so the valuation changes by `(1-n)v_p(c)`. Knowing the `j`-invariant does not specify that scalar. A reproducible input must give the algebraic model, its invariant differential and relation to the paper's `wp''(t_0)=2` normalisation, the prime ideals and their local valuation normalisations, and the aggregation rule. A minimum over places and a degree-weighted average can yield different equality counts.

The proposed correction retires the percentage from the mathematical exposition while retaining the precise sample, the proved zero set and the required data. This does not turn any of the arithmetically possible rounded counts 1169/1210, 1159/1200 or 957/991 into measured values.

## Sources and reproducibility

- Pinned `Exponent.lean`: canonical exponent definition lines 191–205; integral factorisation lines 240–252; exact vanishing lines 392–400; integral canonical exponent lines 417 onward; unit coefficient lines 566–588; normal form lines 693–709.
- C. Krattenthaler, *Advanced determinant calculus*, §2.7, Theorems 11–13, printed pp. 20–21: https://www.mat.univie.ac.at/~slc/s/s42kratt.pdf . Primary text inspected.
- A. V. Sutherland, *Ring class fields and the CM method*, Lecture 21 (2023), Corollary 21.2, printed p. 4: https://math.mit.edu/classes/18.783/2023/LectureNotes21.pdf . Primary text inspected.
- FLINT, `fmpz_factor_ecm`, function signature and return values: https://flintlib.org/doc/fmpz_factor/fmpz_factor_ecm.html . Official documentation inspected.

The scripts retain the input hashes, commands, exact factors, primality witnesses, finite ranges and outputs. Mathematical all-size proofs, executable exact computations and Lean status are recorded separately.
