#!/usr/bin/env python3
"""Exact arithmetic for the retained-rank cancellation.
Run: python calculations/retained_rank.py
All arithmetic in the coefficient checks uses fractions, not floating point.
The mathematical sign and exponential arguments are written in FORMAL_AUDIT.md.
"""
from fractions import Fraction as F
import json

# At L >= 45, b=exp(L) >= 1+L >= 46, so
# theta >= 1-4/b^2 >= 1-4/46^2 > 99/100.
theta_at_46 = 1 - F(4,46**2)
theta_lower = F(99,100)
assert theta_at_46 >= theta_lower
# b>=2 => 2+b^-2 <= 9/4 < 1+1+1/2 < exp(1).
assert F(9,4) < F(5,2)
# Hence log(2+b^-2)<1 and 20/L <= 20/45.
coefficient = 1 + (43 + F(20,45))/theta_lower
assert coefficient == F(39991,891)
assert coefficient < 45
assert 45 - coefficient == F(104,891)

# The rank-refined bound is algebraically sharp if only h>=0 is assumed:
# n*t <= (n-D)*h +(3D+n)*E +2*delta.
# Put delta=D*I and theta=n/D. Setting h=0 attains the right side
# t = E +(3E+2I)/theta; h only reduces it for n<=D.
cases=[]
for D,n,E,I,h in [(100,99,1,20,0),(100,99,1,20,10**6),(100,100,1,20,10**6)]:
    delta=D*I
    t=F((n-D)*h+(3*D+n)*E+2*delta,n)
    theta=F(n,D)
    sign_only=E+(3*E+2*I)/theta
    assert t <= sign_only
    cases.append({'D':D,'n':n,'E':E,'I':I,'h':h,'delta':delta,
                  'max_t_from_comparison':str(t),'sign_only_bound':str(sign_only)})

# The old rank-halving bound and the formal intermediate bound differ by E.
assert 1+3*2 == 7
assert 2*(3+1) == 8
assert 7+40*3 == 127
assert 8+40*3 == 128
# Refined square-root division: 45 L^5/m <= 45*2^5 x^(-1/2+5eps).
assert 45*2**5 == 1440
print(json.dumps({
 'status':'exact_fraction_checks_passed',
 'theta_lower_at_b_46':str(theta_at_46),
 'theta_used':str(theta_lower),
 'coefficient_45_proof':str(coefficient),
 'margin_below_45':str(45-coefficient),
 'assumptions':'L>=45; b=exp(L); theta>=1-4/b^2; h>=0; delta<=D I; I=10 log(1+2b^2) fa L^3',
 'stronger_h_lower_bound_used':False,
 'illustrative_inequality_ledgers':cases,
 'constants':{'retained_n_half':127,'formal_n_half':128,'refined_integer_cutoff_coefficient':1440},
 'scope':'Exact checks of finite rational inequalities. The universal algebraic derivation and logarithm bounds are supplied in the accompanying proof. This is not a Lean compilation or automorphic example.'
},indent=2))
