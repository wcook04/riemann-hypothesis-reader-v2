#!/usr/bin/env python3
"""Exact rational log enclosures for the new rank example.

Command: python3 calculations/check_sharp_rank.py
The proof for all b >= 7 is in edition/sec-thmB.tex. These calculations check
the printed numerical instance and the two-error algebra independently.
"""
from fractions import Fraction as F
from decimal import Decimal, localcontext, ROUND_FLOOR, ROUND_CEILING
import json


def unit_log_interval(x, terms=64):
    """0 < x <= 2, here used with 1 <= x <= 2. Positive atanh series."""
    z = (x - 1) / (x + 1)
    assert F(0) <= z <= F(1, 3)
    lower = 2 * sum((z ** (2 * j + 1) / (2 * j + 1) for j in range(terms)), F(0))
    tail = 2 * z ** (2 * terms + 1) / ((2 * terms + 1) * (1 - z * z))
    return lower, lower + tail


def log_interval(x):
    x = F(x)
    exponent = 0
    while x >= 2:
        x /= 2
        exponent += 1
    assert x >= 1
    lo, hi = unit_log_interval(x)
    two_lo, two_hi = unit_log_interval(F(2))
    return lo + exponent * two_lo, hi + exponent * two_hi


def decimal(x):
    with localcontext() as ctx:
        ctx.prec = 36
        return str(Decimal(x.numerator) / Decimal(x.denominator))


def decimal_bound(x, rounding):
    with localcontext() as ctx:
        ctx.prec = 36
        ctx.rounding = rounding
        return str(Decimal(x.numerator) / Decimal(x.denominator))


def main():
    assert F(9, 2) + 5 == F(19, 2)
    b = 7
    old_deficit = F(4, b * b)
    new_deficit = F(21, b ** 4)
    assert new_deficit == F(3, 343)
    sharp_lo, sharp_hi = log_interval(b ** 4 - 19)
    sharp_lo, sharp_hi = 2 * (1 + sharp_lo), 2 * (1 + sharp_hi)
    budget_lo, budget_hi = log_interval(1 + 2 * b * b)
    budget_lo, budget_hi = 5 * budget_lo, 5 * budget_hi
    assert sharp_hi < F(17552, 1000)
    assert budget_hi < F(22976, 1000)
    assert sharp_hi < budget_lo
    assert 5 * log_interval(1 + 2 * b * b)[1] < b ** 4
    # Recurrence at the illustrative dimension ratio D_X/D = 1.
    e = F(1, b ** 4)
    rho = F(1, 2)
    t = F(1)
    steps = 0
    while t > 20 * e:
        t = (1 - rho) * t + 19 * rho * e
        steps += 1
    assert t <= 20 * e
    assert t + e <= new_deficit
    result = {
        'b': b,
        'deficit_old_exact': str(old_deficit),
        'deficit_new_exact': str(new_deficit),
        'deficit_old_decimal': decimal(old_deficit),
        'deficit_new_decimal': decimal(new_deficit),
        'source_cost_over_D_certified_interval': [decimal_bound(sharp_lo, ROUND_FLOOR), decimal_bound(sharp_hi, ROUND_CEILING)],
        'printed_budget_over_D_certified_interval': [decimal_bound(budget_lo, ROUND_FLOOR), decimal_bound(budget_hi, ROUND_CEILING)],
        'two_error_floor_coefficient': 19,
        'full_source_deficit_coefficient': 20,
        'restricted_source_deficit_coefficient': 21,
        'illustrative_recurrence_DX_over_D': 1,
        'illustrative_recurrence_steps': steps,
        'scope': 'Rational enclosures for a parameter example and exact recurrence arithmetic; not an automorphic instance or a Lean compilation.'
    }
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()

