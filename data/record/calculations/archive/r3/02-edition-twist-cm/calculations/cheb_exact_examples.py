#!/usr/bin/env python3
"""Exact arithmetic for Section 5's Gram example and aggregate rounding.

Run from the return root:
    python3 calculations/cheb_exact_examples.py

All assertions use integers or fractions. Decimal logarithms are displayed
only as illustrations; no theorem or error bound depends on their accuracy.
"""
from fractions import Fraction as F
from math import comb, floor, log


def add(x, y):
    """Q(sqrt(2)), represented as a pair (rational, rational)."""
    return (x[0] + y[0], x[1] + y[1])


def mul(x, y):
    return (x[0] * y[0] + 2 * x[1] * y[1],
            x[0] * y[1] + x[1] * y[0])


def neg(x):
    return (-x[0], -x[1])


def sub(x, y):
    return add(x, neg(y))


def valuation(n, p):
    assert n != 0
    n, out = abs(n), 0
    while n % p == 0:
        n //= p
        out += 1
    return out


def derivatives(bound):
    """A_n = sl^(n)(0), from sl'' = -2 sl^3 and A_1 = 1."""
    a = [0] * (bound + 1)
    a[1] = 1
    for n in range(3, bound - 1, 4):
        total = 0
        for i in range(1, n, 4):
            for j in range(1, n - i, 4):
                k = n - i - j
                if k >= 1 and k % 4 == 1:
                    total += comb(n, i) * comb(n - i, j) * a[i] * a[j] * a[k]
        a[n + 2] = -2 * total
    return a


def main():
    one, root = (F(1), F(0)), (F(0), F(1))
    alpha2 = add(one, root)
    b2 = sub(root, one)
    sigma_alpha2 = sub(one, root)
    assert sigma_alpha2 == neg(b2)
    # det G = 2 alpha^2 - alpha^2; det sigma(G) = -2 b^2 - (ib)^2.
    det_g = sub(mul((F(2), F(0)), alpha2), alpha2)
    det_mixed = add(neg(mul((F(2), F(0)), b2)), b2)
    # det G_sigma = 2 b^2 - (-ib)(ib).
    det_conjugated = sub(mul((F(2), F(0)), b2), b2)
    assert det_g == alpha2
    assert det_mixed == neg(b2)
    assert det_conjugated == b2
    assert mul(det_mixed, det_mixed) == mul(det_conjugated, det_conjugated)
    print('EXACT GRAM EXAMPLE')
    print('det G = 1 + sqrt(2)')
    print('sigma(det G) = 1 - sqrt(2) = -b^2')
    print('det G_sigma = det G_sigma^c = sqrt(2) - 1 = b^2')
    print('|sigma(det G)|^2 = H_sigma^c H_sigma = 3 - 2 sqrt(2)')
    print('Distinct conjugated determinant; determinant Cauchy-Schwarz is attained: PASS')
    # Each side may use a different 2x2 integral matrix, both with determinant 3.
    u_left_det, u_right_det = 3, 3
    assert valuation(u_left_det * u_right_det, 3) == 2
    print('Two determinant costs of valuation 1 give total valuation 2: PASS')

    a, p, weight = 101, 3, F(1)
    terms, powers = [], []
    power = p
    while power < a / weight:
        powers.append(power)
        terms.append(F(a, power) - weight)
        power *= p * p
    total = sum(terms, F(0))
    termwise = sum(floor(x) for x in terms)
    aggregate = floor(total)
    geometric = F(a * p, p * p - 1)
    assert powers == [3, 27]
    assert terms == [F(98, 3), F(74, 27)]
    assert total == F(956, 27)
    assert (termwise, aggregate, floor(geometric)) == (34, 35, 37)
    seq = derivatives(101)
    assert [seq[n] for n in (1, 5, 9, 13)] == [1, -12, 3024, -4390848]
    assert valuation(seq[101], 3) == 37
    assert seq[17] == 2**8 * 3**6 * 7**2 * 11 * 211
    print('\nEXACT ROUNDING EXAMPLE')
    print('a=101, w=1, p=3; active odd powers:', powers)
    print('Ramps:', ', '.join(map(str, terms)), '; sum:', total)
    print('Termwise floors:', termwise, '; aggregate floor:', aggregate)
    print('Full unpenalised odd-power sum:', geometric, '; floor:', floor(geometric))
    print('Exact recurrence gives v_3(A_101) =', valuation(seq[101], 3))
    print('Loss from termwise floors:', total - termwise)
    print('Loss from one aggregate floor:', total - aggregate)
    print('Illustrative squared-ramp contribution: (1912/27) log(3) =', float(2 * total) * log(3))
    print('A_17 = 2^8 * 3^6 * 7^2 * 11 * 211 =', seq[17])
    print('All arithmetic checks: PASS')


if __name__ == '__main__':
    main()
