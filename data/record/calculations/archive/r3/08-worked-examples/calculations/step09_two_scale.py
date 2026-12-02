#!/usr/bin/env python3
"""Step 9: verify (9.6) with true prime weights, exactly before taking logs.

Run from the return root: python3 calculations/step09_two_scale.py
Requires mpmath. All residue counts and log coefficients use Fraction.
Decimal evaluations use 70 digits and are numerical, not interval certificates.
The small residue system instantiates the identity, not the full admissible data.
"""
from fractions import Fraction as F
from math import gcd, isqrt
from collections import defaultdict
import mpmath as mp

mp.mp.dps = 70
d, Q, q, x, x1, b = 23, 3, 12, 100, 600, 7200
a = x * b
units = [u for u in range(q) if gcd(u, q) == 1]
phi_a, phi_b = [u for u in units if u % Q == 1], [5]
A0, B0, f, phi_Q = len(phi_a), len(phi_b), len(units), 2
assert f == A0 * phi_Q
assert b % (q*x1) == 0


def chi(n):
    if n % d == 0:
        return 0
    v = pow(n % d, (d-1)//2, d)
    assert v in (1, d-1)
    return 1 if v == 1 else -1


def prime_power(n):
    """Return (prime, exponent) or None, using trial division, including n=1."""
    if n < 2:
        return None
    p = next((p for p in range(2, isqrt(n)+1) if n % p == 0), n)
    m, e = n, 0
    while m % p == 0:
        m //= p
        e += 1
    return (p, e) if m == 1 else None


def pos(z):
    return max(z, F(0))


def evaluate(coeff):
    return mp.fsum(mp.mpf(v.numerator)/v.denominator * mp.log(p)
                   for p, v in sorted(coeff.items()) if v)


def add_log_integer(coeff, n, scale):
    """Write scale*log(n) as exact rational coefficients of log(prime)."""
    p = 2
    while p*p <= n:
        while n % p == 0:
            coeff[p] += scale
            n //= p
        p += 1
    if n > 1:
        coeff[n] += scale


def clean(coeff):
    return {p: c for p, c in sorted(coeff.items()) if c}


direct, decomposed = defaultdict(F), defaultdict(F)
rows, nonzero = [], 0
for n in range(1, x1+1):
    pe = prime_power(n)
    if pe is None:
        continue
    p, e = pe
    w = 1 - chi(n)  # lambda(n) = w log(p), including the ramified powers.
    if gcd(n, q) != 1:
        assert w == 0
        continue
    partners = [(-n*tau) % q for tau in phi_a]
    hit = sum(sigma in phi_b for sigma in partners)
    assert hit == (B0 if n % Q == 1 else 0)
    total = sum((pos(F(1, n) - F(1, x if sigma in phi_b else x1))
                 for sigma in partners), F(0))
    long_ramp, short_ramp = pos(F(1, n)-F(1, x1)), pos(F(1, n)-F(1, x))
    rhs = A0 * long_ramp + (B0*(short_ramp-long_ramp) if n % Q == 1 else 0)
    assert total == rhs
    direct[p] += w*total
    decomposed[p] += w*rhs
    nonzero += bool(w*total)
    if n in (5, 7, 23, 25, 49, 125, 529):
        rows.append((n,p,e,chi(n),w,partners,hit,str(total),str(w*total)))
assert clean(direct) == clean(decomposed)

# Independently construct the centred left side rem/a from the weight average.
# c1 is left symbolic; its coefficient is -A0 on both sides.
left = defaultdict(F, direct)
add_log_integer(left, a, -F(A0))
for u in units:
    kappa = a//(x if u in phi_b else x1)
    add_log_integer(left, kappa, F(A0, f))

# Construct the right side from S_Q(x)-S_Q(x1), S_1(x1), and their log terms.
right = defaultdict(F)
for n in range(2, x1+1):
    pe = prime_power(n)
    if pe is None:
        continue
    p, _ = pe
    w = 1-chi(n)
    if n % Q == 1:
        right[p] += B0*w*(pos(F(1,n)-F(1,x))-pos(F(1,n)-F(1,x1)))
    right[p] += A0*w*pos(F(1,n)-F(1,x1))
add_log_integer(right, x, -F(B0, phi_Q))
add_log_integer(right, x1, F(B0, phi_Q)-A0)
assert clean(left) == clean(right)

# Lerch's formula and the odd primitive functional equation give c1 quickly.
# L(0,chi_23)=3, L'/L(1)=gamma+log(2*pi)-sum(chi(r)*log Gamma(r/23))/3.
L0 = -F(sum(r*chi(r) for r in range(1,d)), d)
assert L0 == 3
gamma_sum = mp.fsum(chi(r)*mp.loggamma(mp.mpf(r)/d) for r in range(1,d))
c1 = mp.log(2*mp.pi)-1-gamma_sum/3
centred = evaluate(left)-A0*c1

print('STEP 9: exact two-scale identity, genuine lambda(n)=Lambda(n)(1-chi_23(n))')
print(f'Q={Q}; q={q}; d={d}; x={x}; x1={x1}; b={b}; a={a}')
print(f'units={units}; Phi_a={phi_a}; Phi_b={phi_b}; (A0,B0,f,phi(Q))={(A0,B0,f,phi_Q)}')
print(f'chi(2)={chi(2)}, chi(3)={chi(3)}: omitted nonunits have zero weight')
print('Columns: n,p,h,chi(n),lambda/log(p),partners,hits,total ramp/a,weighted coefficient of log(p)')
for row in rows:
    print(row)
print(f'Nonzero prime-power contributions: {nonzero}')
print('Every coprime prime-power partner count and ramp identity: EXACT PASS')
print('Direct and decomposed coefficients of every log(p): EXACT PASS')
print('Centred left and right coefficients: EXACT PASS; coefficient of c1 = -2 on both sides')
print('The constant c_Q cancels symbolically in R_Q(x)-R_Q(x1).')
print('L(0,chi23)=3 exactly')
print('c1 =', mp.nstr(c1,55))
print('sum_tau s_fin(a,tau)/a =',mp.nstr(evaluate(direct),45))
print('A0*s_main/a =',mp.nstr(evaluate(direct)-centred,45))
print('rem/a = B0*(R_Q(100)-R_Q(600))+A0*R_1(600) =',mp.nstr(centred,45))
print('At n=23: weight=log(23), two long ramps; at n=529: weight=log(23), one long ramp.')
print('Scope: exact arithmetic identity with small residue data; no full-data existence or one-sided bound asserted.')
