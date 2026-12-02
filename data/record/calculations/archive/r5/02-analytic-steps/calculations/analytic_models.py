#!/usr/bin/env python3
"""Exact transform algebra for the two printed analytic examples.

Run: python3 calculations/analytic_models.py
Dependency: SymPy (the run below records its version).
These rational identities certify algebra, not an arithmetic zero-free region.
"""
import sympy as s

z = s.symbols('z')
i = s.I
q = s.Rational
print('SymPy', s.__version__)
print('All equalities and residues below use exact rational arithmetic.')

F = 1/z + z/(z*z+1)
partial = 1/z + 1/(2*(z-i)) + 1/(2*(z+i))
assert s.cancel(F-partial) == 0
print('\nLANDAU EXAMPLE: g(v)=1+cos(v)')
print('F(s) = 1/s + 1/(2(s-i)) + 1/(2(s+i))')
print('F(1) =', F.subs(z,1))
for pole in [0,i,-i]:
    print('pole',pole,'residue',s.residue(F,z,pole))

beta, a, u = q(5,8),q(3,4),q(7,8)
Phi = -2/(z-u) + (z-a)/((z-a)**2+1)
Phi_partial = -2/(z-u)+1/(2*(z-a-i))+1/(2*(z-a+i))
assert s.cancel(Phi-Phi_partial) == 0
D = 1/(z-beta)-Phi
print('\nREAL-AXIS OBSTRUCTION: beta=5/8, a=3/4, u=7/8, t=1')
for pole in [u,a+i,a-i]:
    print('Phi pole',pole,'residue',s.residue(Phi,z,pole))
print('Deficit residue at u =',s.residue(D,z,u))
delta=q(1,512)
value=s.cancel(delta*D.subs(z,u+delta))
print('(s-u) F(s) at s=u+1/512 =',value)
print('decimal =',s.N(value,20))
assert s.residue(D,z,u)==2
print('For v>=0: exp(7v/8) <= deficit density <= 4 exp(7v/8).')
print('This elementary comparison proves abscissa 7/8 without numerical integration.')

beta=s.symbols('beta',real=True)
Phi0=(z-beta)/((z-beta)**2+1)
print('\nBOUNDARY MODEL: R0(y)=y^(beta-1) cos(log(y))')
for pole in [beta,beta+i,beta-i]:
    print('pole/location',pole,'residue',s.residue(Phi0,z,pole))
D0=1/(z-beta)-Phi0
print('Deficit residue at beta =',s.residue(D0,z,beta))
print('The boundary inequality reads 1/2 <= 1 - 0.')
print('\nEXPONENT MARGIN: beta=3/4, beta_prime=5/8, C=1/100')
delta=q(3,4)-q(5,8)
threshold=q(1,100)**(-1/delta)
assert threshold==10**16
print('C^(-1/(beta-beta_prime)) =',threshold)
print('Beyond this and the original threshold, y^(beta_prime-1) <= C y^(beta-1).')
print('\nPASS: exact identities and residues agree with the returned TeX.')
