#!/usr/bin/env python3
"""Independent check of the A.1 and A.2 factor claims (adjudication round 6).

Rebuilds A_n = sl^{(n)}(0) from the u-polynomial recurrence
D^2 u^{2h+1} = (2h+1)(2h) u^{2h-1} - (2h+1)(2h+2) u^{2h+3}, A_{4k+1} = coeff of u after 2k steps,
then: C_2001 and C_** ; the shifted determinants det X at a=101,501 and their residuals Q_a;
the certified prime factors; fresh Lucas certificates (own n-1 factorisations); logarithms by mpmath.
Usage: python3 verify_appendix_factors.py <dir with 15's and 06's integer files>
"""
import json, math, sys, hashlib
from pathlib import Path
import mpmath
from sympy import factorint, isprime, primerange

mpmath.mp.prec = 300
sys.set_int_max_str_digits(0)
R15 = Path(sys.argv[1])
R06 = Path(sys.argv[2])

def A_all(N):
    # returns dict n -> A_n for n = 4k+1 <= N
    out = {}
    vec = {0: 1}  # coefficients of u^{2h+1}, indexed by h
    k = 0
    out[1] = 1
    while 4 * (k + 1) + 1 <= N:
        for _ in range(2):
            new = {}
            for h, c in vec.items():
                if h >= 1:
                    new[h - 1] = new.get(h - 1, 0) + c * (2 * h + 1) * (2 * h)
                new[h + 1] = new.get(h + 1, 0) - c * (2 * h + 1) * (2 * h + 2)
            vec = {h: c for h, c in new.items() if c}
        k += 1
        out[4 * k + 1] = vec.get(0, 0)
    return out

A = A_all(2001)
assert A[5] == -12, A[5]
assert A[17] == 2**8 * 3**6 * 7**2 * 11 * 211 or A[17] == -(2**8 * 3**6 * 7**2 * 11 * 211), A[17]
res = {"A17": A[17], "A2001_positive": A[2001] > 0, "A2001_digits": len(str(abs(A[2001])))}

def v(p, n):
    e = 0
    while n % p == 0:
        n //= p; e += 1
    return e

n = 2001
a = abs(A[n])
assert v(2, a) == 1000
inert = [p for p in primerange(3, n) if p % 4 == 3]
assert len(inert) == 155
for p in inert:
    assert v(p, a) == (n * p) // (p * p - 1), p
