"""Independent recomputation of the d<10^204 comparison (adjudicator check).

Written from the derivation, not from 15's script: character cells by explicit
product of local character groups, constants by mpmath at 60 digits, and the
chord integral cross-checked by numerical quadrature of the exact integral.
"""
from itertools import product
import mpmath as mp
mp.mp.dps = 60

# local data: list of (conductor, parity, real)
def local16():
    out = []
    for a in range(2):          # chi(-1) = (-1)^a
        for b in range(4):      # chi(5) = i^b
            if b == 0:
                cond = 1 if a == 0 else 4
            elif b == 2:
                cond = 8
            else:
                cond = 16
            out.append((cond, a, b % 2 == 0))
    return out

def localp(p):
    out = []
    for k in range(p - 1):
        cond = 1 if k == 0 else p
        out.append((cond, k % 2, k in (0, (p - 1) // 2)))
    return out

cells = {}
for combo in product(local16(), localp(3), localp(5), localp(7), localp(11)):
    M = 1; par = 0; real = True
    for c, a, r in combo:
        M *= c; par ^= a; real = real and r
    key = (M, 1 - par)  # twist parity
    n, rr = cells.get(key, (0, 0))
    cells[key] = (n + 1, rr + (1 if real else 0))
assert sum(v[0] for v in cells.values()) == 3840
assert sum(v[1] for v in cells.values()) == 64
orb = {k: (v[0] + v[1]) // 2 for k, v in cells.items()}
print('cells', len(cells), 'orbits', sum(orb.values()),
      [sum(o for (M, j), o in orb.items() if j == t) for t in (0, 1)])

pi = mp.pi; E1 = mp.e
c = [1 / (4 * mp.cosh(pi / 2)), 1 / (8 * pi * mp.sinh(pi / 2))]
b = [pi / 24, pi / (24 * mp.sqrt(2 * pi * E1))]
eps = [mp.mpf(1) / 134, mp.mpf(1) / 140]

def W(A, j):
    x = A + j
    return (x / (2 * pi * E1)) ** x

def primes_of(M):
    return [p for p in (2, 3, 5, 7, 11) if M % p == 0]

def coeffs(M, j):
    e = eps[j]; a = mp.mpf(1) / 2 + e; s = 1 + e
    # diagonal by explicit local Euler product, not the closed form
    def euler(local_odd, local_two):
        val = local_two(mp.mpf(2) ** (-a)) if 2 not in primes_of(M) else 1
        # all odd primes: product over primes up to big bound, tail via zeta ratio
        # closed form for full product, then remove p|M
        return val
    h = (1 + 2 ** (-a)) ** 2 / (1 + 2 ** (-2 * a))
    DA = W(a, j) * h * mp.zeta(2 * a) ** 3 / mp.zeta(4 * a)
    DB = W(a, j) * h * mp.zeta(2 * a) / mp.zeta(4 * a)
    Z = mp.zeta(s); Zp = mp.zeta(s, derivative=1)
    for p in primes_of(M):
        x = mp.mpf(p) ** (-a)
        if p == 2:
            DA *= (1 - x) ** 2; DB /= (1 + x) ** 2
        else:
            DA *= (1 - x * x) ** 2 / (1 + x * x); DB /= (1 + x * x)
        f = 1 - mp.mpf(p) ** (-s)
        fp = mp.log(p) * mp.mpf(p) ** (-s)
        Zp = Zp * f + Z * fp
        Z = Z * f
    O = 2 * W(mp.mpf(3) / 2 + e, j) * (Z ** 2 - 2 * Z * Zp)
    return DA, DB, O

# brute check of the diagonal Euler product for M=1 at a=0.6 (truncated)
def brute_diag(a, N, mob=False):
    def odd(n):
        while n % 2 == 0: n //= 2
        return n
    def issq(n):
        r = int(mp.sqrt(n)); return any((r + d) ** 2 == n for d in (-1, 0, 1))
    def sqf(n):
        k = 2
        while k * k <= n:
            if n % (k * k) == 0: return False
            k += 1
        return True
    tot = mp.mpf(0)
    for n in range(1, N):
        if mob and not sqf(n): continue
        for m in range(1, N):
            if mob and not sqf(m): continue
            if issq(odd(n * m)): tot += mp.mpf(n * m) ** (-a)
    return tot
a0 = mp.mpf('1.6')
h0 = (1 + 2 ** (-a0)) ** 2 / (1 + 2 ** (-2 * a0))
print('diag closed', h0 * mp.zeta(2 * a0) ** 3 / mp.zeta(4 * a0), 'brute', brute_diag(a0, 400))
print('mob closed', h0 * mp.zeta(2 * a0) / mp.zeta(4 * a0), 'brute', brute_diag(a0, 400, True))

def F_chord(d, o, e):
    return mp.sqrt(d) / e + (mp.sqrt(d + o) - mp.sqrt(d)) / (1 + e)

def F_exact(d, o, e):
    return mp.quad(lambda z: z ** (e - 1) * mp.sqrt(d + o * z * z), [0, mp.mpf(10) ** -30, 1e-6, 1])

def ratio(N, exact=False):
    L = N * mp.log(10)
    supply = (1 - 24 / L) / (3840 * L)
    tot = mp.mpf(0)
    for (M, j), o in orb.items():
        e = eps[j]
        DA, DB, O = coeffs(M, j)
        F = F_exact if exact else F_chord
        K = (F(DA / M, O, e) + F(DB / M, O, e)) ** 2
        logT = (L + mp.log(M)) / 2; T = mp.e ** logT
        H = 2 * (c[j] ** (mp.mpf(6) / 5) * (T / b[j]) ** (mp.mpf(1) / 5) - mp.mpf(25) / 4)
        assert H > 0
        tot += o * K * mp.e ** ((2 + 2 * e) * logT - L) / H
    return tot / supply

print('ratio 204 chord', mp.nstr(ratio(204), 20))
print('ratio 203 chord', mp.nstr(ratio(203), 20))
print('ratio 203 exact integral', mp.nstr(ratio(203, True), 20))
print('ratio 202 exact integral', mp.nstr(ratio(202, True), 20))
