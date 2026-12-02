# The inert share of the lemniscate derivative at order 2001

## Exact arithmetic and the full share

Write

\[
 P=\frac{100}{\log A_{2001}}
       \sum_{p\equiv3\pmod4}v_p(A_{2001})\log p,
 \qquad
 P_0=\frac{100}{\log A_{2001}}
       \sum_{\substack{p<2001\\p\equiv3\pmod4}}
       \left\lfloor\frac{2001p}{p^2-1}\right\rfloor\log p.
\]

The derivative is positive. The independent polynomial recurrence in
`calculations/inert-share/inert-share/certify_inert_share.py` reconstructs its 5203 decimal digits.
Exact division verifies the valuation at each of the 155 inert primes below
2001 and verifies that all 155 valuations equal the displayed floor. It also
verifies $v_2(A_{2001})=1000$. The logarithms are enclosed by Arb at 256 bits.
The result is

\[
\begin{aligned}
 \log A_{2001}&=11979.505785015678834249861874756009\ldots,\\
 \sum_{\substack{p<2001\\p\equiv3\pmod4}}v_p(A_{2001})\log p
 &=6188.293600359027131284170541136151\ldots,\\
 P_0&=51.65733638277071764137740951540884\ldots.
\end{aligned}
\]

Thus 51.66% is the extracted share rounded to two decimal places. That
rounding is upwards. A literal claim that the full share is at least 51.66%
would require additional information about the residual. The expression for
$P_0$ is exact; the decimal is an enclosure-based approximation.

Exact division and independent primality certificates give

\[
 C_{2001}=8101\cdot491594075114633\cdot C_{**},
\]

where both displayed primes are $1$ modulo $4$ and both have valuation one.
The second primality certificate uses the complete factorisation

\[
 491594075114632=2^3\cdot7\cdot83\cdot49613\cdot2131793
\]

and base 3 in Lucas's criterion. The factors on the right of this
factorisation are proved prime by exhaustive trial division. The verifier
checks the modular power and each required greatest common divisor. The
remaining integer $C_{**}$ is odd, has 2196 digits and is $1$ modulo $4$.
Its base-2 Fermat residue is retained and is unequal to 1, proving that this
integer is composite. No probable-prime result is used as a primality proof.

The ramified prime and the two proved split primes already give the upper
bound

\[
 P\le
 100\left(1-
 \frac{1000\log2+\log8101+\log491594075114633}{\log A_{2001}}
 \right)
 =93.85637762526351296907618356270284\ldots.
\]

Consequently the safely rounded bounds

\[
 51.6573363827705<P<93.8563776252637
\]

hold. The strict numerical lower endpoint lies below the exact $P_0$; it
does not assert that $P>P_0$. The complete interval enclosures and the
integer reconstruction are in `calculations/inert-share/inert-share/certify_inert_share.json`.

## A deterministic gap above the extracted share

The new C/GMP replay checked all 5,761,455 primes at most $10^8$ against the
2196-digit integer $C_{**}$. A segmented extension then checked all
449,291,056 primes in $(10^8,10^{10}]$, in 990 adjacent blocks. No divisor
was found in either stage. Thus all 455,052,511 primes at most $10^{10}$
are excluded by exact division. This exhaustive trial division is a
statement about the entire specified prime range; the ECM searches
below have a different logical status.

Let

\[
 U=\prod_{\substack{p\mid C_{**}\\p\equiv3\pmod4}}p^{v_p(C_{**})}
\]

be the unextracted inert part. All odd split primes are 1 modulo 4, so
$C_{**}\equiv1\pmod4$ implies

\[
 \sum_{p\equiv3\pmod4}v_p(C_{**})\equiv0\pmod2.
\]

If $U>1$, this sum is at least two. The smallest possible inert prime is
10000000019; its primality is checked by exact trial division, and each
preceding number above $10^{10}$ congruent to 3 modulo 4 is checked
composite. Hence

\[
 \log U\ge2\log10000000019.
\]

This proves the dichotomy

\[
 P=P_0
 \quad\text{or}\quad
 P\ge P_0+\frac{200\log10000000019}{\log A_{2001}}
 =52.04175709836721368655987212036829\ldots.
\]

In particular, $P=P_0$ or $P>52.04175709$. This is a restriction on the
possible full share; it does not decide which alternative occurs. Both trial-division receipts are retained, including the interval endpoints
and the complete prime counts. No lower endpoint in this report depends
on a factor-free ECM search.

## What would settle the residual

A nontrivial divisor $D$ of $C_{**}$ satisfying $D\equiv3\pmod4$ proves
that an inert prime divides it. It need not itself be prime for that
existence conclusion. To assign its entire logarithm to the inert share,
one must also classify its prime factors. A proved prime factor
$p\equiv3\pmod4$, with exact valuation, directly increases the extracted
share by $100v_p(C_{**})\log p/\log A_{2001}$.

