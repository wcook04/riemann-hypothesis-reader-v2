#!/usr/bin/env python3
"""Exact coefficient checks for the two-scale identity and its endgame.

Run from the returned packet root:
    python3 calculations/mainterm_checks.py

Only the Python standard library is required. Rational coefficients of log(p), c1
and cd are compared exactly. Decimal output is a numerical illustration, not an
interval certificate. The toy data do not satisfy the proof's large-scale or
18480-divisibility conditions.
"""
from collections import defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction as F
from math import gcd


def factor(n):
    ans = {}
    p = 2
    while p * p <= n:
        while n % p == 0:
            ans[p] = ans.get(p, 0) + 1
            n //= p
        p += 1
    if n > 1:
        ans[n] = ans.get(n, 0) + 1
    return ans


def phi(q):
    return sum(gcd(a, q) == 1 for a in range(q))


def chi(n, d):
    t = pow(n % d, (d - 1) // 2, d)
    return -1 if t == d - 1 else t


def lambda_term(n, d):
    """Return p, e, w with lambda(n) = w log p, or None."""
    f = factor(n)
    if len(f) != 1:
        return None
    p, e = next(iter(f.items()))
    return p, e, 1 - chi(n, d)


def clean(v):
    return {k: F(z) for k, z in v.items() if z}


def add(*vectors):
    ans = defaultdict(F)
    for vector in vectors:
        for k, z in vector.items():
            ans[k] += z
    return clean(ans)


def mul(c, v):
    return clean({k: F(c) * z for k, z in v.items()})


def log_int(n):
    return {f'log({p})': F(e) for p, e in factor(n).items()}


def positive(x):
    return max(F(0), x)


def ramp(a, n, z):
    return positive(F(a, n) - F(a, z))


def smooth(d, Q, y):
    y = F(y)
    ans = defaultdict(F)
    for n in range(1, y.numerator // y.denominator + 1):
        term = lambda_term(n, d)
        if term is not None and n % Q == 1 % Q:
            p, e, w = term
            ans[f'log({p})'] += w * (F(1, n) - 1 / y)
    return clean(ans)


def remainder(d, Q, y, symbol):
    return add(smooth(d, Q, y), mul(-F(1, phi(Q)), log_int(y)), {symbol: F(-1)})


def decimal_value(v, c1=F(0), cd=F(0)):
    ans = Decimal(0)
    for k, z in v.items():
        coefficient = Decimal(z.numerator) / Decimal(z.denominator)
        if k == 'c1':
            value = Decimal(c1.numerator) / Decimal(c1.denominator)
        elif k == 'cd':
            value = Decimal(cd.numerator) / Decimal(cd.denominator)
        else:
            value = Decimal(int(k[4:-1])).ln()
        ans += coefficient * value
    return ans


def check_case(name, d, Q, q, a, x, x1, B):
    units = [u for u in range(q) if gcd(u, q) == 1]
    A = [u for u in units if u % Q == 1 % Q]
    assert q % Q == 0 and len(A) * phi(Q) == len(units)
    assert set(B) <= {u for u in units if u % Q == (-1) % Q}
    assert all(chi(p, d) == 1 for p in factor(q))
    assert a % x == 0 and a % x1 == 0
    kappa = {u: a // (x if u in B else x1) for u in units}
    left = defaultdict(F)
    pointwise = 0
    detail = []
    for n in range(1, 2 * max(x, x1) + 1):
        term = lambda_term(n, d)
        if gcd(n, q) != 1:
            assert term is None or term[2] == 0
            continue
        direct = sum(positive(F(a, n) - kappa[-n * tau % q]) for tau in A)
        counted = len(A) * ramp(a, n, x1)
        if n % Q == 1 % Q:
            counted += len(B) * (ramp(a, n, x) - ramp(a, n, x1))
        assert direct == counted, (name, n, direct, counted)
        pointwise += 1
        if term is not None:
            p, e, w = term
            left[f'log({p})'] += w * direct
            if w and direct:
                detail.append((n, p, e, w, direct, w * direct))
    left = clean(left)
    precentred = mul(a, add(mul(len(A), smooth(d, 1, x1)),
                           mul(len(B), add(smooth(d, Q, x), mul(-1, smooth(d, Q, x1))))))
    assert left == precentred
    mean_log_weight = mul(F(1, len(units)), add(*(log_int(kappa[u]) for u in units)))
    smain = mul(a, add(log_int(a), mul(-1, mean_log_weight), {'c1': F(1)}))
    centred = add(left, mul(-len(A), smain))
    right = mul(a, add(mul(len(B), add(remainder(d, Q, x, 'cd'),
                                      mul(-1, remainder(d, Q, x1, 'cd')))),
                       mul(len(A), remainder(d, 1, x1, 'c1'))))
    assert centred == right
    assert centred.get('c1', F(0)) == -a * len(A)
    assert centred.get('cd', F(0)) == 0
    print(f'{name}: PASS; d={d}, Q={Q}, q={q}, a={a}, x={x}, x1={x1}, A={A}, B={list(B)}')
    print(f'  {pointwise} exact pointwise ramp identities; uncentred and centred log-coefficient vectors agree.')
    with localcontext() as ctx:
        ctx.prec = 90
        value = decimal_value(left)
        independent = Decimal(0)
        for tau in A:
            for n in range(1, max(x, x1) + 1):
                term = lambda_term(n, d)
                if term is None or gcd(n, q) != 1:
                    continue
                p, e, w = term
                r = positive(F(a, n) - kappa[-n * tau % q])
                independent += Decimal(w) * Decimal(p).ln() * Decimal(r.numerator) / Decimal(r.denominator)
        assert abs(independent - value) < Decimal('1e-75')
        print(f'  Uncentred ramp sum (60 decimals): {value:.60f}')
        print('  The centring constants remain symbolic; no L-value has been numerically substituted.')
    return pointwise, detail, left


def ceiling_tests():
    count = 0
    with localcontext() as ctx:
        ctx.prec = 90
        for d, Q in [(7,16), (23,16), (7,1)]:
            for n in [2,3,7,17,27,49,64,80,121]:
                for offset in [F(0), F(1,7), F(1,2), F(999999,1000000)]:
                    y = F(n) + offset
                    upper = (y.numerator + y.denominator - 1) // y.denominator
                    diff = add(smooth(d,Q,upper), mul(-1,smooth(d,Q,y)))
                    assert all(z >= 0 for z in diff.values())
                    yd = Decimal(y.numerator)/Decimal(y.denominator)
                    error = -decimal_value(diff) + (Decimal(upper)/yd).ln()/Decimal(phi(Q))
                    assert error <= 1/(Decimal(phi(Q))*yd) + Decimal('1e-80')
                    count += 1
    print(f'Ceiling interpolation: PASS at {count} rational cutoffs, including integers and points below prime-power boundaries.')
    print('  Exact reason: S(y) <= S(ceil y), so R(y)-R(ceil y) <= log(ceil y/y)/phi(Q) <= 1/(phi(Q)y).')
    print('  If -1 <= t <= 0 and R(n) <= C n^t eventually, then R(y) <= (C+1/phi(Q)) y^t eventually.')


def constants():
    print('Cancellation ledger:')
    for theta in [F(1,2),F(9,10),F(99,100),F(1)]:
        print(f'  n/D={theta}: coefficient of E is {1+3/theta}; coefficient of delta/D is {2/theta}.')
    assert 7 + 40 * 3 == 127
    assert 8 + 40 * 3 == 128
    print('  Paper: 7+40*3=127; formal coarse comparison: 8+40*3=128.')
    print('  Retaining n/D -> 1 and log(1+2b^2)/log b -> 2 gives sufficient limiting coefficient 4+40=44.')
    print('  These constants concern the final absorption only, not the full admissibility threshold.')
    eps=F(1,200)
    B=4800
    assert B*eps/6 == 4 and B*eps/12 == 2
    print('Distant-tail exponents: epsilon=1/200, B=4800 gives B*epsilon/6=4 and B*epsilon/12=2.')
    print('  For general B>=24/epsilon, 2^B*x^(-4)<=x^(-2) once x>=2^(B/2).')
    print('  Paper ceiling coefficient is C+1/phi(Q), C=64phi(Q)+3; floor gives 2C+12; pinned Lean gives 2C+26.')


def main():
    print('Exact and numerical checks for Steps 9–10')
    print('Command: python3 calculations/mainterm_checks.py')
    print('Toy scope: true lambda(n)=Lambda(n)(1-(n/d)); algebraic residue conditions only, not the full proof data.')
    specs=[
        ('base',7,16,32,1600,20,80,(15,)),
        ('all-special-residues',7,16,32,1600,20,80,(15,31)),
        ('equal-cutoffs',7,16,32,1600,80,80,(15,)),
        ('larger-residue-fibre',7,16,64,1600,20,80,(15,)),
        ('second-character',23,16,32,1600,20,80,(15,)),
        ('empty-special-set-identity-only',7,16,32,1600,20,80,()),
    ]
    total=0
    base_detail=None
    for spec in specs:
        n, detail, coeffs=check_case(*spec)
        total+=n
        if spec[0]=='base':
            base_detail=detail
            assert coeffs['log(7)']==F(21060,49)
    print(f'Total exact pointwise checks: {total}.')
    print('Base case nonzero prime-power contributions:')
    print('  n | p | h | lambda/log(p) | sum of unweighted ramps | coefficient of log(p)')
    for row in base_detail:
        print('  '+' | '.join(str(z) for z in row))
    print('Ramified contribution: (2920/7+620/49)log 7=(21060/49)log 7; both 7 and 49 remain.')
    print('For n=17, partners are 15 and 31; weighted contribution is (3000/17) log 17.')
    print('The empty special set checks the identity only; division by B0 is unavailable in that boundary case.')
    ceiling_tests()
    constants()
    print('All checks passed.')


if __name__=='__main__':
    main()
