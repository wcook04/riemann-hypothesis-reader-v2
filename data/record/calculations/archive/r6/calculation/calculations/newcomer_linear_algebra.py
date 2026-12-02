#!/usr/bin/env python3
"""Exact finite calculations for the newcomer reader.

Run: python3 calculations/newcomer_linear_algebra.py
Only Python's standard library is required. No automorphic instance or Lean
compilation is claimed. Existing packet examples are labelled as reproductions.
"""
from fractions import Fraction as F
from math import factorial
import json


def mat(rows):
    return [[F(x) for x in row] for row in rows]


def ident(n):
    return [[F(i == j) for j in range(n)] for i in range(n)]


def transpose(a):
    return [list(row) for row in zip(*a)]


def mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(len(b)))
             for j in range(len(b[0]))] for i in range(len(a))]


def add(a, b):
    return [[x + y for x, y in zip(ar, br)] for ar, br in zip(a, b)]


def scale(t, a):
    return [[t * x for x in row] for row in a]


def hs2(a):
    return sum(x * x for row in a for x in row)


def trace(a):
    return sum(a[i][i] for i in range(len(a)))


def zeros(n, k):
    return [[F(0) for _ in range(k)] for _ in range(n)]


def rank(a):
    a = [row[:] for row in a]
    r = 0
    for col in range(len(a[0])):
        pivot = next((i for i in range(r, len(a)) if a[i][col]), None)
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        v = a[r][col]
        a[r] = [x / v for x in a[r]]
        for i in range(len(a)):
            if i != r:
                v = a[i][col]
                a[i] = [x - v * y for x, y in zip(a[i], a[r])]
        r += 1
        if r == len(a):
            break
    return r


def moment_example(p, group):
    dim, source_dim = len(p), len(p[0])
    pt = transpose(p)
    assert mul(pt, p) == ident(source_dim)
    moment = sum(hs2(mul(mul(pt, g), p)) for g in group)
    a = zeros(dim, dim)
    pp = mul(p, pt)
    for g in group:
        a = add(a, mul(mul(g, pp), transpose(g)))
    assert trace(a) == len(group) * source_dim
    assert hs2(a) == len(group) * moment
    b = scale(F(dim, len(group) * source_dim), a)
    variance = hs2(add(b, scale(F(-1), ident(dim)))) / dim
    excess = F(dim, len(group) * source_dim ** 2) * moment - 1
    assert variance == excess
    missing = dim - rank(a)
    assert F(missing, dim) <= variance
    return {
        'target_dimension': dim, 'source_dimension': source_dim,
        'group_order': len(group), 'moment': moment,
        'balanced_moment': F(len(group) * source_dim ** 2, dim),
        'normalised_orbit_operator': b,
        'normalised_squared_variance': variance, 'missing_dimension': missing,
    }


def permutation_cycle(n, shift):
    return [[F(i == (j + shift) % n) for j in range(n)] for i in range(n)]


def valuation(x, p):
    x = F(x)
    assert x
    value = 0
    n, d = abs(x.numerator), x.denominator
    while n % p == 0:
        n //= p
        value += 1
    while d % p == 0:
        d //= p
        value -= 1
    return value


def weighted_exchange():
    mu, nu = [F(1, 2), F(1, 3)], [F(1, 2), F(1, 4), F(1, 6)]
    k = mat([[2, 1], [-1, 3], [4, -2]])
    f, h = [F(3), F(-2)], [F(1), F(2), F(-1)]
    tf = [sum(mu[j] * k[i][j] * f[j] for j in range(2)) for i in range(3)]
    adj_h = [sum(nu[i] * k[i][j] * h[i] for i in range(3)) for j in range(2)]
    lhs = sum(nu[i] * tf[i] * h[i] for i in range(3))
    rhs = sum(mu[j] * f[j] * adj_h[j] for j in range(2))
    assert lhs == rhs == F(-65, 36)
    return {'source_weights': mu, 'target_weights': nu, 'kernel': k,
            'forward_value': tf, 'adjoint_value': adj_h, 'both_pairings': lhs,
            'status': 'existing packet example independently reproduced'}


