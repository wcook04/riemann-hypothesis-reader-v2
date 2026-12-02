#!/usr/bin/env python3
"""Independently derive the normalised theta identity at the inert prime 19.

Run: python3 calculations/theta_polynomial.py
The polynomial identity is exact. The statement that its value is a unit for
the normalised CM lattice uses the cited inert-prime coefficient theorem.
"""
from math import comb
import sympy as s

A,b=s.symbols('A b')
U=[s.Integer(0)]*21
for n in range(19):
    U[n+2]=s.expand(6*sum(comb(n,k)*U[k]*U[n-k] for k in range(n+1))+A*U[n]+(2 if n==0 else 0))
g=[s.Integer(0)]*21
g[2]=b
for n in range(1,19):
    g[n+2]=-U[n]
T=[s.Integer(0)]*21
T[0]=s.Integer(1)
for n in range(20):
    T[n+1]=s.expand(sum(comb(n,k)*g[k+1]*T[n-k] for k in range(n+1)))
expected=2*A**8+1048176*A**6+2156779008*A**4+279192489984*A**2+2111592333312
assert U[18]==expected
assert s.Poly(T[20]+U[18],A,b,modulus=19).is_zero
print('Input: u"=6u^2+A*u+2; u(0)=u\'(0)=0; (log theta)"=b-u; theta(0)=1.')
print('U18 =',U[18])
print('T20 mod19 =',s.Poly(T[20],A,b,modulus=19).as_expr())
print('(T20+U18) mod19 = 0, as a polynomial in A,b.')
print('All terms involving b vanish modulo19.')
print('At the normalised CM input, U18/18! is a 19-adic unit by the pinned source theorem.')
print('18! mod19 =',int(s.factorial(18)%19),'; hence v19(theta^(20)(0))=0.')
print('CHECKS PASSED')
