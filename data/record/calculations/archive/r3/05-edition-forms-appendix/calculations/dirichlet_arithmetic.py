#!/usr/bin/env python3
"""Exact arithmetic behind the revised Dirichlet endpoint. Standard library only.

Run: python3 calculations/dirichlet_arithmetic.py
The proof for every modulus is in edition/sec-dirichlet.tex. These finite examples
check its arithmetic and the complete Euler product for chi_4.
"""
from fractions import Fraction
from math import gcd, isqrt
import json


def primes_dividing(n):
    result = []
    p = 2
    while p * p <= n:
        if n % p == 0:
            result.append(p)
            while n % p == 0:
                n //= p
        p = 3 if p == 2 else p + 2
    if n > 1:
        result.append(n)
    return result


def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    return all(n % p for p in range(3, isqrt(n) + 1, 2))


def chi4(n):
    return 0 if n % 2 == 0 else (1 if n % 4 == 1 else -1)


examples = []
for q in (1, 4, 6, 9, 17):
    Q = 18480 * q
    a = Q // 2 - 1
    d = next(a + k * Q for k in range(1000) if is_prime(a + k * Q))
    support = primes_dividing(Q)
    assert gcd(a, Q) == 1 and a % 8 == 7 and d % 8 == 7
    assert 2 * (d + 1) % Q == 0 and (d + 1) % Q != 0
    assert all((-d) % p == 1 for p in support if p != 2)
    residue = Fraction(1)
    for p in primes_dividing(q):
        residue *= Fraction(p - 1, p)
    examples.append({
        "q": q, "enlarged_modulus": Q, "admissible_residue": a,
        "first_prime_in_nonnegative_progression": d,
        "prime_support": support,
        "new_prime_support": [p for p in support if q % p],
        "principal_residue_at_original_modulus": str(residue),
    })

Q4 = 18480 * 4
factors = [{"p": p, "chi4_p": chi4(p)} for p in primes_dividing(Q4) if 4 % p]
assert Q4 == 2**6 * 3 * 5 * 7 * 11
assert factors == [{"p": 3, "chi4_p": -1}, {"p": 5, "chi4_p": 1},
                   {"p": 7, "chi4_p": -1}, {"p": 11, "chi4_p": -1}]
print(json.dumps({"modulus_examples": examples, "chi4_induction_factors": factors,
                  "all_assertions_passed": True}, indent=2))
