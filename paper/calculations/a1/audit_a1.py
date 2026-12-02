#!/usr/bin/env python3
"""Independent integer and interval audit of Appendix A.1.

Run from this directory: python audit_a1.py > audit_a1.log
Requires python-flint. The inherited arithmetic_lemniscate.py is used only
to compare two separately implemented exact derivative recurrences.
Run arithmetic_ramp_certificate.py first; its retained block CSV is audited
for exact coverage and strict interval margins here.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import platform
import sys
from fractions import Fraction
from pathlib import Path

import flint
from flint import arb, ctx, fmpz

from arithmetic_lemniscate import derivatives

sys.set_int_max_str_digits(0)
ctx.prec = 192
HERE = Path(__file__).resolve().parent


def direct_derivatives(limit: int) -> dict[int, fmpz]:
    # From u'^2=1-u^4 and u''=-2u^3:
    # D^2(u^r)=r(r-1)u^(r-2)-r(r+1)u^(r+2).
    # The coefficient of u in (D^2)^m u is A_(2m+1).
    polynomial = {1: fmpz(1)}
    result = {1: fmpz(1)}
    for m in range(1, (limit - 1) // 2 + 1):
        next_polynomial: dict[int, fmpz] = {}
        for r, coefficient in polynomial.items():
            if r > 1:
                next_polynomial[r - 2] = (
                    next_polynomial.get(r - 2, fmpz(0))
                    + coefficient * r * (r - 1)
                )
            next_polynomial[r + 2] = (
                next_polynomial.get(r + 2, fmpz(0))
                - coefficient * r * (r + 1)
            )
        polynomial = {r: c for r, c in next_polynomial.items() if c}
        n = 2 * m + 1
        if n % 4 == 1:
            result[n] = polynomial[1]
        else:
            assert polynomial.get(1, 0) == 0
    return result


def primes_below(n: int) -> list[int]:
    sieve = bytearray(b"\x01") * n
    sieve[:2] = b"\x00\x00"
    for p in range(2, math.isqrt(n - 1) + 1):
        if sieve[p]:
            sieve[p * p :: p] = b"\x00" * ((n - 1 - p * p) // p + 1)
    return [p for p in range(2, n) if sieve[p]]


def valuation(a: int | fmpz, p: int) -> int:
    e = 0
    while a % p == 0:
        a //= p
        e += 1
    return e


def ramp(n: int, primes: list[int]) -> arb:
    # Aggregate the rational coefficient of log(p) before interval evaluation.
    total = arb(0)
    for p in primes:
        if p >= n:
            break
        coefficient = Fraction(0)
        if p == 2:
            power, ratio, multiplicity = 2, 2, 1
        elif p % 4 == 3:
            power, ratio, multiplicity = p, p * p, 2
        else:
            continue
        while power < n:
            coefficient += multiplicity * (Fraction(n, power) - 1)
            power *= ratio
        total += (arb(coefficient.numerator) / coefficient.denominator) * arb(p).log()
    return total


def inside_rounding_cell(value: arb, printed: str) -> bool:
    centre = arb(printed)
    half_width = arb(1) / 200
    return value > centre - half_width and value < centre + half_width


def sha_decimal(value: int | fmpz) -> str:
    return hashlib.sha256(str(value).encode()).hexdigest()


def main() -> None:
    exact = direct_derivatives(2001)
    inherited = dict(derivatives(2001))
    assert exact == inherited
    assert all(valuation(abs(a), 2) == (n - 1) // 2 for n, a in exact.items())
    assert exact[17] == 2**8 * 3**6 * 7**2 * 11 * 211

    primes = primes_below(2002)
    lg = (2 / arb.pi()).log()
    printed = {
        101: ["245.18", "333.26", "-91.22", "3.14"],
        201: ["621.88", "798.85", "-181.54", "4.57"],
        501: ["2000.46", "2446.69", "-452.49", "6.26"],
        1001: ["4684.57", "5584.78", "-904.07", "3.86"],
        2001: ["10744.89", "12547.71", "-1807.23", "4.41"],
    }
    (HERE / "a1_table_derivatives.json").write_text(
        json.dumps({str(n): str(exact[n]) for n in printed}, indent=2) + "\n"
    )
    rows = []
    exceptions = []
    closest_margin = None
    closest_order = None
    for n, a in exact.items():
        size = 2 * arb(abs(a)).log() - arb(n + 1).lgamma()
        prime_sum = ramp(n, primes)
        geometric = 2 * n * lg
        delta = size - prime_sum - geometric
        margin = arb(17) / 100 * arb(n).sqrt() - abs(delta)
        if margin < 0:
            exceptions.append(n)
        else:
            assert margin > 0
            if n >= 1649 and (closest_margin is None or margin < closest_margin):
                closest_margin, closest_order = margin, n
        if n in printed:
            assert all(
                inside_rounding_cell(value, text)
                for value, text in zip([size, prime_sum, geometric, delta], printed[n])
            )
        if n in printed or n in {1, 5, 1485, 1645, 1649}:
            rows.append({
                "n": n,
                "size_interval": str(size),
                "ramp_interval": str(prime_sum),
                "geometric_interval": str(geometric),
                "delta_interval": str(delta),
                "ratio_interval": str(abs(delta) / arb(n).sqrt()),
                "passes": margin > 0,
                "printed_rounding_verified": n in printed,
            })
    assert len(exceptions) == 254 and max(exceptions) == 1645

    n = 2001
    a = abs(exact[n])
    q = fmpz(2) ** 1000
    factor_rows = []
    for p in primes:
        if p >= n or p % 4 != 3:
            continue
        forced = n * p // (p * p - 1)
        actual = valuation(a, p)
        assert actual == forced
        q *= fmpz(p) ** forced
        factor_rows.append({"p": p, "forced": forced, "actual": actual})
    assert len(factor_rows) == 155
    c, remainder = divmod(a, q)
    assert remainder == 0
    assert a * a == q * q * c * c
    assert valuation(c, 8101) == 1
    assert all(8101 % p for p in primes_below(math.isqrt(8101) + 1))
    residual = c // 8101
    assert pow(3, int(residual - 1), int(residual)) != 1
    expected_hash = "3c131fececb0803f759aa94aeebaad0c58792522832210e6049bd12b3f03cedb"
    assert sha_decimal(residual) == expected_hash
    for name, value in [
        ("arithmetic_lemniscate_A2001.txt", a),
        ("arithmetic_lemniscate_C2001.txt", c),
        ("arithmetic_lemniscate_C2001_after_8101.txt", residual),
    ]:
        (HERE / name).write_text(str(value) + "\n")
    (HERE / "a2001_valuations.json").write_text(json.dumps(factor_rows, indent=2) + "\n")

    log_a2 = 2 * arb(a).log()
    log_p = 2 * arb(q).log()
    log_c2 = 2 * arb(c).log()
    log_factorial = arb(n + 1).lgamma()
    budget = {
        "log_A_squared": str(log_a2),
        "log_P": str(log_p),
        "log_C_squared": str(log_c2),
        "log_factorial": str(log_factorial),
        "log_P_minus_ramp": str(log_p - ramp(n, primes)),
        "log_C_squared_minus_log_factorial": str(log_c2 - log_factorial),
    }

    certificate = json.loads((HERE / "arithmetic_ramp_certificate.json").read_text())
    assert certificate["status"] == "CERTIFIED"
    assert certificate["unresolved"] == []
    assert certificate["violating_orders_below_1649"] == exceptions
    assert certificate["point_checks"] == 25001
    assert certificate["certified_intervals"] == 19384
    csv_path = HERE / "arithmetic_ramp_certificate_blocks.csv"
    digest = hashlib.sha256(csv_path.read_bytes()).hexdigest()
    assert digest == certificate["blocks_csv_sha256"]
    assert digest == "4e36fe36d8827e192eaf40e7801a550f3c90ee425becaafede519df0b99e7dfc"
    covered = certificate["point_checks"]
    previous_endpoint = 100001
    block_count = 0
    smallest_block_margin = None
    smallest_margin_block = None
    with csv_path.open(newline="") as stream:
        for block in csv.DictReader(stream):
            lower, upper = int(block["a"]), int(block["b"])
            assert lower == previous_endpoint
            assert lower % 4 == upper % 4 == 1 and lower < upper
            assert upper == min(99999997, lower + max(4, 4 * (math.isqrt(lower) // 4)))
            margin = arb(block["positive_margin_below_0.17_sqrt_a"])
            assert margin > 0
            if smallest_block_margin is None or margin < smallest_block_margin:
                smallest_block_margin, smallest_margin_block = margin, [lower, upper]
            covered += (upper - lower) // 4
            previous_endpoint = upper
            block_count += 1
    assert previous_endpoint == 99999997
    assert block_count == 19384 and covered == 25000000

    output = {
        "status": "PASS",
        "python_version": platform.python_version(),
        "python_flint_version": flint.__version__,
        "arb_precision_bits": ctx.prec,
        "independent_derivative_comparisons": len(exact),
        "derivative_comparison_range": "n = 1 modulo 4, 1 <= n <= 2001",
        "ramified_valuations_verified": len(exact),
        "interval_table_entries_verified": 20,
        "rows": rows,
        "exception_count_below_2002": len(exceptions),
        "last_exception": max(exceptions),
        "minimum_positive_margin_1649_to_2001": str(closest_margin),
        "minimum_positive_margin_order": closest_order,
        "cofactor": {
            "A2001_digits": len(str(a)),
            "C2001_digits": len(str(c)),
            "after_8101_digits": len(str(residual)),
            "after_8101_decimal_sha256": sha_decimal(residual),
            "inert_valuation_checks": len(factor_rows),
            "v2_A2001": valuation(a, 2),
            "v8101_C2001": valuation(c, 8101),
            "after_8101_mod4": int(residual % 4),
            "compositeness_certificate": "Fermat base 3: pow(3, Cstar-1, Cstar) != 1",
            "larger_factor_splitting_types": "undetermined",
            "log_budget_intervals": budget,
        },
        "full_certificate_coverage": {
            "individual_points": certificate["point_checks"],
            "blocks": block_count,
            "distinct_admissible_orders_covered": covered,
            "last_endpoint": previous_endpoint,
            "no_gaps_or_overcounting": True,
            "smallest_block_margin_interval": str(smallest_block_margin),
            "smallest_margin_block": smallest_margin_block,
            "block_csv_sha256": digest,
            "matches_supplied_round3_csv": True,
        },
    }
    (HERE / "audit_a1.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
