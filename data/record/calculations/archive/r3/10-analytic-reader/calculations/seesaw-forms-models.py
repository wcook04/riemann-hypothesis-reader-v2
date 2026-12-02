#!/usr/bin/env python3
"""Exact finite-dimensional illustrations for the analytic-reader annotations.

Run from the returned package: python3 calculations/seesaw-forms-models.py
All matrix calculations use fractions. The final contraction example uses
ordinary floating-point logarithms solely to display an illustrative bound.
These models do not instantiate the large-parameter arithmetic construction.
"""
from fractions import Fraction as F
import json
import math


def matrix(rows):
    return [[F(x) for x in row] for row in rows]


def eye(n):
    return matrix([[int(i == j) for j in range(n)] for i in range(n)])


def zero(n, m=None):
    return matrix([[0] * (n if m is None else m) for _ in range(n)])


def add(a, b):
    return [[x + y for x, y in zip(ar, br)] for ar, br in zip(a, b)]


def scale(c, a):
    return [[F(c) * x for x in row] for row in a]


def sub(a, b):
    return add(a, scale(-1, b))


def transpose(a):
    return [list(col) for col in zip(*a)]


def mul(a, b):
    bt = transpose(b)
    return [[sum((x * y for x, y in zip(row, col)), F(0)) for col in bt] for row in a]


def power(a, n):
    out = eye(len(a))
    for _ in range(n):
        out = mul(out, a)
    return out


def total(mats):
    mats = list(mats)
    out = zero(len(mats[0]), len(mats[0][0]))
    for a in mats:
        out = add(out, a)
    return out


def rank(a):
    a = [row[:] for row in a]
    n, m = len(a), len(a[0])
    r = 0
    for c in range(m):
        pivot = next((i for i in range(r, n) if a[i][c]), None)
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        val = a[r][c]
        a[r] = [x / val for x in a[r]]
        for i in range(n):
            if i != r:
                q = a[i][c]
                a[i] = [x - q * y for x, y in zip(a[i], a[r])]
        r += 1
        if r == n:
            break
    return r


def tensor(a, b):
    return [[a[i][j] * b[k][l]
             for j in range(len(a[0])) for l in range(len(b[0]))]
            for i in range(len(a)) for k in range(len(b))]


def hs_sq(a):
    # Every matrix in these examples is real. In general use conjugate transpose.
    return sum((x * x for row in a for x in row), F(0))


def orbit_sum(p, group):
    q = mul(p, transpose(p))
    return total(mul(mul(g, q), transpose(g)) for g in group)


def moment(p, group):
    return sum((hs_sq(mul(mul(transpose(p), g), p)) for g in group), F(0))


def fmt(x):
    return str(x)


