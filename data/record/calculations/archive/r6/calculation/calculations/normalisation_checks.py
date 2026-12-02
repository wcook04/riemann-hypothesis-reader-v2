"""Exact arithmetic diagnostics for notes/NORMALISATIONS.md.

Run from the return directory:
    python calculations/normalisation_checks.py

The proofs are in the note. These finite checks detect convention errors;
they do not prove a universal divisibility or analytic estimate.
Requires Python 3.9+ and only the standard library.
"""
from fractions import Fraction
from pathlib import Path
import json
import math


def vp_factorial(n, p):
    value = 0
    while n:
        n //= p
        value += n
    return value


def factor(n):
    result = {}
    p = 2
    while p * p <= n:
        while n % p == 0:
            result[p] = result.get(p, 0) + 1
            n //= p
        p += 1
    if n > 1:
        result[n] = result.get(n, 0) + 1
    return result


def phi(n):
    result = n
    for p in factor(n):
        result = result // p * (p - 1)
    return result


def discriminant_check(q, d):
    assert math.gcd(q, d) == 1 and len(factor(d)) == 1
    f = phi(q)
    cyclotomic = {p: f * e - f // (p - 1) for p, e in factor(q).items()}
    composite = {p: 2 * e for p, e in cyclotomic.items()}
    composite[d] = composite.get(d, 0) + f
    root = {p: Fraction(e, 2 * f) for p, e in composite.items()}
    displayed = {p: Fraction(e) - Fraction(1, p - 1) for p, e in factor(q).items()}
    displayed[d] = displayed.get(d, Fraction()) + Fraction(1, 2)
    assert root == displayed
    return dict(q=q, d=d, degree=2*f,
                cyclotomic_discriminant_prime_exponents=cyclotomic,
                root_discriminant_prime_exponents={str(p): str(e) for p, e in root.items()},
                displayed_formula_matches=True)


exceptions = []
for p in [2, 3, 5, 7, 11, 19]:
    n = p*p - 1
    actual = vp_factorial(n, p)
    floor_bound = (n*p) // (p*p - 1)
    assert actual == p - 1 and floor_bound == p
    exceptions.append(dict(p=p, n=n, factorial_valuation=actual,
                           trace_condition_floor=floor_bound, deficit=1))

# Product formula for a=(2+i)^2=3+4i in Q(i): norm=25.
# The split primes above 5 have (e,f,ord)=(1,1,2),(1,1,0).
split = [(1,1,2), (1,1,0)]
ideal_exponent = sum(f*order for e,f,order in split)
embedding_exponent = sum(e*f*Fraction(order,e) for e,f,order in split)
assert ideal_exponent == embedding_exponent == 2

# For a=2 in Q(i), (2)=(1+i)^2: e=2,f=1,ord=2.
ramified = [(2,1,2)]
ramified_ideal = sum(f*order for e,f,order in ramified)
ramified_embedding = sum(e*f*Fraction(order,e) for e,f,order in ramified)
assert ramified_ideal == ramified_embedding == 2

# Lemniscate Gamma identities, comparing coefficients of Gamma(1/4)^2/sqrt(pi).
# Gamma(1/4)Gamma(3/4)=pi*sqrt(2), so omega_CS=Gamma(1/4)^2/sqrt(2*pi).
# varpi=Gamma(1/4)^2/(2*sqrt(2*pi)); the ratio is exactly 2.
period_ratio = Fraction(1,1) / Fraction(1,2)
assert period_ratio == 2

report = {
    "status": "all_exact_checks_passed",
    "scope": "Finite diagnostics; the accompanying note contains the general arguments.",
    "factorial_exception": exceptions,
    "discriminants": [discriminant_check(120,23), discriminant_check(18480,9239)],
    "product_formula": {
        "field": "Q(i)",
        "split_example": {"a": "3+4i", "norm": 25, "log5_coefficient": ideal_exponent,
                          "embedding_coefficient": str(embedding_exponent)},
        "ramified_example": {"a": "2", "norm": 4, "log2_coefficient": ramified_ideal,
                             "embedding_coefficient": str(ramified_embedding)},
    },
    "lemniscate_period_ratio_omega_CS_over_varpi": str(period_ratio),
    "finite_factorial_inequality": "Proved by concavity in notes/NORMALISATIONS.md; no floating-point test is substituted for the proof.",
}
out = Path(__file__).with_name("normalisation_checks.output.json")
out.write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
