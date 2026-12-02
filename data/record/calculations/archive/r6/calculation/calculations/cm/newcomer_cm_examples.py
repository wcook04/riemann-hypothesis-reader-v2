#!/usr/bin/env python3
"""Exact teaching calculations; no global automorphic construction is claimed.

Command: python3 calculations/cm/newcomer_cm_examples.py
All arithmetic is integer or Fraction. The theta valuations evaluate the
right side of the edition's proved normal-form identity; they do not compute
the theta derivatives or certify the global proof.
"""
from fractions import Fraction as F
from math import factorial
import json


def vp(n, p):
    if n == 0:
        raise ValueError("The examples avoid the infinite valuation at zero")
    n = abs(n)
    k = 0
    while n % p == 0:
        n //= p
        k += 1
    return k


def vpq(x, p):
    x = F(x)
    return vp(x.numerator, p) - vp(x.denominator, p)


def det2(x):
    return x[0][0] * x[1][1] - x[0][1] * x[1][0]


def derivative_recurrence(N):
    # f''=-2f^3, f(0)=0, f'(0)=1 in the divided-power basis.
    A = [0] * (N + 1)
    A[1] = 1
    for n in range(N - 1):
        total = 0
        for i in range(n + 1):
            for j in range(n - i + 1):
                k = n - i - j
                mult = factorial(n) // (factorial(i) * factorial(j) * factorial(k))
                total += mult * A[i] * A[j] * A[k]
        A[n + 2] = -2 * total
    return A


def derivative_paths(N):
    # D^2 u^(2h+1)=(2h+1)(2h)u^(2h-1)-(2h+1)(2h+2)u^(2h+3).
    # D at zero then extracts the coefficient of u.
    pol = {1: 1}
    out = {1: 1}
    for k in range(1, (N - 1) // 2 + 1):
        nxt = {}
        for e, v in pol.items():
            if e > 1:
                nxt[e-2] = nxt.get(e-2, 0) + v * e * (e-1)
            nxt[e+2] = nxt.get(e+2, 0) - v * e * (e+1)
        pol = nxt
        out[2*k+1] = pol.get(1, 0)
    return out


A = derivative_recurrence(17)
path_values = derivative_paths(17)
assert all(A[n] == v for n, v in path_values.items())
assert [A[n] for n in (1, 5, 9, 13, 17)] == [1, -12, 3024, -4390848, 21224560896]

# The first two rows, at output degrees 1 and 5.
X = [[A[1], A[5]], [A[5], A[9]]]
weights = [F(1), F(1, factorial(5))]
G = [[sum(F(X[i][k] * X[j][k]) * weights[k] for k in range(2))
      for j in range(2)] for i in range(2)]
H = det2(G)
detX = det2(X)
assert detX == 2880
assert H == F(detX * detX, factorial(1) * factorial(5)) == 69120
hadamard = G[0][0] * G[1][1]
assert H > 0 and H < hadamard
assert G == [[F(11,5), F(-1572,5)], [F(-1572,5), F(381744,5)]]

p = 3
e = lambda n: n*p // (p*p-1)
perm_min = min(e(1) + e(9), 2*e(5))
assert perm_min == vp(detX, p) == 2
assert 2*perm_min - vp(factorial(5), p) == vpq(H, p) == 3

# Degree 20 is a unit for the proof's theta function at inert p=19.
theta_rows = []
for m in (0, 1, 18, 19, 361):
    n = m * 20
    value = vp(factorial(n),19) - m - vp(factorial(m),19)
    theta_rows.append({"p":19,"m":m,"n":n,"theta_valuation_formula":value,
                       "elliptic_floor":n*19//360})
assert [r['theta_valuation_formula'] for r in theta_rows] == [0,0,0,1,20]

# Normalised algebra of the A.5 comparison. These are not admissible
# arithmetic parameters or a computation of a theta lift.
D, n, h_over_error, index_over_error = 100, 96, 10, 100
signed = F((n-D)*h_over_error, n)
ordinary = F(n+3*D+2*index_over_error, n)
exact = signed + ordinary
half_rank = F(7) + F(4*index_over_error,D)
assert exact == F(139,24) and ordinary == F(149,24) and half_rank == 11
assert exact < ordinary < half_rank
trial_t = F(5)
upper_c_over_error = n * (h_over_error-trial_t+1)
lower_c_over_error = D*(h_over_error-3)-2*index_over_error
assert lower_c_over_error == 500 and upper_c_over_error == 576

out = {
    "scope":"Exact finite teaching calculations; theta rows evaluate a formula from the supplied edition; cancellation data model only the inequalities.",
    "independent_recurrences_agree":True,
    "lemniscate_derivatives":{str(n):A[n] for n in (1,5,9,13,17)},
    "gram":{"X":X,"weights":[str(x) for x in weights],"G":[[str(x) for x in row] for row in G],
            "det_X":detX,"det_gram":str(H),"hadamard_bound":str(hadamard),
            "p3":{"minimum_entrywise_sum":perm_min,"det_X_valuation":vp(detX,3),
                  "factorial_denominator_valuation":vp(factorial(5),3),"gram_valuation":vpq(H,3)}},
    "theta_valuation_formula":theta_rows,
    "normalised_cancellation":{"D":D,"n":n,"h_over_error":h_over_error,
        "index_over_error":index_over_error,"signed_term_after_division":str(signed),
        "exact_bound_on_m_rem_over_error":str(exact),"bound_after_dropping_signed_term":str(ordinary),
        "half_rank_bound":str(half_rank),"feasible_trial_t":str(trial_t),
        "lower_c_over_error":str(lower_c_over_error),"upper_c_over_error":str(upper_c_over_error)},
    "result":"PASS"
}
print(json.dumps(out,indent=2))
