#!/usr/bin/env python3
"""Exact checks for the new theta-valuation corollary.

Run: python3 theta_valuation_checks.py
Only Python's standard library is required.

The coefficient experiment takes place in Q[pi]/(pi^(p^2-1)-p),
with its Eisenstein p-adic valuation. It tests the formal-series argument;
it is not a computation of a CM theta function or a Lean replay.
"""
from fractions import Fraction
from math import comb, factorial
import json


def vp_int(a, p):
    if not a:
        raise ValueError("valuation of zero")
    n = 0
    while a % p == 0:
        a //= p
        n += 1
    return n


def vp_rat(a, p):
    return vp_int(a.numerator, p) - vp_int(a.denominator, p)


def vp_factorial(n, p):
    v = 0
    while n:
        n //= p
        v += n
    return v


def digit_sum(n, p):
    s = 0
    while n:
        n, d = divmod(n, p)
        s += d
    return s


def prediction(p, m):
    n = (p + 1) * m
    v = vp_factorial(n, p) - vp_factorial(m, p) - m
    digital = Fraction(m + digit_sum(m, p) - digit_sum(n, p), p - 1)
    binomial = (vp_factorial(m, p) + vp_factorial(n, p)
                - vp_factorial(m, p) - vp_factorial(p*m, p))
    assert digital == v == binomial
    return v


class EisensteinField:
    """Sparse exact arithmetic; x = sum a_r*pi^r, 0 <= r < e."""

    def __init__(self, p):
        self.p = p
        self.e = p*p - 1

    def monomial(self, a, power=0):
        a = Fraction(a)
        if not a:
            return {}
        q, r = divmod(power, self.e)
        return {r: a * Fraction(self.p)**q}

    def add(self, a, b):
        c = dict(a)
        for r, b_r in b.items():
            c[r] = c.get(r, 0) + b_r
            if not c[r]:
                del c[r]
        return c

    def scale(self, a, b, power=0):
        c = {}
        for r, a_r in a.items():
            c = self.add(c, self.monomial(a_r*b, r+power))
        return c

    def valuation(self, a):
        if not a:
            return None
        # Distinct r give distinct fractional parts, so no cancellation
        # between distinct basis terms can raise this minimum.
        return min(Fraction(vp_rat(a_r, self.p)) + Fraction(r, self.e)
                   for r, a_r in a.items())


def series_check(p, max_m, dirty=False):
    """Check W exp(c Xi) using E'=c Xi' E, independently of dominance.

    c=pi^(p+1)/p. Xi has a unit coefficient at r=p+1. Higher
    coefficients and nonconstant W test terms that the proof discards.
    In dirty=True, Xi also has p-divisible coefficients below r.
    """
    field = EisensteinField(p)
    r, top = p + 1, (p + 1)*max_m
    xi = {r: 1, r+1: 2, 2*r: p+1, 3*r-1: -1}
    if dirty:
        xi.update({1: p, 2: -2*p, r-1: 3*p})
    W = {0: 1, 1: 2, 2: -1, r+2: p+1}
    exp = [field.monomial(1)] + [{} for _ in range(top)]
    for n in range(1, top+1):
        acc = {}
        for j, xi_j in xi.items():
            if j <= n:
                acc = field.add(acc, field.scale(
                    exp[n-j], Fraction(j*xi_j, n*p), r))
        exp[n] = acc
    rows = []
    for m in range(1, max_m+1):
        n = r*m
        coeff = {}
        for j, W_j in W.items():
            if j <= n:
                coeff = field.add(coeff, field.scale(exp[n-j], W_j))
        observed = field.valuation(coeff) + vp_factorial(n, p) - Fraction(n, field.e)
        expected = prediction(p, m)
        assert observed == expected, (p, m, observed, expected)
        rows.append({"m": m, "n": n, "observed_v": str(observed), "predicted_v": expected})
    return {"p": p, "max_m": max_m, "lower_p_divisible_terms": dirty,
            "checked": len(rows), "rows": rows}


def main():
    cases = [series_check(3, 18, False), series_check(3, 18, True),
             series_check(5, 12, False), series_check(5, 12, True),
             series_check(19, 22, False), series_check(19, 22, True)]
    identities = 0
    for p in [3, 5, 7, 11, 13, 19, 23]:
        for m in range(1, 1001):
            prediction(p, m)
            identities += 1
        assert all(prediction(p, m) == 0 for m in range(1, p))
        for e in range(6):
            assert prediction(p, p**e) == (p**e-1)//(p-1)
    print(json.dumps({
        "scope": "Exact formal-series and integer-arithmetic checks; no CM theta replay and no Lean compilation.",
        "field": "Q_p(pi), pi^(p^2-1)=p; v_p(pi)=1/(p^2-1)",
        "coefficient_experiments": cases,
        "total_exact_coefficients_checked": sum(c['checked'] for c in cases),
        "factorial_digit_binomial_identities_checked": identities,
        "p19_examples": [{"m": m, "n": 20*m, "theta_v": prediction(19, m),
                          "elliptic_floor": (20*m*19)//360}
                         for m in [1, 18, 19, 20, 37, 361]],
        "all_checks_passed": True,
    }, indent=2))


if __name__ == '__main__':
    main()
