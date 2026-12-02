#!/usr/bin/env python3
"""Exact checks for the prime-power examples in revised Section 2.

Run from the return folder:
    python3 calculations/prime_sum_checks.py

All asserted sum identities use Fraction arithmetic, with log(d) factored out.
The decimal printed for log(d)/(d*d-1) is an illustrative decimal evaluation.
"""
from decimal import Decimal, localcontext
from fractions import Fraction
from math import gcd, isqrt


def is_prime(n):
    return n >= 2 and all(n % m for m in range(2, isqrt(n) + 1))


def phi(n):
    result, remainder, p = n, n, 2
    while p * p <= remainder:
        if remainder % p == 0:
            result -= result // p
            while remainder % p == 0:
                remainder //= p
        p += 1
    if remainder > 1:
        result -= result // remainder
    return result


def multiplicative_order(a, modulus):
    assert gcd(a, modulus) == 1
    power = 1
    for h in range(1, phi(modulus) + 1):
        power = power * a % modulus
        if power == 1:
            return h
    raise AssertionError('order not found')


Q, d, p = 18480, 9239, 21121
assert Q == 2**4 * 3 * 5 * 7 * 11
assert phi(Q) == 3840
assert d == Q // 2 - 1 and d % 8 == 7
assert is_prime(d) and is_prime(p)
assert multiplicative_order(d, Q) == 2
assert multiplicative_order(p, Q) == 3
assert [pow(p, h, Q) for h in (1, 2, 3)] == [2641, 7921, 1]
assert pow(p, (d-1)//2, d) == d-1
assert p**3 == 9422007154561
assert all(pow(q, (d-1)//2, d) == 1 for q in (2, 3, 5, 7, 11))
print(f'Q={Q}; phi(Q)={phi(Q)}; d={d}; p={p}')
print('Both d and p are prime by complete trial division.')
print(f'p modulo Q, p^2 modulo Q, p^3 modulo Q: {[pow(p,h,Q) for h in (1,2,3)]}')
print(f'Euler criterion: p^((d-1)/2) modulo d = {pow(p,(d-1)//2,d)} = d-1.')
print(f'p^3 = {p**3}')
print(f'Orders modulo Q: p -> {multiplicative_order(p,Q)}; d -> {multiplicative_order(d,Q)}.')
print('Each prime 2,3,5,7,11 dividing Q has Legendre symbol +1 modulo d.')
print('Nonzero inert exponents among 1,...,18:',[h for h in range(1,19) if pow(p,h,Q)==1 and h%2==1])
print('Admitted ramified exponents among 1,...,12:',[h for h in range(1,13) if pow(d,h,Q)==1])


def admitted_pairs(y):
    j = 0
    while Fraction(d ** (2*(j+1))) <= y:
        j += 1
    return j


limit_coefficient = Fraction(1, d*d-1)
cutoffs = [Fraction(1), Fraction(d*d-1), Fraction(d*d), Fraction(d*d+1),
           Fraction(2*d*d), Fraction(d**4-1), Fraction(d**4),
           Fraction(d**4+1), Fraction(3*d**6,2), Fraction(d**8)]
print('Ramified finite-sum checks; coefficients below multiply log(d):')
for y in cutoffs:
    J = admitted_pairs(y)
    direct = sum((Fraction(1,d**(2*k))-1/y for k in range(1,J+1)),Fraction(0))
    closed = Fraction(1-Fraction(1,d**(2*J)),d*d-1)-J/y
    tail = Fraction(1,d**(2*J)*(d*d-1))+J/y
    assert direct == closed
    assert limit_coefficient-direct == tail
    assert tail > 0
    assert tail <= (Fraction(d*d,d*d-1)+J)/y
    # Every newly admitted term has zero ramp weight at its endpoint.
    if J and y == d**(2*J):
        previous = sum((Fraction(1,d**(2*k))-1/y for k in range(1,J)),Fraction(0))
        assert direct == previous
    print(f'  y={y}; J={J}; direct=closed and limit-direct=tail: exact; tail bound: exact')
assert sum((Fraction(1,d**(2*k))-Fraction(1,2*d*d) for k in range(1,2)),Fraction(0)) == Fraction(1,2*d*d)
print('At y=d^2 the contribution is 0; at y=2d^2 it is log(d)/(2d^2).')
print(f'Exact ramified limit: log({d})/{d*d-1}.')
with localcontext() as ctx:
    ctx.prec = 60
    value = Decimal(d).ln() / Decimal(d*d-1)
    print('Decimal rendering of the ramified limit:',format(value,'.35e'))
print('This is the ramified component only; the full c_d is not evaluated.')
print('All exact checks passed.')
