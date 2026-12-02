#!/usr/bin/env python3
"""Exact linear models for packet 10. No CM derivative values are asserted here."""
from fractions import Fraction as F
from math import factorial


def transpose(a):
    return [list(x) for x in zip(*a)]


def mm(a, b):
    return [[sum(x * y for x, y in zip(row, col)) for col in zip(*b)] for row in a]


def ident(n):
    return [[F(i == j) for j in range(n)] for i in range(n)]


def det(a):
    a = [[F(x) for x in row] for row in a]
    ans = F(1)
    for i in range(len(a)):
        k = next((k for k in range(i, len(a)) if a[k][i]), None)
        if k is None:
            return F(0)
        if i != k:
            a[i], a[k] = a[k], a[i]
            ans = -ans
        pivot = a[i][i]
        ans *= pivot
        for k in range(i + 1, len(a)):
            q = a[k][i] / pivot
            for j in range(i + 1, len(a)):
                a[k][j] -= q * a[i][j]
            a[k][i] = 0
    return ans


def valuation(q, p):
    q = F(q)
    if q == 0:
        raise ValueError("valuation of zero is not used")
    n, d = abs(q.numerator), q.denominator
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    while d % p == 0:
        d //= p
        v -= 1
    return v


def circulant(row):
    return [[F(row[(c - b) % 3], 2) for b in range(3)] for c in range(3)]


def diagonal_blocks(a, copies):
    n = len(a)
    return [[a[i % n][j % n] if i // n == j // n else F(0)
             for j in range(n * copies)] for i in range(n * copies)]


print("COMMON MULTIPLIER COUNTERMODEL")
primes = (2, 3, 5, 7, 11)
for N in (1, 2, 6):
    vals = [F(1, (p + 1) ** N) for p in primes]
    assert all(valuation(h, p) == 0 for h, p in zip(vals, primes))
    assert all(h <= F(1, 3 ** N) for h in vals)
    print(f"N={N}: local valuations all zero; max H_l={max(vals)}=3^(-N)")
print("General reason: l does not divide l+1, and l+1 >= 3 for every prime l.")
print("A multiplier allowed to depend on l would give the constant family 1 cost -N log 3.")

print("\nTWO PLACES ABOVE 5 IN Q(i)")
roots = [r for r in range(25) if (r * r + 1) % 25 == 0]
assert roots == [7, 18]
vals = [valuation(2 + r, 5) for r in roots]
assert vals == [0, 1]
print(f"roots of X^2+1 modulo 25: {roots}")
print(f"valuations of 2+i at these places: {vals}; absolute values: 1 and 1/5")
print("Norm(2+i)=(2+i)(2-i)=5; the place with i=3 modulo 5 is the divisible one.")

print("\nINDEX ENTERS BOTH HERMITIAN SLOTS")
y = [[F(1, 5), F(0)], [F(0), F(1)]]
u = [[F(5), F(0)], [F(0), F(1)]]
h = det(mm(transpose(y), y))
assert h == F(1, 25) and det(u) == 5
assert h * det(u) ** 2 == 1
assert mm(y, u) == ident(2)
print(f"Gram determinant={h}; carrying determinant={det(u)}; corrected determinant={h * det(u) ** 2}")
print("Thus c=-2 log 5 and delta=log 5 give c+2 delta=0.")

print("\nTHREE-CLASS CHAIN MODEL, USING DEGREES 2 AND 3")
m2, m3 = circulant([2, 1, 1]), circulant([1, 2, 2])
p2, p3 = mm(transpose(m2), m2), mm(transpose(m3), m3)
pi = [[p2[i][j] / factorial(2) + p3[i][j] / factorial(3)
       for j in range(3)] for i in range(3)]
assert mm(m2, m3) == mm(m3, m2)
assert pi[0][0] + 2 * pi[0][1] == F(73, 24)
assert pi[0][0] - pi[0][1] == F(1, 6)
assert det(pi) == F(73, 864)
print(f"Pi first row={pi[0]}; Fourier eigenvalues=73/24, 1/6, 1/6; det Pi={det(pi)}")
x = ident(9)
for i in range(1, 9):
    x[i][i-1] = 1
assert det(x) == 1
pi_power = ident(3)
for m in (1, 2, 3):
    gram = mm(mm(transpose(x), diagonal_blocks(pi_power, 3)), x)
    actual = det(gram)
    expected = det(pi) ** (3 * (m - 1))
    assert actual == expected
    print(f"m={m}: H_m={actual}; verified H_m=H_1(det Pi)^(3(m-1))")
    pi_power = mm(pi_power, pi)
print("Scope: structural rational model only; the CM entries and degrees 25,27 are not evaluated.")
print("\nAll exact checks passed.")
