# Calculations cited in the full edition

The paper uses these examples to examine individual steps. Each directory is
named as it appears in the full edition's TeX.

| Directory | Computation |
| --- | --- |
| [a1](a1/) | Lemniscate derivative recurrence, prime valuations and interval bounds for the finite ramp sum. |
| [a2](a2/) | Hankel determinants and the exact two-adic valuations of the worked matrices. |
| [a3a4](a3a4/) | Ordered local valuations at 11, algebraic derivatives, the chain of Gram matrices and its spectral certificate. |
| [cofactor](cofactor/SEARCH-RECORD.md) and [inert-share](inert-share/) | Exact residual integers, prime certificates, completed factor searches and segmented trial division. The inert-divisor question for the 2,196-digit cofactor is open. |
| [comparison](comparison/) and [meta](meta/) | Rational family comparisons and the symbolic rearrangement that yields the final allowance. |
| [lean](lean/witnesses.json) | Two supplemental Lean 4.35 statements with the source hashes and axiom results of the historical checks. These examples concern integer coefficients and a finite block identity. |
| [density](density/) | Quantitative density comparison for the specified box. |
| [prime](prime/) and [remainder](remainder/) | Complete interval replay for the explicit prime and the finite prime-sum bound. |

From the repository root, install the dependencies in a Python 3.12 virtual
environment and run the appendix replay. It makes disposable copies for
programs that write their output alongside their inputs.

```sh
python -m pip install -r paper/calculations/requirements.txt
python paper/calculations/check.py
```

The replay checks the deposited A.1 interval-block ledger, recomputes the A.2
matrices and 2-adic valuations, reconstructs the A.3 and A.4 examples, verifies
the cofactor certificates and search receipts, and checks the A.5 comparisons.
The long searches can be repeated separately. The first lines of the C source
give the GMP compile and trial-division commands, bounds and input. The
[density check](density/) and [prime and remainder checks](../../certificates/)
have separate replay programs. The two supplemental Lean files use Lean core;
in the pinned project, run `lake env lean ../paper/calculations/lean/FamilyComparison.lean`
and the corresponding command for `SquareBlockPublic.lean`.
