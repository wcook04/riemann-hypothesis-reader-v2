"""Independent elementary checks for the two new normalisation bridges.

The formal-parameter calculation is an exact polynomial identity.
The Gamma calculation is a floating-point corroboration of the exact
Dirichlet-series derivation given in the research note.
"""
import json
import math
from fractions import Fraction


def add(a, b):
    d = dict(a)
    for m, c in b.items():
        d[m] = d.get(m, 0) + c
    return {m: c for m, c in d.items() if c}


def scale(a, c):
    return {m: v*c for m, v in a.items() if v*c}


def mul(a, b):
    d = {}
    for (i,j),v in a.items():
        for (k,l),w in b.items():
            m = (i+k,j+l)
            d[m] = d.get(m, 0) + v*w
    return {m:c for m,c in d.items() if c}


one_plus_y = {(0,0):1,(0,1):1}
# x^6*(v^2-u^3-4u), where u=2(1+y)/x^2, v=4(1+y)/x^3.
lhs = add(add(scale(mul(one_plus_y,one_plus_y),16),
              scale(mul(mul(one_plus_y,one_plus_y),one_plus_y),-8)),
          scale(mul(one_plus_y,{(4,0):1}),-8))
rhs = scale(mul(one_plus_y,{(0,0):1,(0,2):-1,(4,0):-1}),8)
assert lhs == rhs
parameter_linear = -Fraction(2,4)
assert parameter_linear == -Fraction(1,2)
weierstrass_discriminant = -16*(4*4**3)
assert weierstrass_discriminant == -2**12

log_lhs = sum(math.lgamma(x) for x in [1/12,5/12])-sum(math.lgamma(x) for x in [7/12,11/12])
log_rhs = 0.5*math.log(3)+2*(math.lgamma(1/4)-math.lgamma(3/4))
assert abs(log_lhs-log_rhs)<1e-12
print(json.dumps({
    'quartic_to_weierstrass': 'x^6*(v^2-u^3-4*u)=8*(1+y)*(1-y^2-x^4)',
    'exact_polynomial_identity': True,
    'formal_parameter': '-u/v=-x/2',
    'linear_coefficient': str(parameter_linear),
    'discriminant': weierstrass_discriminant,
    'unit_parameter_primes': 'all odd primes',
    'gamma_identity_lhs_log': log_lhs,
    'gamma_identity_rhs_log': log_rhs,
    'gamma_identity_log_difference': log_lhs-log_rhs,
    'gamma_status': 'numerical corroboration; exact derivation in research-notes.md'
},indent=2))
