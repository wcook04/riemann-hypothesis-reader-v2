#!/usr/bin/env python3
"""Rigorous sufficient inequalities for a simultaneous zero-free twist.

Run: python3 calculations/explicit_prime_second_moment.py
Requires python-flint.  All certificate comparisons use 256-bit Arb balls.
This is an existence certificate, not a zero search or a Lean proof.
The derivation is in notes/SECOND-MOMENT-BOUND.md.
"""
from fractions import Fraction
from math import gcd
from pathlib import Path
import json
from flint import arb, ctx

ctx.prec = 256

def ball(q):
    q = Fraction(q)
    return arb(q.numerator) / q.denominator

def factor(n):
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

def totient(n):
    a = n
    for p in factor(n):
        a -= a // p
    return a

def divisors(n):
    ans = [1]
    for p, e in factor(n).items():
        ans = [d * p**k for d in ans for k in range(e + 1)]
    return sorted(ans)

def real_characters(n):
    ans = 1
    for p, e in factor(n).items():
        ans *= (1 if e == 1 else 2 if e == 2 else 4) if p == 2 else 2
    return ans

def conductor_counts(Q):
    ds = divisors(Q)
    p, r, rows = {}, {}, []
    for m in ds:
        proper = [d for d in ds if d < m and m % d == 0]
        p[m] = totient(m) - sum(p[d] for d in proper)
        r[m] = real_characters(m) - sum(r[d] for d in proper)
        assert p[m] >= r[m] >= 0 and (p[m] + r[m]) % 2 == 0
        rows.append(dict(M=m, primitive=p[m], real_primitive=r[m],
                         orbits=(p[m]+r[m])//2))
    assert sum(p.values()) == totient(Q)
    assert sum(r.values()) == real_characters(Q)
    return rows

def constants(Q, eps, r, mode):
    e, r = ball(eps), ball(r)
    a, b = ball(Fraction(1, 2)) + e, ball(Fraction(3, 2)) + e
    cms = 9*a**(2*a)*(1+arb(2)**a)*(1+1/(2*e))**3 \
        + 18*b**(2*b)*(1+2/e)**3
    c2 = 4*cms/e**2
    eta = r-e
    alpha = ball(Fraction(1, 6)) - ball(Fraction(5, 3))*r
    assert e > 0 and eta > 0 and alpha > 0
    rows = conductor_counts(Q)
    w = sum((row['orbits']*arb(row['M'])**(1-eta) for row in rows), arb(0))
    K = c2*w
    G = 2 + 1/(4*arb.pi())
    Aleft = 2+G**2
    if mode == 'coarse':
        g = arb(-5).exp()/(4*arb.pi()**2)
        Cdet = arb(18)
    elif mode == 'sharp_gamma':
        g = 1/(8*arb.pi()*(arb.pi()/2).sinh())
        Cdet = arb(18)
    elif mode == 'interpolated':
        g = 1/(8*arb.pi()*(arb.pi()/2).sinh())
        Cdet = Aleft**ball(Fraction(5, 6))*arb(9)**ball(Fraction(1, 6))
    else:
        raise ValueError(mode)
    phi = totient(Q)
    c0 = ball(Fraction(1, 840) if Q <= 10000 else Fraction(1, 160))
    log_x0 = arb(8000000000).log() if Q <= 100000 \
        else ball(Fraction(3, 100))*arb(Q).sqrt()*arb(Q).log()**3
    return dict(eps=e, r=r, eta=eta, alpha=alpha, cms=cms, c2=c2, K=K,
                weighted_conductor_sum=w, rows=rows, phi=phi, c0=c0,
                log_x0=log_x0, g=g, Cdet=Cdet, Aleft=Aleft, mode=mode)

def certificate(n, c):
    L = n*arb(10).log()
    domain = bool(L > c['phi']*c['c0'])
    margins = {
        'progression_range': L-c['log_x0'],
        'positive_prime_supply': L-c['phi']*c['c0'],
        'positive_minimum_log_T': L/2,
        'gamma_detector': c['alpha']*L/2-(c['Cdet']/c['g']).log(),
    }
    if c['mode'] == 'interpolated':
        margins['interpolation_decreases_with_weight'] = \
            (1+2*c['r'])*L/2-(9/c['Aleft']).log()
    if domain:
        margins['prime_supply_over_bad_count'] = c['eta']*L \
            -(c['phi']*c['K']).log()-L.log() \
            +(1-c['phi']*c['c0']/L).log()
    passed = domain and all(v > 0 for v in margins.values())
    return dict(decimal_exponent=n, passed=passed,
                margins={k: str(v) for k,v in margins.items()})

def first_passing(c):
    lo, hi = 0, 1
    while not certificate(hi,c)['passed']:
        hi *= 2
    while hi-lo > 1:
        mid = (lo+hi)//2
        if certificate(mid,c)['passed']:
            hi = mid
        else:
            lo = mid
    return hi

def main():
    modes = [
        ('coarse', Fraction(3,500), Fraction(2079,25000), 358),
        ('sharp_gamma', Fraction(4,625), Fraction(8909,100000), 332),
        ('interpolated', Fraction(327,50000), Fraction(9047,100000), 326),
    ]
    results = []
    for mode, e, r, expected in modes:
        c = constants(18480, e, r, mode)
        tests = [certificate(n,c) for n in range(1, expected+1)]
        assert [t['decimal_exponent'] for t in tests if t['passed']] == [expected]
        assert first_passing(c) == expected
        results.append(dict(mode=mode, epsilon=str(e), r=str(r),
            eta=str(r-e), alpha=str(Fraction(1,6)-Fraction(5,3)*r),
            Q=18480, residue_class=9239, beta='3/4', H=1,
            constants={k:str(c[k]) for k in
                ['cms','c2','weighted_conductor_sum','K','g','Cdet']},
            first_passing_exponent_for_this_choice=expected,
            tested_every_positive_exponent_through=expected,
            previous=tests[-2], passing=tests[-1]))
    assert len(c['rows']) == 80
    assert sum(x['orbits'] for x in c['rows']) == 1952
    assert sum(x['primitive'] for x in c['rows']) == 3840
    # A reproducible modulus-dependent evaluator, including the BMOR branch
    # change above 10^5. These examples keep beta=3/4,H=1 and the same r,eps.
    enlarged = []
    for qchi in [1,2,3,5,7,11,13,17,101]:
        Q = 18480*qchi
        cl = Q//2-1
        assert gcd(cl,Q)==1 and cl%8==7
        cc = constants(Q, modes[-1][1], modes[-1][2], 'interpolated')
        n = first_passing(cc)
        enlarged.append(dict(q_chi=qchi, Q=Q, residue_class=cl,
            phi=cc['phi'], divisor_count=len(cc['rows']),
            orbits=sum(x['orbits'] for x in cc['rows']),
            BMOR_log_x0=str(cc['log_x0']),
            first_passing_exponent_for_fixed_parameters=n,
            previous=certificate(n-1,cc), passing=certificate(n,cc)))
    # Validate the gamma monotonicity inequalities used by the written proof.
    gamma_checks = dict(
        log_pi_minus_log_2_minus_three_eighths=str(arb.pi().log()-arb(2).log()-ball(Fraction(3,8))),
        gamma_minimum=str(1/(8*arb.pi()*(arb.pi()/2).sinh())))
    assert arb.pi().log()-arb(2).log()-ball(Fraction(3,8)) > 0
    out = dict(schema='round5-second-moment-certificate/1',
        precision_bits=ctx.prec,
        interpretation='Sufficient existence thresholds; no individual good prime identified; no claim of global optimality.',
        modes=results, conductor_counts_Q18480=c['rows'],
        enlarged_modulus_examples=enlarged, gamma_checks=gamma_checks)
    dest=Path(__file__).with_suffix('.output.json')
    dest.write_text(json.dumps(out,indent=2)+'\n')
    for row in results:
        print(row['mode'],row['first_passing_exponent_for_this_choice'],row['passing']['margins'])
    print('Enlarged moduli:',[(x['Q'],x['first_passing_exponent_for_fixed_parameters']) for x in enlarged])
    print('All Arb comparisons resolved; wrote',dest.name)

if __name__=='__main__':
    main()
