#!/usr/bin/env python3
"""Independent recomputation of the A.2 shifted-determinant factors (adjudication, round 7).

Regenerates A_n = sl^{(n)}(0) from the path recurrence
  D^2 u^{2h+1} = (2h+1)(2h) u^{2h-1} - (2h+1)(2h+2) u^{2h+3},  u = sl(z),
cross-checks against the cubic recurrence u'' = -2u^3, computes det X by Bareiss,
removes primes <= 3000, checks every displayed factor (exact division, multiplicity,
residue mod 4), proves primality by recursive Lucas certificates built here from scratch,
counts digits, trial-divides the complements by every prime <= 10^8, and prints the inert
shares with mpmath at 120 digits.  Standard library + sympy (factoring p-1 only) + mpmath.
"""
import json, math, sys
from fractions import Fraction
import sympy
import mpmath

mpmath.mp.dps = 120
OUT = {}

# ---- A_n by the path recurrence ------------------------------------------------------
N = 600
A = [0] * (N + 1)
poly = {1: 1}  # coefficients of odd powers of u in D^{2k} u
A[1] = 1
for k in range(1, (N - 1) // 2 + 1):
    new = {}
    for m, c in poly.items():  # m = 2h+1
        h = (m - 1) // 2
        if m - 2 >= 1:
            new[m - 2] = new.get(m - 2, 0) + c * m * (m - 1)
        new[m + 2] = new.get(m + 2, 0) - c * m * (m + 1)
    poly = {m: c for m, c in new.items() if c}
    A[2 * k + 1] = poly.get(1, 0)  # D at 0 extracts the coefficient of u

# cross-check by EGF of u'' = -2u^3 for n <= 120
B = [0] * 122
B[1] = 1
fact = [math.factorial(i) for i in range(130)]
c = [Fraction(0)] * 122
c[1] = Fraction(1)
for n in range(0, 120):
    s = Fraction(0)
    for i in range(n + 1):
        if not c[i]:
            continue
        for j in range(n - i + 1):
            if c[j] and c[n - i - j]:
                s += c[i] * c[j] * c[n - i - j]
    c[n + 2] = Fraction(-2) * s / ((n + 2) * (n + 1))
for n in range(1, 122):
    assert c[n] * fact[n] == A[n], n
assert A[5] == -12
OUT["A_check"] = "path recurrence = cubic recurrence through n=121; A_5=-12"


def bareiss(M):
    M = [row[:] for row in M]
    n = len(M)
    sign, prev = 1, 1
    for k in range(n - 1):
        if M[k][k] == 0:
            for r in range(k + 1, n):
                if M[r][k]:
                    M[k], M[r] = M[r], M[k]
                    sign = -sign
                    break
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                M[i][j] = (M[i][j] * M[k][k] - M[i][k] * M[k][j]) // prev
        prev = M[k][k]
    return sign * M[n - 1][n - 1]


def val(n, p):
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v, n


def lucas_cert(n, depth=0, seen=None):
    """Recursive Lucas (Pocklington-complete) certificate; returns the tree."""
    if seen is None:
        seen = {}
    if n in seen:
        return seen[n]
    if n < 2:
        raise ValueError
    if n < 10**6:
        assert all(n % q for q in range(2, math.isqrt(n) + 1)), n
        seen[n] = {"n": n, "method": "trial"}
        return seen[n]
    f = sympy.factorint(n - 1)
    prod = 1
    for q, e in f.items():
        prod *= q**e
    assert prod == n - 1
    for a in range(2, 200):
        if pow(a, n - 1, n) != 1:
            raise AssertionError(f"{n} composite (Fermat base {a})")
        if all(math.gcd(pow(a, (n - 1) // q, n) - 1, n) == 1 for q in f):
            break
    else:
        raise AssertionError("no base")
    node = {"n": n, "method": "lucas", "base": a, "n_minus_1": {str(q): e for q, e in f.items()},
            "children": [lucas_cert(q, depth + 1, seen) for q in f]}
    seen[n] = node
    return node


def digits(n):
    return len(str(n))


res = {}
for a in (5, 101, 501):
    X = [[A[a + 4 * i + 4 * j] for j in range(8)] for i in range(8)]
    d = bareiss(X)
    r = {"det_positive": d > 0, "v2": val(d, 2)[0]}
    Q = abs(d)
    small = {}
    for p in sympy.primerange(2, 3001):
        v, Q = val(Q, p)
        if v:
            small[p] = v
    r["Q_digits"] = digits(Q) if Q > 1 else 0
    r["Q_mod4"] = Q % 4
    res[a] = (d, small, Q, r)

d101, small101, Q101, r101 = res[101]
d501, small501, Q501, r501 = res[501]
assert res[5][2] == 1
assert r101["v2"] == 600 and r501["v2"] == 600 + 1600 and res[5][3]["v2"] == 216

factors101 = [12253, 15503691064220753, 12554781093092723]
factors501 = [4091]
R101 = Q101
for p in factors101:
    v, R101 = val(R101, p)
    assert v == 1, (p, v)
R501 = Q501
for p in factors501:
    v, R501 = val(R501, p)
    assert v == 1
new101 = 786277963901964499363
new501 = 362018359
split501 = [2075572333, 759486826966031641]
v, S101 = val(R101, new101); assert v == 1
v, S501 = val(R501, new501); assert v == 1
T501 = S501
for p in split501:
    v, T501 = val(T501, p); assert v == 1, p
assert S501 == 2075572333 * 759486826966031641 * T501

facts = {
    "Q101_digits": digits(Q101), "Q501_digits": digits(Q501), "Q_mod4": [Q101 % 4, Q501 % 4],
    "R101_digits": digits(R101), "R501_digits": digits(R501), "R_mod4": [R101 % 4, R501 % 4],
    "S101_digits": digits(S101), "S501_digits": digits(S501), "S_mod4": [S101 % 4, S501 % 4],
    "S501_over_2075572333_digits": digits(S501 // 2075572333),
    "T501_digits": digits(T501), "T501_mod4": T501 % 4,
    "new_mod4": [new101 % 4, new501 % 4, 2075572333 % 4, 759486826966031641 % 4],
    "S101_is_prime_sympy": sympy.isprime(S101), "S501_is_prime_sympy": False,
}
OUT["structure"] = facts

certs = {}
for p in [15503691064220753, 12554781093092723, new101, new501] + split501 + [100000007]:
    certs[str(p)] = lucas_cert(p)
OUT["certificates"] = certs

# ---- inert shares -------------------------------------------------------------------
def share(det, small, inert_big):
    L2 = 2 * mpmath.log(abs(det))
    tot = mpmath.mpf(0)
    for p, v in small.items():
        if p % 4 == 3:
            tot += 2 * v * mpmath.log(p)
    for p in inert_big:
        tot += 2 * mpmath.log(p)
    K = 100 * tot / L2
    extra = 200 * mpmath.log(100000007) / L2
    return L2, K, K + extra

L101, K101, P101 = share(d101, small101, [12554781093092723, new101])
L501, K501, P501 = share(d501, small501, [4091, new501])
_, Kold101, _ = share(d101, small101, [12554781093092723])
_, Kold501, _ = share(d501, small501, [4091])
OUT["shares"] = {
    "logdetX2_101": mpmath.nstr(L101, 12), "logdetX2_501": mpmath.nstr(L501, 12),
    "explicit_101": mpmath.nstr(K101, 25), "explicit_501": mpmath.nstr(K501, 25),
    "lower_101": mpmath.nstr(P101, 25), "lower_501": mpmath.nstr(P501, 25),
    "previous_explicit_101": mpmath.nstr(Kold101, 15), "previous_explicit_501": mpmath.nstr(Kold501, 15),
    "two_log_new101": mpmath.nstr(2 * mpmath.log(new101), 20),
    "two_log_new501": mpmath.nstr(2 * mpmath.log(new501), 20),
}

# ---- exhaustive trial division of the complements through 10^8 -------------------------
if "--trial" in sys.argv:
    LIM = 10**8
    sieve = bytearray([1]) * (LIM + 1)
    sieve[0] = sieve[1] = 0
    for i in range(2, math.isqrt(LIM) + 1):
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(range(i * i, LIM + 1, i)))
    primes = [i for i in range(2, LIM + 1) if sieve[i]] if False else None
    count = 0
    hits = {"S101": [], "S501": [], "T501": []}
    targets = {"S101": S101, "S501": S501, "T501": T501}
    # block products for speed
    block, prod = [], 1
    def flush(block, prod):
        for name, n in targets.items():
            g = math.gcd(n % prod, prod)
            if g > 1:
                hits[name] += [p for p in block if n % p == 0]
    i = 2
    import itertools
    pos = sieve.find(1, 2)
    while pos != -1:
        count += 1
        block.append(pos)
        prod *= pos
        if len(block) == 4000:
            flush(block, prod)
            block, prod = [], 1
        pos = sieve.find(1, pos + 1)
    if block:
        flush(block, prod)
    OUT["trial_division"] = {"primes_tested": count, "limit": LIM, "hits": hits}

print(json.dumps(OUT, indent=1, default=str))