An integer $u$ with $u^2\equiv-1\pmod{C_{**}}$ would prove that every
prime divisor of $C_{**}$ is split. Reducing modulo each odd prime divisor
proves the forward implication; the converse follows from Hensel lifting
and the Chinese remainder theorem. A primitive representation
$C_{**}=a^2+b^2$ would also suffice: coprimality of $a,b$ makes $b$
invertible modulo $C_{**}$ and $ab^{-1}$ is the required root. An
unrestricted representation as a sum of squares is weaker, because it
allows even powers of inert primes.

No such divisor or root is present in the checked baseline evidence. The
generic way to construct the root requires the missing factorisation, so
this criterion is an independently checkable certificate format, not a
completed computation.

The proposed general shortcut that all residual primes above the
derivative order split is false. Direct reconstruction gives

\[
 A_{17}=2^8\,3^6\,7^2\,11\,211,
\]

and the prime 211 is inert and exceeds 17. Finding one further split prime
also does not settle the residual: both $65=5\cdot13$ and
$105=5\cdot3\cdot7$ are 1 modulo 4 and have a split factor 5, whereas
only the second has inert factors. This corrects the sentence in the
round-4 next-actions list that said either splitting type of one new
factor would settle the presence of an inert factor.

## The finite ECM searches

GMP-ECM 7.0.6 was built from the official release, using GMP 6.3.0. The
source archive digest, version, configure command and executable digest
are recorded in `software-provenance.json`. The searches take the exact
2196-digit $C_{**}$ as input, not the already processed 2211-digit
$C_{2001}/8101$. The latter contains the known split factor
491594075114633 and would waste part of the search rediscovering it.

`calculations/inert-share/inert-share/ecm_campaign.py` fixes every curve parameter, saves the raw
output, and checks every reported factor by exact division before adding
it to a receipt. The campaign directory contains each completed curve,
its actual $B_1,B_2$, stages completed, elapsed time and output digest.
The final campaign table and search outcome are in `FACTOR-SEARCH.md`.

The single 40-digit-parameter pilot uses $B_1=3\cdot10^6$ with a 128 MB stage-2 memory ceiling and the
program's chosen second-stage bound, $B_2=4,412,788,396$. A pilot at this bound is not a
40-digit exclusion or a complete campaign. Zimmermann's parameter table
gives 2753 expected curves for a 40-digit factor for GMP-ECM 7 under the
table's default-parameter model; its older GMP-ECM 6 column gives 2351.
The actual restarted pilot reports 2487 expected curves under its
settings. These figures concern expected work conditional on such a factor
existing. They are not a posterior probability that a particular
unfactored integer has no small factor. Even a campaign of the expected
length has a heuristic failure probability near $e^{-1}$ for one factor
of the specified size. The operational recipe for a larger run is kept
in `calculations/inert-share/inert-share/CONTINUE-ECM.txt`; it is explicitly an unexecuted
continuation, separate from the receipts of work actually performed.

## Sources and reproduction

The arithmetic inputs are the pinned adapted Appendix A.1 and the
round-4 appendix/open-items returns supplied in the packet. No new Lean
theorem is claimed for the lemniscate calculation. The recurrence used
for reconstruction follows directly from
$\operatorname{sl}'(z)^2=1-\operatorname{sl}(z)^4$ and
$\operatorname{sl}''(z)=-2\operatorname{sl}(z)^3$:

\[
 D^2x^r=r(r-1)x^{r-2}-r(r+1)x^{r+2}.
\]

After 1000 iterations on $x$, the coefficient of $x$ is $A_{2001}$.
This differs from the four-derivative recurrence used in the earlier
factor extraction and provides an independent reconstruction.

Primary computational references:

- P. Zimmermann, [Optimal parameters for ECM](https://members.loria.fr/PZimmermann/records/ecm/params.html), parameter tables and probabilistic scope, accessed 1 December 2026.
- GMP-ECM authors, [source repository](https://gitlab.inria.fr/zimmerma/ecm), release 7.0.6, `README` sections on stage bounds and expected curves. The exact release archive and digest are recorded in `software-provenance.json`.
- P. Zimmermann, [20 years of ECM](https://members.loria.fr/PZimmermann/papers/ecm-submitted.pdf), author-hosted manuscript, §§1.1–1.2 (PDF pp. 3–4) and §3 (PDF pp. 7–13). The downloaded version names Zimmermann alone; the published ANTS VII chapter also credits Bruce Dodson. This is background for the search method; the numerical result is established by the attached exact checks and logs.

From the final calculation directory:

```sh
python certify_inert_share.py > certify_inert_share.output.txt
gcc -O3 -std=c11 trial_bound.c -lgmp -o trial_bound
./trial_bound 100000000 < C2001_after_split15.txt > trial_bound.output.json
gcc -O3 -std=c11 trial_segmented.c -lgmp -o trial_segmented
./trial_segmented 100000000 10000000000 < C2001_after_split15.txt > trial_segmented.output.json
```

The remaining scripts and exact commands are listed in
`calculations/inert-share/inert-share/COMMANDS.txt`. The section replacements are returned as an
out-of-scope Appendix A.1 patch proposal in `appendix-A1-patch.json` and
as a suggested paragraph for Section 9. They preserve the argument and
identify the unresolved factorisation explicitly.