P = 2 ** (n - 1)
for p in inert:
    P *= p ** (2 * ((n * p) // (p * p - 1)))
assert (a * a) % P == 0
C2 = (a * a) // P
C = math.isqrt(C2); assert C * C == C2
res["C2001_digits"] = len(str(C))
assert C % 8101 == 0 and (C // 8101) % 8101 != 0
r = 491594075114633
Cs = C // 8101
assert Cs % r == 0 and (Cs // r) % r != 0
Css = Cs // r
res["Cstar_digits"] = len(str(Cs)); res["Cstarstar_digits"] = len(str(Css)); res["Cstarstar_mod4"] = Css % 4
file06 = (R06 / "C2001_after_split15.txt").read_text().strip()
res["Cstarstar_matches_06_file"] = (int(file06) == Css)
res["Cstarstar_sha256"] = hashlib.sha256(str(Css).encode()).hexdigest()
res["Cstarstar_fermat2_ne_1"] = pow(2, Css - 1, Css) != 1

L = mpmath.log(a)
Sin = sum(((n * p) // (p * p - 1)) * mpmath.log(p) for p in inert)
P0 = 100 * Sin / L
upper = 100 * (1 - (1000 * mpmath.log(2) + mpmath.log(8101) + mpmath.log(r)) / L)
q10 = next(q for q in range(10**10 + 1, 10**10 + 200) if q % 4 == 3 and isprime(q))
q8 = next(q for q in range(10**8 + 1, 10**8 + 200) if q % 4 == 3 and isprime(q))
res.update({"logA": mpmath.nstr(L, 30), "P0": mpmath.nstr(P0, 25), "upper": mpmath.nstr(upper, 25),
            "smallest_inert_above_1e10": q10, "gap_1e10": mpmath.nstr(P0 + 200 * mpmath.log(q10) / L, 25),
            "smallest_inert_above_1e8": q8, "gap_1e8": mpmath.nstr(P0 + 200 * mpmath.log(q8) / L, 25)})

# A.2 shifted determinants
def det_int(M):
    M = [row[:] for row in M]; nn = len(M); sign = 1; prev = 1
    for k in range(nn - 1):
        if M[k][k] == 0:
            for i in range(k + 1, nn):
                if M[i][k]:
                    M[k], M[i] = M[i], M[k]; sign = -sign; break
        for i in range(k + 1, nn):
            for j in range(k + 1, nn):
                num = M[i][j] * M[k][k] - M[i][k] * M[k][j]
                assert num % prev == 0
                M[i][j] = num // prev
        prev = M[k][k]
    return sign * M[-1][-1]

A2 = A_all(600)
cases = {}
for aa, facs in ((5, []), (101, [12253, 15503691064220753, 12554781093092723]), (501, [4091])):
    X = [[A2[aa + 4 * i + 4 * j] for j in range(8)] for i in range(8)]
    d = det_int(X)
    small = 1
    for p in primerange(2, 3001):
        small *= p ** v(p, d)
    Q = abs(d) // small
    row = {"detX_positive": d > 0, "v2": v(2, d), "Q_digits": len(str(Q)), "Q_mod4": Q % 4}
    if aa in (101, 501):
        row["Q_matches_15_file"] = int((R15 / f"A2_Q{aa}.txt").read_text().strip()) == Q
    rest = Q
    for p in facs:
        assert rest % p == 0 and (rest // p) % p != 0, (aa, p)
        rest //= p
    row["R_digits"] = len(str(rest)); row["R_mod4"] = rest % 4
    if aa in (101, 501):
        row["R_matches_15_file"] = int((R15 / f"A2_Q{aa}_after_certified_factors.txt").read_text().strip()) == rest
    logsq = 2 * mpmath.log(d)
    inert_small = sum(2 * v(p, d) * mpmath.log(p) for p in primerange(3, 3001) if p % 4 == 3)
    inert_new = sum(2 * mpmath.log(p) for p in facs if p % 4 == 3)
    row["log_detX_sq"] = mpmath.nstr(logsq, 20)
    row["inert_share_pct_lt3000"] = mpmath.nstr(100 * inert_small / logsq, 20)
    row["inert_share_pct_known"] = mpmath.nstr(100 * (inert_small + inert_new) / logsq, 20)
    row["new_inert_log_contrib"] = mpmath.nstr(inert_new, 20)
    if aa == 101:
        # least prime factor of Q_101 after 12253 is > 1e8 is 15's trial claim; check small range here
        row["Q101_no_factor_below_1e6_except_12253"] = all(Q % p for p in primerange(2, 10**6) if p != 12253)
    if aa == 501:
        row["Q501_least_prime_factor_is_4091"] = all(Q % p for p in primerange(2, 4091))
    cases[aa] = row
res["A2"] = cases

# Fresh Lucas certificates (own factorisations of n-1)
def lucas(nv, depth=0, log=None):
    if nv < 10**6:
        ok = all(nv % p for p in range(2, math.isqrt(nv) + 1)) and nv > 1
        log.append({"n": nv, "method": "trial division", "ok": ok}); return ok
    f = factorint(nv - 1)
    for b in range(2, 200):
        if pow(b, nv - 1, nv) == 1 and all(pow(b, (nv - 1) // q, nv) != 1 for q in f):
            log.append({"n": nv, "base": b, "n_minus_1": {str(k): e for k, e in f.items()}})
            return all(lucas(q, depth + 1, log) for q in f)
    log.append({"n": nv, "fail": True}); return False

certs = {}
for p in (4091, 12253, 15503691064220753, 12554781093092723, 491594075114633, 8101):
    lg = []
    certs[str(p)] = {"prime": lucas(p, 0, lg), "mod4": p % 4, "tree": lg}
res["lucas"] = certs
# 491594075114633 with base 3, as the text states
r1 = r - 1
fr = factorint(r1)
res["r_minus_1"] = {str(k): e for k, e in fr.items()}
res["r_base3_ok"] = pow(3, r1, r) == 1 and all(pow(3, r1 // q, r) != 1 for q in fr)
print(json.dumps(res, indent=1, default=str))
