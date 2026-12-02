#!/usr/bin/env python3
"""Exact examples and algebraic identities, not a substitute for Lean elaboration."""
from __future__ import annotations

import json
import sympy as s


def matrix_rows(M):
    return [[str(M[i, j]) for j in range(M.cols)] for i in range(M.rows)]


Y = s.Matrix([[1, s.I], [0, 1]])
T = s.diag(2, 3)
V = T * Y
GY = Y.conjugate().T * Y
GV = V.conjugate().T * V
assert Y.det() == 1
assert T.det() == 6
assert GY == s.Matrix([[1, s.I], [-s.I, 2]])
assert GV == s.Matrix([[4, 4*s.I], [-4*s.I, 13]])
assert GY.det() == 1 and GV.det() == 36
assert GV.det() == s.conjugate(T.det()) * T.det() * GY.det()
singular_V = s.diag(1, 0) * Y
assert (singular_V.conjugate().T * singular_V).det() == 0
assert s.zeros(0).det() == 1

# The example selected for the introduction: a map from C^2 into C^3.
T_intro = s.Matrix([[1, 0], [s.I, 1], [0, 1]])
G_intro = T_intro.conjugate().T * T_intro
assert T_intro.rank() == 2
assert G_intro == s.Matrix([[2, -s.I], [s.I, 2]])
assert G_intro.det() == 3
assert G_intro[0,0]*G_intro[1,1] == 4

D, n, h, E, delta, t = s.symbols('D n h E delta t', real=True)
comparison_slack = n * (h-t+E) + 2*delta - D*(h-3*E)
retained_slack = D*n*(7*E + 4*delta/D - t)
nonnegative_certificate = (D*comparison_slack + D*(D-n)*h
                           + (2*n-D)*(3*D*E+2*delta))
identity = s.cancel(retained_slack - nonnegative_certificate)
assert identity == 0

sharp_cases = [
    {'label':'coefficient_7', 'D':2, 'n':1, 'h':0, 'E':1, 'delta':0, 't':7},
    {'label':'coefficient_4', 'D':2, 'n':1, 'h':0, 'E':0, 'delta':1, 't':2},
    {'label':'coefficient_127', 'D':2, 'n':1, 'h':0, 'E':1, 'delta':60, 't':127},
]
for case in sharp_cases:
    substitutions = {sym:case[str(sym)] for sym in [D,n,h,E,delta,t]}
    assert comparison_slack.subs(substitutions) == 0
    assert retained_slack.subs(substitutions) == 0

result = {
    'status':'PASS',
    'arithmetic':'exact symbolic integer, rational and complex arithmetic',
    'gram_example':{
        'domain_dimension':2,
        'codomain_dimension':3,
        'injective_map':matrix_rows(T_intro),
        'lifted_gram':matrix_rows(G_intro),
        'lifted_gram_determinant':str(G_intro.det()),
        'product_of_squared_lengths':str(G_intro[0,0]*G_intro[1,1]),
        'empty_gram_determinant':str(s.zeros(0).det()),
        'rank_loss_gram_determinant':str((singular_V.conjugate().T * singular_V).det())
    },
    'square_map_cross_check':{
        'target_columns':matrix_rows(Y),
        'injective_map':matrix_rows(T),
        'lifted_gram':matrix_rows(GV),
        'target_gram_determinant':str(GY.det()),
        'lifted_gram_determinant':str(GV.det()),
        'determinant_factor':str(T.det()**2)
    },
    'retained_rank':{
        'identity':'D*n*(7*E+4*delta/D-t) = D*S + D*(D-n)*h + (2*n-D)*(3*D*E+2*delta)',
        'S':'n*(h-t+E)+2*delta-D*(h-3*E)',
        'symbolic_difference':str(identity),
        'sign_conditions':'D>0, D/2<=n<=D, h>=0, E>=0, delta>=0, S>=0',
        'sharp_examples':sharp_cases,
        'claim_scope':'The identity plus the listed signs proves the inequality over every ordered field. Sample equality cases establish that the constants cannot be reduced under only these hypotheses.'
    },
    'lean_elaborated':False,
    'limitations':['This script checks finite examples and an exact polynomial identity; it is not a Lean kernel check of the proposed Lean files.']
}
print(json.dumps(result,indent=2))
