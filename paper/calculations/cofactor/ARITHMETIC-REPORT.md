# Appendix arithmetic: two open splitting questions settled

## Certified new factors

The original residuals retain their meanings: `R101` has 450 digits and `R501` has 3401 digits. Exact integer reconstruction gives

\[
R_{101}=786277963901964499363\,S_{101},\qquad
R_{501}=362018359\,S_{501}.
\]

Both displayed factors are prime, are congruent to 3 modulo 4, and occur to exponent one in the residual and the full determinant. Thus both original residuals have an inert prime divisor. The quotients `S101` and `S501` have 429 and 3392 digits and are both 3 modulo 4. Each quotient therefore has a further inert prime divisor, distinct from the displayed prime. Every prime divisor of either quotient exceeds 100,000,000.

Two additional split primes were found in `S501`, each to exponent one:

\[
S_{501}=2075572333\cdot759486826966031641\cdot T_{501}.
\]

The final quotient `T501` has 3365 digits and is still 3 modulo 4. The first two displayed factorizations are sufficient for the mathematical conclusion and keep the appendix readable; the complete known-factor ledger retains the split primes.

### Primality certificates

The complete-factorisation Lucas certificates use base 2 for the 21-digit inert prime and base 6 for the 9-digit inert prime:

\[
\begin{aligned}
786277963901964499363-1
 &=2\cdot3^3\cdot10739\cdot13249\cdot102337641073,\\
362018359-1&=2\cdot3^2\cdot13\cdot89\cdot17383.
\end{aligned}
\]

Every prime on the right has its own recursive certificate. The verifier checks the product, the congruence `a^(N−1)=1 mod N`, and `gcd(a^((N−1)/q)−1,N)=1` for every distinct certified prime `q | N−1`. For any prime divisor `l` of `N`, these gcd conditions force the order of `a mod l` to contain every prime-power factor of `N−1`. Thus `N−1` divides `l−1`, forcing `l=N`. This proves primality. The two smaller new primes also pass direct trial division through their integer square roots.

The new tree has 42 nodes. It additionally certifies the split primes 2075572333 and 759486826966031641, the existing scalar factors 8101 and 491594075114633, and the boundary primes 100000007 and 10000000019. The earlier 32-node tree is independently replayed as well.

## Inert shares

Let `P_a` be the percentage of `log(det X)^2` supplied by all inert prime factors at shift `a`, and let `K_a` be the percentage supplied by the explicitly identified inert factors. Rational logarithm intervals give:

| Shift | Earlier explicit percentage | New explicit percentage `K_a` | Rigorous total lower bound |
| ---: | ---: | ---: | ---: |
| 101 | 50.40134083784071832810… | 51.83676111687931031235… | `P_101 > 52.38632061%` |
| 501 | 51.58090034774508080134… | 51.68113255594519606403… | `P_501 > 51.77482141%` |

The new inert primes contribute respectively

\[
2\log786277963901964499363=96.22768409489206271857\ldots,
\qquad
2\log362018359=39.41441096794734494077\ldots
\]

to the squared-determinant logarithm. The stronger lower bounds use the additional inert factor forced by each quotient's residue 3 modulo 4:

\[
P_a\ \ge\ K_a+
\frac{200\log100000007}{\log(\det X)^2}.
\]

Here 100000007 is the least prime congruent to 3 modulo 4 above 100000000: it is certified prime, and the only earlier candidate is 100000003, divisible by 643. The 20-place interval for the right side is `[52.38632061304197222485, 52.38632061304197222486]` at shift 101 and `[51.77482141081776692175, 51.77482141081776692176]` at shift 501.

The logarithm calculation uses 192-bit integer interval arithmetic. After reduction to `[1,2]`, the atanh series has 100 terms; its remaining tail is less than one fixed-point unit. Every operation rounds outwards. Neither a floating-point factorisation nor a probabilistic primality assertion enters these percentages.

## Independent reconstruction

`exact_certificate.py` reconstructs all 501 nonzero derivative orders through 2001 twice: by the finite path recurrence and by the fourth-derivative recurrence. The two integer sequences agree at every order. Checked fraction-free elimination then reconstructs all three 8 by 8 determinants and their residuals after removing primes through 3000. The script reproduces the original residual hashes and verifies every new exact division and its exponent.

