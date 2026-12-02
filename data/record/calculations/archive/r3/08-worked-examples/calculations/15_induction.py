#!/usr/bin/env python3
"""Step 15: induced chi_4 values and the distinct principal residue.

Euler factors and convergent-series interval endpoints use exact Fractions.
Direct character sums use Decimal directed rounding and a rigorous tail bound
B/N^s from the maximum absolute partial sum B of one complete period.
Run: python3 calculations/15_induction.py
"""
from decimal import Decimal, localcontext, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction as F
from math import gcd

Q = 18480
modulus = 4 * Q


def chi4(n):
    return 0 if n % 2 == 0 else (1 if n % 4 == 1 else -1)


def dec(x, rounding):
    with localcontext() as ctx:
        ctx.prec = 60
        ctx.rounding = rounding
        return Decimal(x.numerator) / Decimal(x.denominator)


def atan_interval(b, terms):
    """The alternating series at 1/b gives exact enclosing endpoints."""
    partial = sum((F((-1)**k, (2*k+1)*b**(2*k+1)) for k in range(terms)), F(0))
    next_term = F((-1)**terms, (2*terms+1)*b**(2*terms+1))
    return min(partial, partial + next_term), max(partial, partial + next_term)


def catalan_interval(terms):
    """Euler's transform; positive differences give a tail at most 2^-terms.

    The kth difference is integral_0^1 (-log x)(1-x^2)^k dx, in [0,1].
    Therefore 0 <= sum_(k>=terms) difference_k/2^(k+1) <= 2^-terms.
    """
    differences = [F(1, (2*k+1)**2) for k in range(terms)]
    partial = F(0)
    for k in range(terms):
        assert 0 < differences[0] <= 1
        partial += differences[0] / 2**(k+1)
        differences = [differences[j] - differences[j+1] for j in range(len(differences)-1)]
    return partial, partial + F(1, 2**terms)


factors = {}
print(f"chi_4 induced to {modulus}=2^6*3*5*7*11; the new primes are 3,5,7,11.")
for s in (1, 2):
    factors[s] = F(1)
    row = []
    for p in (3, 5, 7, 11):
        term = 1 - F(chi4(p), p**s)
        factors[s] *= term
        row.append(str(term))
    print(f"s={s}: factors={row}; product={factors[s]}.")
assert factors[1] == F(512, 385) and factors[2] == F(19520, 17787)
residue = F(1)
for p in (2, 3, 5, 7, 11):
    residue *= 1 - F(1, p)
phi = sum(gcd(n, modulus) == 1 for n in range(1, modulus+1))
assert residue == F(phi, modulus) == F(16, 77)
print(f"Principal character: phi({modulus})={phi}; residue at s=1 is {residue}.")

a5 = atan_interval(5, 60)
a239 = atan_interval(239, 20)
pi_interval = 16*a5[0] - 4*a239[1], 16*a5[1] - 4*a239[0]
assert pi_interval[1] - pi_interval[0] < F(1, 10**80)
predicted_1 = tuple(F(128, 385) * x for x in pi_interval)
cat = catalan_interval(110)
predicted_2 = tuple(factors[2] * x for x in cat)
print("Nonprincipal value at 1: L(1,chi_4 induced)=(512/385)*(pi/4)=128*pi/385.")
print("A Machin-series interval for this exact value:")
print("[", dec(predicted_1[0], ROUND_FLOOR), ",", dec(predicted_1[1], ROUND_CEILING), "]")
print("A rational Euler-transform interval for (19520/17787)*L(2,chi_4):")
print("[", dec(predicted_2[0], ROUND_FLOOR), ",", dec(predicted_2[1], ROUND_CEILING), "]")

values = [chi4(n) if gcd(n, modulus) == 1 else 0 for n in range(1, modulus+1)]
assert sum(values) == 0
partial = B = 0
for v in values:
    partial += v
    B = max(B, abs(partial))
N = 10 * modulus
print(f"Direct independent character sums use N={N} and partial-sum bound B={B}.")
for s, predicted in ((1, predicted_1), (2, predicted_2)):
    endpoints = []
    for rounding, direction in ((ROUND_FLOOR, -1), (ROUND_CEILING, 1)):
        with localcontext() as ctx:
            ctx.prec = 60
            ctx.rounding = rounding
            partial_sum = Decimal(0)
            for block in range(10):
                offset = block * modulus
                for r, value in enumerate(values, 1):
                    if value:
                        partial_sum += Decimal(value) / Decimal((offset+r)**s)
            endpoint = partial_sum + Decimal(direction*B) / Decimal(N**s)
            endpoints.append(endpoint)
    predicted_lo = dec(predicted[0], ROUND_FLOOR)
    predicted_hi = dec(predicted[1], ROUND_CEILING)
    assert endpoints[0] <= predicted_lo <= predicted_hi <= endpoints[1]
    print(f"s={s}: direct interval=[{endpoints[0]}, {endpoints[1]}]")
    print(f"s={s}: predicted exact-product interval lies inside: True; tail <= {F(B,N**s)}.")
print("Checked conclusion: the nonprincipal value at 1 is positive and finite; the principal value has residue 16/77.")
print("The general induction identity is the analytic input; these computations check its stated small-character instance.")
