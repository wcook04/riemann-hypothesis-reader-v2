#!/usr/bin/env python3
"""Exact arithmetic consequences of the proved normal-form valuation formula.

Run from this directory: python theta_progressions.py
No numerical approximation or p-adic truncation is used. This checks the
arithmetic consequences of the written theorem, not the Lean kernel.
"""
import csv
import json
from math import factorial, comb, isqrt
from pathlib import Path


def prime(p):
    return p >= 2 and all(p % q for q in range(2, isqrt(p) + 1))


def vp(a, p):
    if a == 0:
        raise ValueError("infinite valuation")
    v = 0
    while a % p == 0:
        a //= p
        v += 1
    return v


def factorial_vp(n, p):
    v = 0
    while n:
        n //= p
        v += n
    return v


def digit_sum(n, p):
    s = 0
    while n:
        n, r = divmod(n, p)
        s += r
    return s


def main():
    d, cutoff = 9239, 480
    assert prime(d) and d % 8 == 7 and d % 18480 == 9239
    ps = [p for p in range(3, 72) if prime(p) and
          pow((-d) % p, (p - 1) // 2, p) == p - 1]
    assert ps == [19, 23, 29, 31, 41, 47, 59, 61, 67, 71]
    rows, summary = [], []
    for p in ps:
        block = []
        for m in range(1, cutoff // (p + 1) + 1):
            n = m * (p + 1)
            value = factorial_vp(n, p) - m - factorial_vp(m, p)
            assert value == vp(factorial(n), p) - m - vp(factorial(m), p)
            assert value == factorial_vp(m, p) + vp(comb(n, m), p)
            assert value == (m + digit_sum(m, p) - digit_sum(n, p)) // (p - 1)
            assert (value == 0) == (m < p)
            floor = n * p // (p * p - 1)
            row = dict(p=p, m=m, n=n, theta_valuation=value,
                       elliptic_floor=floor, floor_shortfall=floor - value)
            assert value < floor
            block.append(row)
            rows.append(row)
        summary.append(dict(p=p, pairs=len(block),
                            units=sum(r['theta_valuation'] == 0 for r in block),
                            nonunits=sum(r['theta_valuation'] > 0 for r in block),
                            minimum_valuation=min(r['theta_valuation'] for r in block),
                            maximum_valuation=max(r['theta_valuation'] for r in block)))
    assert len(rows) == 124
    assert sum(r['theta_valuation'] == 0 for r in rows) == 118
    assert [r['n'] for r in rows if r['theta_valuation']] == [380, 400, 420, 440, 460, 480]
    assert all(r['p'] == 19 and r['theta_valuation'] == 1
               for r in rows if r['theta_valuation'])
    # Check the residue-extension arithmetic and strict-gap condition in
    # the entire requested range. This does not assume the initial unit.
    residues = []
    for p in ps:
        for n in range(2, cutoff + 1, 2):
            m, r = divmod(n, p + 1)
            if r < p:
                assert r < (p - 2) * (p + 1)
                value = factorial_vp(n, p) - m - factorial_vp(m, p)
                assert value >= 0
                residues.append(dict(p=p, n=n, m=m, r=r,
                                     value_if_initial_derivative_is_unit=value))
    here = Path(__file__).resolve().parent
    with (here / 'theta_progressions.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    output = dict(discriminant=-d, cutoff=cutoff, inert_primes=ps,
                  pair_count=len(rows), unit_pairs=118,
                  strict_shortfalls=len(rows), summaries=summary,
                  nonunits=[r for r in rows if r['theta_valuation']],
                  theorem_scope="Every p-adic embedding of the normalised CM theta coefficients; one value per (p,n), not a census over prime ideals of an unidentified coefficient field.",
                  proof_basis="Proposition prop:theta-multiples and the canonical normal form in the returned sec-cm.tex.",
                  full_requested_even_pair_count=2400,
                  pairs_not_settled_by_multiples=2400-len(rows),
                  residue_formula_checks=len(residues),
                  exclusions="The residue formula requires the separately checked unit initial derivative. No such assumption is silently imposed on the 2276 other pairs.")
    (here / 'theta_progressions.json').write_text(json.dumps(output, indent=2) + '\n')
    print(json.dumps(output, indent=2))


if __name__ == '__main__':
    main()
