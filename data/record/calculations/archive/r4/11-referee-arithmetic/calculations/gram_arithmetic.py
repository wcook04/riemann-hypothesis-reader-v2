#!/usr/bin/env python3
"""Exact checks for the arithmetic referee, using only the Python standard library.

This is a calculation certificate, not a Lean verification.  The first method
generates lemniscate derivatives by the differential operator on odd powers of
u, then computes determinants by fraction-free elimination.  The second method
uses the factorial product derived in notes/gram-height-report.md.  No floating-point comparison
is used in any assertion.
"""

from fractions import Fraction
from itertools import permutations
from math import factorial, prod
import json


def derivatives(max_index):
    # D^2 u^(2h+1) = (2h+1)(2h)u^(2h-1)
    #                    -(2h+1)(2h+2)u^(2h+3).
    # After 2k applications, the coefficient of u is A_(4k+1).
    state = {0: 1}
    values = {1: 1}
    for step in range(1, (max_index - 1) // 2 + 1):
        out = {}
        for h, coefficient in state.items():
            if h:
                out[h - 1] = out.get(h - 1, 0) + coefficient * (2*h+1) * (2*h)
            out[h + 1] = out.get(h + 1, 0) - coefficient * (2*h+1) * (2*h+2)
        state = out
        if step % 2 == 0:
            values[2*step+1] = state.get(0, 0)
    return values


def bareiss(matrix):
    a = [row[:] for row in matrix]
    n = len(a)
    denominator, sign = 1, 1
    for k in range(n - 1):
        if a[k][k] == 0:
            j = next(j for j in range(k + 1, n) if a[j][k] != 0)
            a[k], a[j] = a[j], a[k]
            sign *= -1
        pivot = a[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                numerator = pivot*a[i][j] - a[i][k]*a[k][j]
                assert numerator % denominator == 0
                a[i][j] = numerator // denominator
        denominator = pivot
        for i in range(k + 1, n):
            a[i][k] = 0
    return sign*a[-1][-1]


def is_prime(n):
    if n < 2:
        return False
    d = 2
    while d*d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def valuation(n, p):
    n = abs(n)
    assert n
    e = 0
    while n % p == 0:
        n //= p
        e += 1
    return e


def factorial_determinant(r):
    return (-1)**r * prod(factorial(4*i+2)*factorial(4*i+3) for i in range(r))


def gram_value(r):
    return Fraction(factorial_determinant(r)**2, prod(factorial(4*i+5) for i in range(r)))


def small_factorisation(n, bound):
    n = abs(n)
    result = {}
    for p in range(2, bound + 1):
        if not is_prime(p):
            continue
        e = valuation(n, p)
        if e:
            result[str(p)] = e
            n //= p**e
    return result, n


def main():
    d = derivatives(145)
    assert [d[n] for n in (1,5,9,13)] == [1,-12,3024,-4390848]
    determinants = []
    for r in range(1, 17):
        actual = bareiss([[d[5+4*i+4*j] for j in range(r)] for i in range(r)])
        expected = factorial_determinant(r)
        edge_formula = (-1)**r * prod(
            ((2*h-1)*(2*h)**2*(2*h+1))**(r-h//2)
            for h in range(1, 2*r))
        assert actual == expected == edge_formula
        determinants.append({"r": r, "differential_operator_and_bareiss_equal_factorial_product": True})

    denominator_checks = []
    for r in range(1, 101):
        H = gram_value(r)
        expected_denominator = 4*r+1 if is_prime(4*r+1) else 1
        assert H.denominator == expected_denominator
        denominator_checks.append({"r": r, "denominator": H.denominator})

    det8 = factorial_determinant(8)
    det_factors, det_rest = small_factorisation(det8,31)
    H8 = gram_value(8)
    H_factors, H_rest = small_factorisation(H8.numerator,31)
    assert det_rest == H_rest == H8.denominator == 1
    assert det_factors == {"2":216,"3":109,"5":51,"7":31,"11":17,"13":14,"17":8,"19":7,"23":5,"29":2,"31":1}
    assert H_factors == {"2":301,"3":155,"5":72,"7":44,"11":24,"13":20,"17":11,"19":10,"23":7,"29":2,"31":1}

    costs = [[(3*(5+4*i+4*j))//8 for j in range(8)] for i in range(8)]
    minimum = min(sum(costs[i][p[i]] for i in range(8)) for p in permutations(range(8)))
    minimisers = sum(sum(costs[i][p[i]] for i in range(8)) == minimum for p in permutations(range(8)))
    assert minimum == 92 == (3*8*8-8)//2
    assert minimisers == factorial(4)**2
    assert sum(valuation(d[5+8*i],3) for i in range(8)) == minimum
    factorial_three = sum(valuation(factorial(5+4*i),3) for i in range(8))
    assert factorial_three == 63

    # A fixed source field place does not specify valuations on a larger
    # coefficient field.  For alpha=(1+sqrt(13))/6, the polynomial
    # 3 alpha^2-alpha-1 has Newton polygon slopes 0 and 1 at 3.
    # Its coefficient valuations are [0,0,1], so the root valuations are 0,-1.
    local_extension_example = {"minimal_polynomial": "3*T^2-T-1", "prime":3,
        "coefficient_valuations_constant_to_leading": [0,0,1],
        "newton_polygon_root_valuations": [0,-1],
        "norm": "-1/3", "base_field": "Q", "extension_field": "Q(sqrt(13))"}

    print(json.dumps({
        "method": "integer differential recurrence, Bareiss determinants, exact fractions",
        "status": "all assertions passed",
        "determinant_checks": determinants,
        "denominator_checks": denominator_checks,
        "r8": {"determinant_factorisation":det_factors,"gram_factorisation":H_factors,
            "v3_permutation_minimum":minimum,"minimising_permutations":minimisers,
            "v3_actual_determinant":109,"v3_excess":17,"v3_factorial_denominator":factorial_three,
            "v3_gram_guaranteed":2*minimum-factorial_three,"v3_gram_actual":155},
        "fixed_field_place_example":local_extension_example,
        "logical_scope": "The script checks finite instances. notes/gram-height-report.md gives the all-size algebraic proof. No Lean compilation was performed."
    },indent=2))


if __name__ == "__main__":
    main()
