#!/usr/bin/env python3
"""Independent exact checks for the Step 9 return.

Run from the return root with `python3 calculations/audit_arithmetic.py`.
The residue example is a finite model of the two-scale identity. It is not an
admissible automorphic datum: its Q=48 is smaller than the prescribed modulus.
No floating-point evaluation is needed for any assertion.
"""

from collections import defaultdict
from fractions import Fraction
from math import gcd

import sympy as sp


def compare_affine_budgets():
    n, D, h, E, I = sp.symbols("n D h E I", positive=True)
    direct = ((n - D) * h + (3 * D + n) * E + 2 * D * I) / n
    strong = 4 * E + 2 * I + (D / n - 1) * (3 * E + 2 * I - h)
    assert sp.simplify(direct - strong) == 0
    print("SYMBOLIC CANCELLATION: difference is 0")
    print("m rem <= 4E + 2I + (D/n - 1)(3E + 2I - h)")
    print("Under h>=3E+2I and 0<n<=D: m rem <=4E+2I")
    assert 2**396 >= 63
    print("L>=2 and x>=L^100 imply x^4/L^4>=L^396>=63")
    bound = Fraction(44) + Fraction(40, 45)
    assert bound < 45
    print("At L>=45, using log(2+b^-2)<2: coefficient <=", bound, "<45<=L")


def single_integer_ledger():
    # These are abstract logarithmic budgets. They are not asserted to arise
    # from a particular integer or an actual character-weighted prime sum.
    a, centred, S = Fraction(1), Fraction(1), Fraction(9, 10)
    forced, log_size = Fraction(9, 10), Fraction(19, 20)
    finite_error, size_error = Fraction(0), Fraction(1, 1000)
    R = S - centred
    unused = log_size - forced
    assert forced >= a * S - finite_error
    assert log_size <= a * centred + size_error
    assert unused >= 0
    assert a * R + unused <= size_error + finite_error
    assert unused == 50 * size_error
    print("SIGNED-REMAINDER LEDGER:")
    print("  a=1, centred main term=1, S=9/10, forced logarithm=9/10, log size=19/20")
    print("  R=", R, ", unused=", unused, ", total allowed error=", size_error + finite_error, sep="")
    print("  Both displayed size/divisibility bounds hold; unused = 50 times the allowed error")
    print("  This is a countermodel to the deduction from those two inequalities alone.")


def primes_upto(n):
    sieve = [True] * (n + 1)
    sieve[0] = sieve[1] = False
    for p in range(2, n + 1):
        if sieve[p]:
            for k in range(p * p, n + 1, p):
                sieve[k] = False
    return [p for p, yes in enumerate(sieve) if yes]


def finite_two_scale():
    Q, q, d, x, x1 = 48, 144, 23, 600, 1000
    b = q * x1
    a = x * b
    units = [u for u in range(q) if gcd(u, q) == 1]
    phi_a = [u for u in units if u % Q == 1]
    phi_b = {47}
    A0, B0 = len(phi_a), len(phi_b)
    assert A0 == 3 and B0 == 1 and len(units) == 48
    assert d % Q == Q // 2 - 1
    assert all(u % Q == Q - 1 for u in phi_b)

    def chi(n):
        r = pow(n % d, (d - 1) // 2, d)
        return -1 if r == d - 1 else r

    assert chi(2) == chi(3) == 1

    def weight(tau):
        return b if tau in phi_b else a // x1

    def ramp(cutoff, n):
        return max(Fraction(1, n) - Fraction(1, cutoff), 0)

    # Store coefficients of log(p) as rational numbers. The common factor a is
    # divided out so the output is reasonably sized.
    direct, rhs = defaultdict(Fraction), defaultdict(Fraction)
    raw_terms = {}
    nonzero_powers = 0
    for p in primes_upto(x1):
        n = p
        while n <= x1:
            lam = 1 - chi(n)
            if lam:
                assert gcd(n, q) == 1
                k = sum((-n * tau) % q in phi_b for tau in phi_a)
                assert k == (B0 if n % Q == 1 else 0)
                left = sum(
                    max(Fraction(1, n) - Fraction(weight((-n * tau) % q), a), 0)
                    for tau in phi_a
                ) * lam
                right = (
                    A0 * ramp(x1, n)
                    + (B0 * (ramp(x, n) - ramp(x1, n)) if n % Q == 1 else 0)
                ) * lam
                assert left == right, n
                direct[p] += left
                rhs[p] += right
                raw_terms[n] = (k, left)
                nonzero_powers += 1
            else:
                # Non-units can only contribute at powers of 2 or 3, whose
                # character values are 1. All such weighted terms vanish.
                if gcd(n, q) != 1:
                    assert p in (2, 3)
            n *= p
    assert direct == rhs
    assert raw_terms[d][0] == 0
    assert raw_terms[d * d][0] == 1
    print("EXACT TWO-SCALE MODEL:")
    print(f"  Q={Q}, q={q}, d={d}, x={x}, x1={x1}, b={b}, a={a}")
    print(f"  Phi_a={phi_a}, Phi_b={sorted(phi_b)}, f={len(units)}")
    print(f"  {nonzero_powers} nonzero prime-power terms; every rational coefficient matches")
    print("  sum_tau s_fin(a,tau)/a = A0 S1(x1)+B0(SQ(x)-SQ(x1))")
    print("  d term, number of short ramps and coefficient of log(d):", raw_terms[d])
    print("  d^2 term, number of short ramps and coefficient of log(d):", raw_terms[d * d])
    print("  total ramified coefficient:", direct[d])
    print("  This model tests the finite identity; it does not instantiate the automorphic construction.")


if __name__ == "__main__":
    compare_affine_budgets()
    single_integer_ledger()
    finite_two_scale()
