#!/usr/bin/env python3
"""Exact identities and countermodels for analytic graph dependencies.

These finite algebra checks do not prove a limit theorem or a zero-free region.
The two limit statements used in the centring argument are separately cited.
"""
from fractions import Fraction
import json

def add(*terms):
    result = {}
    for scale, expression in terms:
        for variable, coefficient in expression.items():
            result[variable] = result.get(variable, 0) + scale * coefficient
    return {v: Fraction(c) for v, c in result.items() if c}

def serial(expression):
    return {v: str(c) for v, c in sorted(expression.items())}

results = []
# S(y) includes the common smoothed sum and logarithmic subtraction.
Rc = {'S_y': 1, 'c': -1}
Rg = {'S_y': 1, 'g': -1}
difference = add((1, Rc), (-1, Rg))
assert difference == {'g': 1, 'c': -1}
results.append({'id': 'constant_difference', 'status': 'passed',
    'identity': 'R_c(y)-R_g(y)=g-c', 'coefficients': serial(difference),
    'scope': 'If both separately established limits are zero, the constant g-c is zero by uniqueness of limits.'})

Rc_x = {'S_x': 1, 'c': -1}
Rc_x1 = {'S_x1': 1, 'c': -1}
Rg_x = {'S_x': 1, 'g': -1}
Rg_x1 = {'S_x1': 1, 'g': -1}
left = add((1, Rc_x), (-1, Rc_x1))
right = add((1, Rg_x), (-1, Rg_x1))
assert left == right == {'S_x': 1, 'S_x1': -1}
results.append({'id': 'two_scale_centring_cancels', 'status': 'passed',
    'identity': 'R_c(x)-R_c(x1)=R_g(x)-R_g(x1)', 'coefficients': serial(left)})

samples = []
for n in [2, 3, 10, 100]:
    r = Fraction(1, n)
    shifted = 1 + r
    next_r = Fraction(1, n + 1)
    next_shifted = 1 + next_r
    assert r - next_r == shifted - next_shifted
    assert shifted > 1
    samples.append({'n': n, 'R': str(r), 'R_shifted': str(shifted),
                    'common_difference': str(r-next_r)})
results.append({'id': 'absolute_tail_requires_centre', 'status': 'passed',
    'countermodel': 'R(n)=1/n and R_shifted(n)=1+1/n have identical differences; only the first tends to zero.',
    'samples': samples, 'scope': 'The finite checks verify the differences and lower bound; the limits follow from 1/n tending to zero.'})

# The coefficient of (s-a)^(-1) is the residue, while any nonzero negative
# coefficient witnesses a pole. Vanishing residue alone does not remove it.
laurent = {-2: Fraction(1), -1: Fraction(0)}
assert laurent[-1] == 0
assert any(power < 0 and coefficient != 0 for power, coefficient in laurent.items())
simple_pole = {-1: Fraction(0), 0: Fraction(3), 1: Fraction(2)}
assert not any(power < 0 and coefficient != 0 for power, coefficient in simple_pole.items())
results.append({'id': 'simple_pole_hypothesis_matters', 'status': 'passed',
    'countermodel': '(s-a)^(-2) has residue zero and a pole.',
    'scope': 'The analytic criterion needs continuation with at most simple poles before it can infer removability from a zero residue.'})

print(json.dumps({'status': 'passed', 'checks': results,
    'method': 'Exact rational coefficients and finite countermodels; no numerical limit estimation.'}, indent=2))
