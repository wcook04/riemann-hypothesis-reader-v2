#!/usr/bin/env python3
"""Exact arithmetic and finite-dimensional checks for the A/B exposition.

Run from the returned package root:
    python3 calculations/check_ab.py
The floating-point trade-off rows are illustrations; every algebraic assertion
and matrix rank below uses integers or fractions. No Lean build is run here.
"""
from fractions import Fraction as Q
from math import log
import json

def qstr(q):
    return str(Q(q))

def transpose(a):
    return list(map(list, zip(*a)))

def mul(a, b):
    bt = transpose(b)
    return [[sum(x*y for x, y in zip(row, col)) for col in bt] for row in a]

def add(a, b):
    return [[x+y for x, y in zip(r, s)] for r, s in zip(a, b)]

def zeros(m, n):
    return [[0]*n for _ in range(m)]

def hs_sq(a):
    return sum(Q(x)**2 for row in a for x in row)

def rank(a):
    a = [[Q(x) for x in row] for row in a]
    m, n = len(a), len(a[0])
    r = 0
    for c in range(n):
        pivot = next((i for i in range(r, m) if a[i][c]), None)
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        d = a[r][c]
        a[r] = [v/d for v in a[r]]
        for i in range(m):
            if i != r:
                d = a[i][c]
                a[i] = [v-d*w for v, w in zip(a[i], a[r])]
        r += 1
        if r == m:
            break
    return r

def columns_join(matrices):
    return [sum((a[i] for a in matrices), []) for i in range(len(matrices[0]))]

constants = {
    "level_bracket": Q(23)+Q(15, 2)+Q(1),
    "level_budget": Q(32),
    "moment_lower": Q(19)-Q(15, 2)-Q(1, 4),
    "moment_upper_shift": -Q(15, 2)+Q(5, 4)+Q(1, 4),
    "greedy_gain": Q(1, 2)-Q(3, 32),
    "greedy_slack_over_two_fifths": Q(13, 32)-Q(2, 5),
}
assert constants["level_bracket"] == Q(63, 2) <= 32
assert constants["moment_lower"] == Q(45, 4) >= 11
assert constants["moment_upper_shift"] == -6
assert constants["greedy_gain"] == Q(13, 32)
assert constants["greedy_slack_over_two_fifths"] == Q(1, 160)

# For L >= 2, L^3 >= L+2: at the endpoint the difference is 4 and
# its derivative 3L^2-1 is >= 11. Hence 2b+faL <= faL^3 when fa >= b.
assert 2**3-2-2 == 4
assert 3*2**2-1 == 11
assert Q(1)+Q(4)+Q(1) == 6

local_data = [(5, Q(17, 3), Q(2, 3)), (7, Q(13, 4), Q(3, 5)),
              (13, Q(0), Q(3, 2))]
normaliser = Q(1)
local_rows = []
for p, gain, err in local_data:
    exponent = (gain-err).__floor__()
    residual = gain-err-exponent
    assert 0 <= residual < 1
    normaliser *= Q(p)**(-exponent)
    local_rows.append({"p": p, "gain": str(gain), "error": str(err),
                       "floor_exponent": exponent, "residual_valuation": str(residual)})
assert normaliser == Q(169, 153125)
assert local_rows[-1]["floor_exponent"] == -2

# Homogeneous monomials of degree 5 in 3 variables illustrate the mean-degree
# identity. The paper applies the corresponding symmetry to the Weyl basis.
monomials = [(i, j, 5-i-j) for i in range(6) for j in range(6-i)]
coordinate_sums = [sum(a[j] for a in monomials) for j in range(3)]
assert len(monomials) == 21
assert coordinate_sums == [35, 35, 35]
assert 3*35 == 5*21

# C4 acts by cyclic permutation of C4. P embeds C2 into coordinates 0,1.
# Two translates span C4; restriction to one source coordinate loses one
# dimension in each translate, attaining |T| codim(S).
D, DX = 4, 2
P = [[1,0], [0,1], [0,0], [0,0]]
Gs = [[[int(i == (j+t) % D) for j in range(D)] for i in range(D)] for t in range(D)]
images = [mul(g, P) for g in Gs]
moment_terms = [hs_sq(mul(transpose(P), image)) for image in images]
moment = sum(moment_terms)
assert moment_terms == [2, 1, 0, 1]
assert moment == Q(len(Gs)*DX*DX, D) == 4
orbit = zeros(D, D)
for image in images:
    orbit = add(orbit, mul(image, transpose(image)))
assert orbit == [[2*int(i == j) for j in range(D)] for i in range(D)]
assert hs_sq(orbit) == len(Gs)*moment == 16
chosen = [images[0], images[2]]
restricted = [[[row[0]] for row in image] for image in chosen]
full_rank = rank(columns_join(chosen))
restricted_rank = rank(columns_join(restricted))
assert full_rank == 4 and restricted_rank == 2
assert full_rank-restricted_rank == len(chosen)*(DX-1) == 2

# Illustrative residues: odd exceptional relation p^h0=-1 forbids p^h=1
# for odd h. Even h can satisfy the latter congruence.
Qmod, p, h0 = 4, 3, 1
assert pow(p, h0, Qmod) == Qmod-1
assert all(pow(p, h, Qmod) != 1 for h in range(1, 32, 2))
assert pow(p, 2, Qmod) == 1

# Derived rank/count trade-off, evaluated numerically only for illustration.
# The analytic proof is in notes/ab-audit.md.
tradeoff = []
for b in [4, 10, 100, 1000]:
    eta = 9/b**4
    C = 2.5*(1+log(b**4/144))
    printed_cost = 5*log(1+2*b*b)
    restricted_deficit = 144/b**4+C/b**8
    assert 0 < eta < 1/16 and C <= printed_cost
    tradeoff.append({"b": b, "eta": eta, "count_coefficient": C,
                     "printed_count_coefficient": printed_cost,
                     "deficit_using_zeta_le_b_to_minus_8": restricted_deficit,
                     "printed_deficit": 4/b**2})

result = {
    "scope": "Exact arithmetic, exact finite model, and labelled floating-point illustrations. No Lean build.",
    "exact_constants": {k: qstr(v) for k, v in constants.items()},
    "normaliser": {"rows": local_rows, "c_B": str(normaliser)},
    "mean_degree_model": {"variables": 3, "degree": 5, "basis_size": len(monomials),
                          "coordinate_degree_sums": coordinate_sums, "total_degree": 105},
    "cyclic_restriction_model": {"group_order": 4, "target_dimension": D,
                                "source_dimension": DX,
                                "moment_terms": [qstr(v) for v in moment_terms],
                                "moment": qstr(moment), "orbit_operator": orbit,
                                "selected_translates": [0, 2],
                                "full_image_span_rank": full_rank,
                                "restricted_image_span_rank": restricted_rank,
                                "loss_equals_translate_count_times_source_codimension": True},
    "odd_partner_model": {"modulus": Qmod, "residue": p, "odd_exponent": h0,
                          "even_exponent_2_returns_to_1": True,
                          "scope": "Congruence illustration, not complete admissible data."},
    "tradeoff_illustrations": tradeoff,
}
print(json.dumps(result, indent=2))
