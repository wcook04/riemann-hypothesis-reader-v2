#!/usr/bin/env python3
"""Exact toy verification of (9.6), including the ramified prime.

Run: python3 calculations/two_scale_true_weights.py
Only the Python standard library is used. Logarithms of primes and c_1,c_Q
are formal symbols with rational coefficients. This checks the elementary
counting and centring identity, not the existence of admissible Lean Data.
"""
from collections import defaultdict
from fractions import Fraction as F
from math import gcd

Q, q, d = 8, 32, 7
a, x, x1 = 1600, 8, 20
units = [t for t in range(q) if gcd(t, q) == 1]
phi_a = [t for t in units if t % Q == 1]
phi_b = [7, 23]
A0, B0, f = len(phi_a), len(phi_b), len(units)
phi_Q = sum(gcd(t, Q) == 1 for t in range(Q))


def factors(n):
    out = {}
    p = 2
    while p * p <= n:
        while n % p == 0:
            out[p] = out.get(p, 0) + 1
            n //= p
        p += 1
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out


def character(n):
    if n % d == 0:
        return 0
    return 1 if pow(n % d, (d - 1) // 2, d) == 1 else -1


def weight(n):
    fac = factors(n)
    if len(fac) != 1:
        return None, 0
    p = next(iter(fac))
    return p, 1 - character(n)


def scaled(v, c):
    return {k: F(c) * z for k, z in v.items() if z}


def plus(*vs):
    out = defaultdict(F)
    for v in vs:
        for k, z in v.items():
            out[k] += z
    return {k: z for k, z in out.items() if z}


def log_integer(n):
    return {f"log({p})": F(e) for p, e in factors(n).items()}


def kappa(t):
    return F(a, x) if t in phi_b else F(a, x1)


def positive(t):
    return max(F(0), t)


def S(modulus, cutoff):
    out = defaultdict(F)
    for n in range(1, cutoff + 1):
        p, w = weight(n)
        if w and n % modulus == 1 % modulus:
            out[f"log({p})"] += w * (F(1, n) - F(1, cutoff))
    return dict(out)


def R(modulus, cutoff, constant):
    totient = sum(gcd(t, modulus) == 1 for t in range(modulus))
    return plus(S(modulus, cutoff), scaled(log_integer(cutoff), -F(1, totient)),
                {constant: F(-1)})


raw = defaultdict(F)
rows = []
for n in range(1, a + 1):
    p, w = weight(n)
    left = sum((positive(F(a, n) - kappa((-n * t) % q)) for t in phi_a), F(0))
    long = positive(F(a, n) - F(a, x1))
    short = positive(F(a, n) - F(a, x))
    right = A0 * long + (B0 * (short - long) if n % Q == 1 else 0)
    if gcd(n, q) != 1:
        assert w == 0
    else:
        assert left == right, (n, left, right)
    assert w * left == w * right
    if w and left:
        raw[f"log({p})"] += w * left
        rows.append((n, w, left, w * left))

mean_log = scaled(plus(*(log_integer(int(kappa(t))) for t in units)), F(1, f))
main = scaled(plus(log_integer(a), scaled(mean_log, -1), {"c_1": F(1)}), a)
left_rem = plus(raw, scaled(main, -A0))
right_rem = scaled(plus(scaled(plus(R(Q, x, "c_Q"), scaled(R(Q, x1, "c_Q"), -1)), B0),
                       scaled(R(1, x1, "c_1"), A0)), a)
assert left_rem == right_rem
assert "c_Q" not in right_rem
assert left_rem["log(7)"] == F(4160, 7)

print(f"Q={Q}, q={q}, d={d}, a={a}, x={x}, x1={x1}")
print(f"Phi_a={phi_a}; Phi_b={phi_b}; A0={A0}; B0={B0}; f={f}; phi(Q)={phi_Q}")
print("All 1600 weighted term identities agree exactly.")
print("Nonzero terms: n, lambda(n)/log(p), unweighted ramp total, coefficient of log(p)")
for row in rows:
    print("  " + ", ".join(map(str, row)))
print("Both sides of (9.6), as rational coefficients of formal symbols:")
for k in sorted(left_rem):
    print(f"  {k}: {left_rem[k]}")
print("The coefficient of c_Q cancels to zero.")
print("The ramified n=d=7 term contributes (4160/7)*log(7) on both sides.")
print("Scope: the residue and split-prime hypotheses hold in this toy; the large-scale admissible-data hypotheses are not imposed.")
