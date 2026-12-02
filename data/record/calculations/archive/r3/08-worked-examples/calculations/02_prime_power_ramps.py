#!/usr/bin/env python3
"""Step 2: exact arithmetic for the paper's prime powers and smoothing.

The coefficients of logarithms are exact Fractions. Primality is checked by
trial division, and the quadratic nonresidue by an exhaustive residue set.
Run: python3 calculations/02_prime_power_ramps.py
"""
from fractions import Fraction
from math import gcd, isqrt


def is_prime(n):
    return n >= 2 and all(n % k for k in range(2, isqrt(n) + 1))


Q, d, p = 18480, 9239, 21121
assert is_prime(d) and is_prime(p)
assert d % Q == Q // 2 - 1
assert gcd(p, d * Q) == 1
squares = {a * a % d for a in range(d)}
assert p % d not in squares
assert pow(p, (d - 1) // 2, d) == d - 1
print(f"Q={Q}, d={d}, p={p}; both d and p are prime.")
print(f"p mod d={p % d}, Euler residue={pow(p, (d - 1)//2, d)}, nonresidue=True.")
print("h | p^h mod Q | chi_d(p^h) | coefficient of log(p) admitted to the sum")
for h in range(1, 13):
    residue = pow(p, h, Q)
    char = -1 if h % 2 else 1
    admitted = 1 - char if residue == 1 else 0
    assert admitted == (2 if h % 6 == 3 else 0)
    print(f"{h} | {residue} | {char} | {admitted}")
n = p**3
y = 2 * n
ramp = Fraction(1, n) - Fraction(1, y)
contribution = 2 * ramp
assert contribution == Fraction(1, n)
print(f"At n=p^3={n}, y=2n={y}, ramp={ramp}.")
print(f"This prime power contributes ({contribution})*log({p}) to S_d(y).")
assert Fraction(1, n) - Fraction(1, n) == 0
print("At y=n its contribution is 0 exactly.")
n_ramified = d**2
assert pow(d, 2, Q) == 1 and d % Q != 1
ramified_coefficient = Fraction(1, n_ramified) - Fraction(1, 2 * n_ramified)
print(f"At y=2*d^2={2*n_ramified}, the ramified square contributes ({ramified_coefficient})*log({d}).")
print("Smoothing-transform check for an arbitrary single n=13:")
for s in (2, 3, 4):
    term1 = Fraction(1, 13**s * (s - 1))
    term2 = Fraction(1, 13**s * s)
    transform = term1 - term2
    assert transform == Fraction(1, 13**s * s * (s - 1))
    print(f"s={s}: integral_13^infinity (1/13-1/y)*y^(-s)dy = {term1} - {term2} = {transform}.")
print("Checked conclusion: impose the progression on the entire prime power, then apply its character weight and ramp.")

