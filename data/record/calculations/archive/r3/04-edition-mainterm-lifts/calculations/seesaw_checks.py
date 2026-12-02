#!/usr/bin/env python3
"""Exact illustrative checks for Section 11; standard library only.

Command: python3 calculations/seesaw_checks.py
The finite-dimensional examples illustrate identities. They do not instantiate
the full asymptotic parameter conditions or replay any Lean declaration.
"""
from fractions import Fraction as F


def identity(n):
    return [[int(i == j) for j in range(n)] for i in range(n)]


def add(a, b):
    return [[x + y for x, y in zip(ar, br)] for ar, br in zip(a, b)]


def sub(a, b):
    return [[x - y for x, y in zip(ar, br)] for ar, br in zip(a, b)]


def mul(a, b):
    return [[sum(x * y for x, y in zip(ar, bc)) for bc in zip(*b)] for ar in a]


def rank(a):
    a = [[F(x) for x in row] for row in a]
    pivot = 0
    for col in range(len(a[0])):
        row = next((i for i in range(pivot, len(a)) if a[i][col]), None)
        if row is None:
            continue
        a[pivot], a[row] = a[row], a[pivot]
        denom = a[pivot][col]
        a[pivot] = [x / denom for x in a[pivot]]
        for i in range(len(a)):
            if i != pivot:
                coeff = a[i][col]
                a[i] = [x - coeff * y for x, y in zip(a[i], a[pivot])]
        pivot += 1
        if pivot == len(a):
            break
    return pivot


def tensor(a, b):
    return [[a[i][j] * b[k][l] for j in range(len(a[0])) for l in range(len(b[0]))]
            for i in range(len(a)) for k in range(len(b))]


def cmul(z, w):
    return (z[0] * w[0] - z[1] * w[1], z[0] * w[1] + z[1] * w[0])


def cnorm2(z):
    return z[0] ** 2 + z[1] ** 2


L = 4  # N - 1 for the illustrative prime N = 5.
I = identity(L)
T = [[int(i == (j + 1) % L) for j in range(L)] for i in range(L)]
power = I
total = [[0] * L for _ in range(L)]
for _ in range(L):
    total = add(total, power)
    power = mul(power, T)
difference = sub(I, T)
assert power == I
assert all(x == 0 for row in mul(total, difference) for x in row)
assert L - rank(total) == rank(difference) == 3
print('Cyclic scaling model: N=5, T^4=I.')
print('rank(I+T+T^2+T^3)=1; dim kernel=3; rank(I-T)=3.')
print('(I+T+T^2+T^3)(I-T)=0 exactly.')
double_difference = tensor(difference, difference)
assert rank(double_difference) == 9
print('Two independent scalings on dimension 16: ramified dimension 9; lower bound (1-2/4)*16=8.')

# P(u,v)=2 u^3 v^2+3 u v^4 and B takes the coefficient of v^2.
# After u -> 3u and v -> (2-i)v, its u^3 coefficient is 2*3^3*(2-i)^2.
z = (F(2), F(-1))
z_squared = cmul(z, z)
coefficient = (54 * z_squared[0], 54 * z_squared[1])
normaliser = (z_squared[0] / cnorm2(z_squared), -z_squared[1] / cnorm2(z_squared))
restored = cmul(normaliser, coefficient)
assert cnorm2(z) == 5
assert coefficient == (162, -216)
assert restored == (54, 0)
assert cnorm2(normaliser) == F(1, 25)
print('Branching model: P(u,v)=2u^3v^2+3uv^4, B=[v^2], z=2-i, |z|^2=5.')
print('B(P(3u,zv))=(162-216i)u^3; z^(-2) B(P(3u,zv))=54u^3.')
print('Squared normalising factor: |z^(-2)|^2=1/25=5^(-2).')

m, r = 2, 3
k, t = r + 1 - m, 5 * r
xranks = [k + j * (t + 1) for j in range(m + 1)]
yranks = [r + j * t for j in range(m + 1)]
negative_counts = [(m - j) // 2 for j in range(m + 1)]
assert xranks == [2, 18, 34]
assert yranks == [3, 18, 33]
assert xranks[-1] - yranks[-1] == 1
assert negative_counts == [1, 0, 0]
print('Rank/signature illustration: m=2, r=3, k=2, t=15.')
print(f'X ranks {xranks}; Y ranks {yranks}; Y negative counts {negative_counts}.')

a, f, A0 = 10**6, 4, 1
exponents = [(a if i < A0 else 0) - m * r**8 for i in range(f)]
assert sum(exponents) == A0 * a - f * m * r**8
print(f'Branching-exponent illustration: a={a}, f={f}, A0={A0}, m={m}, r={r}.')
print(f'n_tau={exponents}; sum={sum(exponents)}=A0*a-f*m*r^8.')
print('All checks passed. These are exact finite examples; no Lean build was run.')
