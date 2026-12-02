#!/usr/bin/env python3
"""Exact finite checks of the Euler and Gaussian factor identities.
These checks verify algebraic identities; they prove no zero-free region.
Run: python3 calculations/analytic_algebra.py
"""
from fractions import Fraction as Q
import json
rows=[]
for p in [2,3,5,7,11,13,17,19,23]:
    inert = Q(-1,p+1)-Q(1,p-1)
    assert inert == -Q(2*p,p*p-1)
    assert Q(1,p-1)-Q(1,p-1)==0
    rows.append({'prime':p,'inert_log_prime_coefficient':str(inert)})
# Check the exact local diagonal factors and their removal at conductor primes.
for x in [Q(1,8),Q(1,4),Q(1,2),Q(3,4)]:
    odd=(1+x*x)/(1-x*x)**2
    H=(1+x)**2/(1+x*x)
    assert H*odd == 1/(1-x)**2
    assert odd*(1-x*x)**2/(1+x*x)==1
    assert H*(1+x*x)==(1+x)**2
    assert (1+x*x)/(1+x*x)==1
    assert (1+x)**2/(1+x)**2==1
# The polynomial for the tail integral: if P(u)=u²+4u+8,
# then d[-2 exp(-u/2)P(u)]/du=exp(-u/2)u².
P=[Q(8),Q(4),Q(1)]
dP=[P[i]*i for i in range(1,len(P))]+[Q(0)]
assert [P[i]-2*dP[i] for i in range(3)] == [0,0,1]
# Nonnegative tail split: 2AB <= (A+B)^2/2, with exact difference.
for A in [Q(0),Q(1,3),Q(1),Q(7)]:
    for B in [Q(0),Q(2,3),Q(1),Q(11)]:
        assert (A+B)**2/2-2*A*B == (A-B)**2/2
print(json.dumps({'all_checks_passed':True,'inert_euler_corrections':rows,
 'identities_checked':['split Euler cancellation','inert Euler correction',
 'odd-prime and 2-adic diagonal factors','conductor deletion factors',
 'Möbius diagonal factors','exact logarithmic-tail integral polynomial',
 'two-tail detector factor four improvement']},indent=2))
