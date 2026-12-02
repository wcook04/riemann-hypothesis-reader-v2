#!/usr/bin/env python3
"""Verify the all-shift 2-adic determinant and normalised Gram identities.

From the return root:
  python3 calculations/a2/a2_two_adic.py --output calculations/a2/a2_two_adic.json

Python 3.11+, standard library only. This script reuses the two independent
integer derivative recurrences and Bareiss elimination from a2_exact.py.
The accompanying mathematical proof applies to all shifts and sizes; this
finite run checks its implementation, the table cases, and the new Gram
corollary. It makes no probable-prime assumption.
"""

from argparse import ArgumentParser
from fractions import Fraction
from hashlib import sha256
from math import factorial, prod
from pathlib import Path
import json
import platform
import sys

from a2_exact import (
    bareiss, contracted_power_block, gamma, hankel, ode_moments,
    path_moments, vp, v2_formula, zero_product,
)

if not __debug__:
    raise RuntimeError("Run without -O: exact certificate checks must be enabled.")
sys.set_int_max_str_digits(0)


def gram_v2_formula(size, shift):
    return (4 * size * (size - 1)
            + 4 * sum((size - j) * vp(j, 2) for j in range(1, size))
            + sum((shift + j).bit_count() for j in range(size)))


def run(output):
    sizes = list(range(1, 13))
    shifts = list(range(13)) + [16, 25, 31, 32, 63, 64, 125]
    maximum = max(shifts) + 2 * (max(sizes) - 1)
    moments = ode_moments(maximum)
    assert moments == path_moments(maximum)
    print("A.2 ALL-SHIFT TWO-ADIC CERTIFICATE")
    print("Python:", platform.python_version(), "; external packages: none")
    print(f"Independent differential/path recurrences agree for {maximum+1} moments through A_{4*maximum+1}.")

    cases = []
    for size in sizes:
        for shift in shifts:
            positive_det = hankel(moments, size, shift)
            signed_det = (-1) ** (size * shift) * positive_det
            exponent = v2_formula(size, shift)
            assert vp(signed_det, 2) == exponent
            odd_part = signed_det // (1 << exponent)
            assert odd_part % 4 == 1
            factorial_product = prod(factorial(4 * (shift + j) + 1)
                                     for j in range(size))
            gram = Fraction(signed_det ** 2, factorial_product)
            actual_gram_exponent = vp(gram.numerator, 2) - vp(gram.denominator, 2)
            gram_exponent = gram_v2_formula(size, shift)
            assert actual_gram_exponent == gram_exponent
            cases.append({
                "s": size, "ell": shift, "v2_signed_det": exponent,
                "signed_odd_part_mod_4": odd_part % 4,
                "v2_gaussian_gram": gram_exponent,
                "det_sha256_decimal": sha256(str(signed_det).encode()).hexdigest(),
            })
    print(f"All-shift valuation, signed odd part modulo 4, and normalised Gram valuation: {len(cases)} cases pass.")

    # Compute the shifted principal block of the FULL tridiagonal power.
    # A truncation of size s+ell is sufficient. Taking the power of only
    # its leading s-by-s block would change this identity.
    block_parameters = [(s, ell) for s in range(1, 7) for ell in range(11)]
    block_parameters += [(8, 1), (8, 25), (8, 125)]
    block_cases = []
    for size, shift in block_parameters:
        block = contracted_power_block(size, shift)
        block_det = bareiss(block)
        product = zero_product(size, gamma)
        scale = 4 ** (size * shift + size * (size - 1))
        assert hankel(moments, size, shift) == scale * product * block_det
        assert block_det % 4 == pow(3, size * shift, 4)
        block_cases.append({
            "s": size, "ell": shift,
            "block_determinant_mod_4": block_det % 4,
            "block_determinant_sha256_decimal": sha256(str(block_det).encode()).hexdigest(),
        })
    print(f"Full tridiagonal-power block identity: {len(block_cases)} exact cases pass.")

    full_block = contracted_power_block(2, 2)
    assert full_block == [[189, 68040], [378, 458325]]
    leading_block_square = [[189, 68040], [378, 140805]]
    assert bareiss(full_block) == 60904305
    assert bareiss(leading_block_square) == 893025
    print("Truncation check: det((T^2)_[2])=60904305 differs from det((T_[2])^2)=893025.")

    table_cases = [next(c for c in cases if c["s"] == 8 and c["ell"] == ell)
                   for ell in (1, 25, 125)]
    assert [c["v2_signed_det"] for c in table_cases] == [216, 600, 2200]
    assert [c["v2_gaussian_gram"] for c in table_cases] == [301, 315, 317]
    for c in table_cases:
        print(f"a={4*c['ell']+1}, s=8: v2(det X)={c['v2_signed_det']}, v2(H)={c['v2_gaussian_gram']}.")

    data = {
        "schema": "appendix-a2-two-adic-certificate/1",
        "python": platform.python_version(),
        "max_derivative_order": 4 * maximum + 1,
        "moment_count": maximum + 1,
        "sizes": sizes, "shifts": shifts,
        "valuation_and_odd_part_cases": cases,
        "tridiagonal_block_cases": block_cases,
        "truncation_counterexample": {
            "s": 2, "ell": 2, "full_power_block": full_block,
            "power_of_leading_block": leading_block_square,
            "full_power_block_determinant": 60904305,
            "power_of_leading_block_determinant": 893025,
        },
        "printed_table_cases": table_cases,
        "all_checks_passed": True,
    }
    output.write_text(json.dumps(data, indent=2) + "\n")
    print("Certificate written to", output)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.output)