| Input | Digits | SHA-256 of the stripped decimal integer |
| --- | ---: | --- |
| `Cstarstar.txt` | 2196 | `2a22b7b468b54ab7cffd17507664692c37600fd753d8d2feb57a5bf264b05d54` |
| `R101.txt` | 450 | `61da3f88c936a8efd7cbe9d657ed2ccc8fa82cf0c0489967566fbb6637589e35` |
| `R501.txt` | 3401 | `7d820fd4768595f7c7de12e294e790a5099952a870586aae218789c60fe8d92d` |

A fresh exact product of all primes at most 100000000 has 144251803 bits. Its gcd with each of these three inputs and with `R501_after_inert9.txt` is 1. This independently reproduces the small-prime exclusion needed for the new lower shares; the supplied earlier trial-division certificate is retained as provenance. The monolithic product through 500000000 was killed before producing a product or gcd. It is explicitly recorded as incomplete and contributes no exclusion.

For the scalar residual `Cstarstar`, the interval formula and the least inert prime above 10^10 were independently checked. The final integration also reran exhaustive segmented trial division on the identical input through 10^10: 449,291,056 primes in (10^8,10^10] were tested in 990 blocks, with no factor. Together with the fresh exclusion through 10^8, this certifies all 455,052,511 primes through 10^10. The fresh output and hashed execution receipt are in `../inert-share/round6_trial_segmented.output.json` and `round6_trial_segmented.receipt.json`. The derivative and determinant residuals are different integers.

## Actual searches

`campaign-summary.json` is the authoritative count of completed and incomplete attempts. It is derived from the retained per-curve receipts. Every ECM receipt gives the exact input hash, both stage bounds, both random seeds and a hash of that curve description.

The shifted residuals were settled by ordinary curves at `B1=50000`, `B2=5000000`. One completed requested-level curve on `R101` at `B1=3000000`, `B2=300000000` returned no factor. On `Cstarstar`, the first curve at those larger bounds was interrupted before a native return, and counts as zero completed curves. The campaign of approximately 2400 curves at that level, and the subsequent `B1=11000000` campaign, were not run.

For `Cstarstar` and `R101`, four Williams p+1 trials with Lucas parameters 3, 4, 5 and 6 completed at each of `B1=50000` and `B1=1000000`. None found a factor. The stage-two parameters are retained in the JSON files; FLINT receives the square root of the stage-two bound for this API.

A further bounded trial targets inert primes directly. In the Gaussian algebra modulo an odd input coprime to 5, the element

\[
z=(3+4i)/5
\]

has norm one. For every inert prime divisor `p`, Frobenius is conjugation, so `z^p=z^{-1}` and the order divides `p+1`. The program `gaussian_pm1.c` computes `z^M` with the exact exponent `M=lcm(1,...,1000000)`, of 1442099 bits. Its two gcd tests on `Cstarstar` both return 1; the native run takes 44.31 seconds. A positive control isolates 1000000007 from a known semiprime, and 48 finite residue calculations agree with independent repeated complex multiplication. The implementation uses the norm-one relation to reduce each squaring to two large products and divides by 5 modulo the input without a large inverse multiplication.

These unsuccessful bounded searches leave the inert-divisor question for `Cstarstar` open. They make no probability-of-absence claim.

## Reproduction and source locations

Run `python3 exact_certificate.py --output exact_certificate.json` and `python3 verify_receipts.py`. The first uses only Python's standard library and the included integer and prime-certificate files. The archived ECM and Williams drivers target the Linux python-flint wheel. The Gaussian trial uses a C compiler and GMP. The JSON receipts contain the actual inputs and bounds. Failed and interrupted attempts have their own receipts.

The certificate criterion is a stronger form of Brillhart, Lehmer and Selfridge, *New Primality Criteria and Factorizations of 2^m ± 1*, Mathematics of Computation 29 (1975), Theorem 1, p. 622, DOI https://doi.org/10.1090/S0025-5718-1975-0384673-1. That theorem permits separate bases and noncongruence tests; the certificate here uses one base and the stronger gcd tests stated above.

The native APIs and return-value meanings were checked in the official FLINT documentation: https://flintlib.org/doc/fmpz_factor/fmpz_factor_ecm.html and https://flintlib.org/doc/fmpz_factor/fmpz_factor_pp1.html . ECM return values specify the stage that found a factor; an output factor is separately certified prime before the exposition calls it a prime.