def main():
    results = {}
    # N=5 gives N-1=4 local scalar translates in this illustrative module.
    t = matrix([[int(i == (j + 1) % 4) for j in range(4)] for i in range(4)])
    group4 = [power(t, j) for j in range(4)]
    avg_sum = total(group4)
    diff = sub(eye(4), t)
    assert power(t, 4) == eye(4)
    assert mul(avg_sum, diff) == zero(4)
    assert rank(diff) == 4 - rank(avg_sum) == 3
    v = matrix([[1], [0], [0], [0]])
    diff_v = mul(diff, v)
    assert hs_sq(diff_v) == 2
    # Two commuting local scalar actions act on different tensor factors.
    two_place_diff = tensor(diff, diff)
    avg1 = tensor(avg_sum, eye(4))
    avg2 = tensor(eye(4), avg_sum)
    assert mul(avg1, two_place_diff) == zero(16)
    assert mul(avg2, two_place_diff) == zero(16)
    # List concatenation stacks the two systems of linear equations.
    assert rank(two_place_diff) == 16 - rank(avg1 + avg2) == 9
    results["ramified_averages"] = {
        "N_in_this_model": 5,
        "one_place_dimension": 4,
        "zero_average_dimension": 3,
        "two_place_dimension": 16,
        "two_zero_averages_dimension": 9,
        "squared_norm_of_(I-T)e0": fmt(hs_sq(diff_v)),
        "operator_bound_per_place": "||(I-T)v||^2 <= 4 ||v||^2",
    }

    u = matrix([[5, 0], [1, 1]])
    a = matrix([[2], [3]])
    ua = mul(u, a)
    det_u = u[0][0] * u[1][1] - u[0][1] * u[1][0]
    assert det_u == 5 and ua == matrix([[10], [5]])
    assert all(x[0].denominator == 1 and x[0].numerator % 5 == 0 for x in ua)
    results["one_congruence_cost"] = {
        "matrix": [[fmt(x) for x in row] for row in u],
        "determinant": fmt(det_u),
        "transformed_vector": [fmt(row[0]) for row in ua],
        "valuation_cost": 1,
    }

    # Exact equality case of the full second-moment bound.
    p4 = v
    a4 = orbit_sum(p4, group4)
    m4 = moment(p4, group4)
    assert a4 == eye(4)
    assert m4 == 1 and hs_sq(a4) == len(group4) * m4
    e4 = scale(F(1, 4), avg_sum)
    assert mul(e4, e4) == e4 and transpose(e4) == e4
    assert all(mul(e4, g) == mul(g, e4) for g in group4)
    mp4 = moment(mul(e4, p4), group4)
    assert mp4 == F(1, 4)
    assert orbit_sum(mul(e4, p4), group4) == mul(mul(e4, a4), e4)
    results["cyclic_orbit_moment"] = {
        "source_dimension": 1,
        "target_dimension": 4,
        "group_order": 4,
        "unnormalised_moment": fmt(m4),
        "orbit_sum_is_identity": True,
        "invariant_line_projected_moment": fmt(mp4),
    }

    # Individual summands can increase while the complete group sum decreases.
    group2 = [eye(2), matrix([[1, 0], [0, -1]])]
    p2 = matrix([[1], [F(1, 4)]])
    e2 = matrix([[1, 0], [0, 0]])
    projected = mul(e2, p2)
    old_terms = [hs_sq(mul(mul(transpose(p2), g), p2)) for g in group2]
    new_terms = [hs_sq(mul(mul(transpose(projected), g), projected)) for g in group2]
    assert old_terms == [F(289, 256), F(225, 256)]
    assert new_terms == [F(1), F(1)]
    assert old_terms[1] < new_terms[1]
    old_sum, new_sum = sum(old_terms), sum(new_terms)
    assert old_sum == F(257, 128) and new_sum == 2 and new_sum <= old_sum
    a2 = orbit_sum(p2, group2)
    a2p = orbit_sum(projected, group2)
    assert hs_sq(a2) == len(group2) * old_sum
    assert hs_sq(a2p) == len(group2) * new_sum
    assert a2p == mul(mul(e2, a2), e2)
    results["projection_before_or_after_summing"] = {
        "unprojected_terms": [fmt(x) for x in old_terms],
        "projected_terms": [fmt(x) for x in new_terms],
        "unprojected_total": fmt(old_sum),
        "projected_total": fmt(new_sum),
        "orbit_sum_identity_verified": True,
        "compression_identity_verified": True,
    }

    # A transparent numerical illustration of the abstract contraction rate.
    target_dim, source_dim, b = 1000, 20, 10
    factor = F(1) - F(2 * source_dim, 5 * target_dim)
    threshold = F(2, b * b)
    steps = 0
    missing = F(1)
    while missing > threshold:
        missing *= factor
        steps += 1
    assert steps == 488
    assert factor ** (steps - 1) > threshold >= missing
    theorem_budget = 5 * target_dim * math.log(1 + 2 * b * b)
    assert steps * source_dim < theorem_budget
    results["greedy_contraction_illustration"] = {
        "target_dimension": target_dim,
        "source_dimension": source_dim,
        "b": b,
        "missing_fraction_multiplier": fmt(factor),
        "stopping_threshold": fmt(threshold),
        "steps_sufficient_in_recurrence": steps,
        "missing_fraction_after_steps": float(missing),
        "steps_times_source_dimension": steps * source_dim,
        "theorem_budget_approx": theorem_budget,
        "scope": "abstract recurrence only; these numbers are not admissible data for the paper",
    }
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
