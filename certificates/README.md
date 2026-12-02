# The finite computations at $d=9239$

The character calculation covers all 3,840 characters modulo 18,480. For every such character $\xi$, it establishes that $L(s,\xi\chi_{9239})$ has no zero with $\operatorname{Re}s\ge3/4$ and $|\operatorname{Im}s|\le1$. The second calculation gives $\sqrt y\,|R(y)|<23/200$ for every real $10^8\le y\le10^{13}$. These finite statements have their own hypotheses and interval-arithmetic evidence. The general argument in the paper has an eventual threshold that can depend on the chosen twisting prime and exponent.

## Run the checks

From the repository root, using Python 3.12:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r certificates/requirements.txt
.venv/bin/python certificates/replay.py
.venv/bin/python -m unittest discover -s certificates/tests
python3 certificates/check_examples.py
```

The default replay checks the input digests and reads the deposited outward-rounded balls. It reconstructs the Fourier coefficients, verifies that every boundary segment meets the strict modulus and winding inequalities, checks the full character enumeration, reconstructs the centring constant, and bounds each interval between consecutive prime-sum cutoffs. It runs in a temporary directory. Append `--output report.json` to save the result. Leave Python assertions enabled.

To generate the interval inputs from the theta series and the sieved prime progression, run:

```sh
.venv/bin/python certificates/replay.py --regenerate --workers 2
```

This recomputes the centring constant and its logarithmic derivatives, sieves through $10^{13}$, and rebuilds the circle-value enclosures independently of their stored values. The replay checks the regenerated data. For the two independently constructed zero-exclusion methods together, add `--independent`. The second method uses 64 circle samples and covers the rectangle with boxes. It performs a separate root-number check for each character. This option takes longer than the contour replay.

## What the programs check

| Calculation | Evidence | Scope |
| --- | --- | --- |
| Zero counts | [Error bound and contour argument](theta-error-bound.md), [64 conductor tables](numerical/theta_family), [theta-function generator](numerical/batch_theta_contour.py), [256-bit replay](numerical/replay_theta_family.py) | 1,952 conjugation orbits, 130,319 contour segments. The tested rectangle ends at real part 5/4. The Euler product supplies the half-plane to its right. |
| A separate prime-supply estimate | [Analytic derivation, conductor table and 320-bit check](../paper/calculations/density/README.md) | For the same rectangle the estimated supply exceeds the bad-prime bound by $X=10^{204}$. The check uses the fixed parameters in the paper. |
| Independent zero exclusion | [Box calculation](independent/indep_zero_free.py), [root-number diagnostic](independent/indep_rootnumber_check.py) and [results for every orbit](independent/family-results.json) | Direct character sums, a different sample circle and an adaptive cover of the whole rectangle. Two circle values per orbit are compared with the deposited balls. |
| Centring constant | [Derivation and derivative error budget](numerical/certificate_method.md), [character values](numerical/constant_certificate), [generator](numerical/certify_constant.py) and [ledger replay](numerical/verify_constant_ledger.py) | All 3,840 inducing characters and 7,679 nonzero value enclosures. |
| Finite remainder | [Sieve](numerical/dense_remainder.py), [4,504 cutoffs](numerical/dense_remainder.output.json) and [monotonicity bound](numerical/continuous_remainder_bound.py) | A rigorous upper bound between every pair of adjacent cutoffs. The largest interval envelope is below 0.114547. |
| Theta derivatives and lemniscate cofactor | [Exact-integer replay](check_examples.py) | The theta valuation formula settles 118 units and six valuations of one among the 2,400 even-order pairs at the ten inert primes up to 71. The other 2,276 require the algebraic initial value. The recurrence for $A_{2001}$ recovers two split prime factors, each with exponent one, and the 2,196-digit composite cofactor. The remaining factorisation is open. |

The two interval arguments are numerical certificates. The Lean source cited in the paper is a separate artifact at its [pinned revision](https://github.com/lsernau/grh-lean/tree/72fead102f663d5c7a407964a13dc0cf9d977207). The finite estimates and the general endpoint have separate verification histories.

The [release replay results](verification.json) record the observed coverage, the checksum of the input manifest and the separate regenerations.

## Inputs and attribution

The edition's analytic review produced the generator, deposited enclosures and derivations. A separate calculation for the edition produced the 64-point rectangle and root-number checks. The [SHA-256 manifest](inputs.json) pins the numerical sources and datasets used in the default replay. The root-number and rectangle checkers use python-flint, which exposes FLINT/Arb ball arithmetic. NumPy supplies integer arrays for the progression sieve and the independent checker's auxiliary floating-point series comparison. All interval decisions use Arb.
