#!/usr/bin/env python3
"""Exact checks accompanying the analytic source comparison. Standard library only.

Run: python calculations/analytic_checks.py
The all-parameter arguments are in notes/analytic-comparisons.md.
"""
from fractions import Fraction as F
from math import comb
import json


def sieve(n):
    prime = [True] * (n + 1)
    prime[0:2] = [False, False]
    for p in range(2, n + 1):
        if prime[p]:
            for k in range(p * p, n + 1, p):
                prime[k] = False
    return [p for p in range(2, n + 1) if prime[p]]


def valuation(n, p):
    result = 0
    while n and n % p == 0:
        n //= p
        result += 1
    return result


def binomial_checks(max_n):
    primes = sieve(2 * max_n)
    count = 0
    for n in range(1, max_n + 1):
        central = comb(2 * n, n)
        assert central <= 4 ** n
        for p in primes:
            if p > 2 * n:
                break
            q, required, legendre = p, 0, 0
            while q <= 2 * n:
                required += int(n < q)
                summand = (2 * n) // q - 2 * (n // q)
                assert summand in (0, 1)
                legendre += summand
                q *= p
            assert valuation(central, p) == legendre >= required
            count += 1
    return {"n_range": [1, max_n], "prime_valuation_comparisons": count,
            "status": "all exact comparisons passed"}


def hb(beta, height_power):
    return (3 * (1 - beta) + height_power * (3 - 2 * beta)) / (2 - beta)


def jutila(beta, height_power):
    return (1 + height_power) * (7 - 6 * beta) / (6 - 4 * beta)


def main():
    beta = F(3, 4)
    table = []
    for a in [F(0), F(1, 10), F(1, 5), F(1, 4), F(1, 3)]:
        table.append({"beta": str(beta), "a_in_H_equals_X_power_a": str(a),
                      "HB_X_exponent_before_epsilon": str(hb(beta, a)),
                      "Jutila_X_exponent_before_epsilon": str(jutila(beta, a))})
    # Exact identities, sampled only as an implementation check. Their algebraic
    # derivation for all parameters is written out in the companion note.
    for b in [F(2, 3), F(3, 4), F(4, 5), F(9, 10)]:
        for a in [F(0), F(1, 10), F(1, 4)]:
            assert 1 - hb(b, a) == (2*b - 1 - a*(3 - 2*b))/(2-b)
            assert 1 - jutila(b, a) == (2*b - 1 - a*(7 - 6*b))/(6-4*b)
    print(json.dumps({
        "arithmetic": "exact integers and rational fractions",
        "chebyshev_finite_checks": binomial_checks(512),
        "height_comparison": table,
        "fixed_height_beta_three_quarters": {
            "HB": str(hb(beta, F(0))),
            "Jutila": str(jutila(beta, F(0))),
            "outline_elementary_bad_prime_exponent": str(1-(beta-F(1,2))/18)},
        "strict_polynomial_height_thresholds_at_beta_three_quarters": {
            "HB": str((2*beta-1)/(3-2*beta)),
            "Jutila": str((2*beta-1)/(7-6*beta))},
        "scope": "Height comparisons use the cited real-character theorems. No complex-twist zero-density extension or Lean build is asserted. Finite checks supplement the written proofs."
    }, indent=2))


if __name__ == "__main__":
    main()