def projected_moment():
    group = [ident(2), mat([[1, 0], [0, -1]])]
    p = mat([[1], [F(1, 4)]])
    e = mat([[1, 0], [0, 0]])
    ep = mul(e, p)
    full = [hs2(mul(mul(transpose(p), g), p)) for g in group]
    projected = [hs2(mul(mul(transpose(ep), g), ep)) for g in group]
    assert projected[1] > full[1]
    assert sum(projected) <= sum(full)
    assert sum(full) == F(257, 128)
    a = zeros(2, 2)
    for g in group:
        a = add(a, mul(mul(g, mul(p, transpose(p))), transpose(g)))
    a0 = mul(mul(e, a), e)
    assert hs2(a0) <= hs2(a)
    return {'unprojected_summands': full, 'projected_summands': projected,
            'unprojected_total': sum(full), 'projected_total': sum(projected),
            'compression_does_not_increase_orbit_HS_norm': True}


def jet_examples():
    # F(z,w)=exp(2z+3w), P(z,w)=z^2 w-z w^2.
    coefficients = {(2, 1): F(2**2 * 3, factorial(2) * factorial(1)),
                    (1, 2): F(2 * 3**2, factorial(1) * factorial(2))}
    polynomial = {(2, 1): F(1), (1, 2): F(-1)}
    jet = sum(polynomial[a] * factorial(a[0]) * factorial(a[1]) * coefficients[a]
              for a in polynomial)
    assert jet == -6
    b = mat([[2, 1], [3, 4]])
    schur_minor = b[0][0] * b[1][1] - b[0][1] * b[1][0]
    assert schur_minor == 5
    return {'exponential_coefficients': {str(k): v for k, v in coefficients.items()},
            'jet_z2w_minus_zw2': jet, 'minor_operator_on_exponential': schur_minor,
            'interpretation': 'polynomial differential operators use finitely many Taylor coefficients'}


def signed_height_example():
    multiplier = F(1, 72)
    places = {2: F(8), 3: F(9), 5: F(1), 7: F(1)}
    vals = {str(p): valuation(multiplier * a, p) for p, a in places.items()}
    assert all(v >= 0 for v in vals.values())
    assert 72 == 2**3 * 3**2  # Every remaining local valuation is zero.
    return {'common_multiplier': multiplier, 'valuations_at_designated_places': vals,
            'all_local_error_exponents': 0, 'signed_budget': '-log(72)',
            'status': "simplified extraction from the edition's Q(i) comparison model"}


def normaliser_example():
    rows = []
    for err in [F(0), F(13, 6), F(8), F(51, 10)]:
        g = (-err).__floor__()
        exponent = -g
        assert exponent == err.__ceil__()
        assert F(exponent) - err >= 0
        rows.append({'error': err, 'floor_of_negative_error': g,
                     'exponent_of_N': exponent, 'remaining_valuation': exponent - err})
    return rows


def encode(obj):
    if isinstance(obj, F):
        return str(obj)
    raise TypeError(type(obj).__name__)


def main():
    c2 = [ident(2), mat([[1, 0], [0, -1]])]
    results = {
        'scope': 'exact finite examples; no automorphic admissibility or Lean compilation claimed',
        'weighted_exchange': weighted_exchange(),
        'orbit_examples': {
            'four_coordinate_lines': moment_example(mat([[1], [0], [0], [0]]),
                                                      [permutation_cycle(4, k) for k in range(4)]),
            'one_invariant_line': moment_example(mat([[1], [0]]), c2),
            'two_unequal_directions': moment_example(mat([[F(3, 5)], [F(4, 5)]]), c2),
        },
        'projected_moment': projected_moment(), 'jets': jet_examples(),
        'signed_height': signed_height_example(), 'normalisation_at_N': normaliser_example(),
        'projected_variance_bound_coefficients': {
            'moment_excess': 9, 'source_energy_loss': 5, 'variance_bound': 9 + 2 * 5,
            'statement': '||B-I||_HS^2/D <= 19/b^4; all full-source translates only',
        },
        'result': 'all exact checks passed',
    }
    print(json.dumps(results, default=encode, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
