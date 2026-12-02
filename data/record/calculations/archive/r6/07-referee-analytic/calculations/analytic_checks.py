#!/usr/bin/env python3
"""Algebraic checks for the exact smoothed explicit formula and final cutoff.
Run: python3 calculations/analytic_checks.py > calculations/analytic_checks.output.json
Requires sympy and mpmath. The numerical functional-equation checks are diagnostics;
the proof, including absolute convergence, is in notes/EXPLICIT-FORMULA.md.
"""
import json
import sympy as s
import mpmath as mp
from fractions import Fraction

z, phi, c, ld, a = s.symbols('z phi c ld a', nonzero=True)
# Functional equation A(z)+A(1-z)=-log(d), using the known expansion at 1.
A0 = 1/(phi*z) - c - 1/phi - ld + a*z
Phi0 = A0/(z*(z-1))-1/(phi*(z-1)**2)-c/(z-1)
series = s.series(Phi0,z,0,1).removeO().expand()
assert s.simplify(series.coeff(z,-2)+1/phi)==0
assert s.simplify(series.coeff(z,-1)-c-ld)==0
u=s.symbols('u', positive=True)
res0=s.residue(Phi0*s.exp((z-1)*u),z,0)
assert s.simplify(res0-(c+ld-u/phi)*s.exp(-u))==0

# The exact lower-order counting term integrates to the claimed y^-1 correction.
y=s.symbols('y', positive=True)
H=(c+ld-s.log(y)/phi)/y
B=s.log(y)/phi-c-ld-1/phi
assert s.simplify(s.diff(H,y)-B/y**2)==0

# The unconditional zero kernel and its two smoothing factors.
rho=s.symbols('rho')
Z=s.symbols('Z', positive=True)
primitive=(y**(rho-1)-Z**(rho-1))/(rho*(1-rho))
assert s.simplify(s.diff(primitive,y)+y**(rho-2)/rho)==0

# Sharp constant bookkeeping used by the existing final absorption.
assert Fraction(1)+ (Fraction(43)+Fraction(20,45))*Fraction(100,99)==Fraction(39991,891)
assert Fraction(39991,891)<45
assert 7+40*3==127
assert Fraction(1)+Fraction(63,1)/Fraction(63,64)==65
assert Fraction(42500,999)<43
phiQ=3840
assert 64*phiQ+3==245763
assert 2*(64*phiQ+3)+12==491538
assert 2*(64*phiQ+3)+26==491552

# Independent diagnostic at a small split modulus Q=4, d=7.
# This pair tests the general analytic identity; no construction congruence is claimed.
mp.mp.dps=85
chi4=[0,1,0,-1]
chi7=[0,1,1,-1,1,-1,-1]
chi28=[chi4[n%4]*chi7[n%7] for n in range(28)]
def L(zv,co):return mp.dirichlet(zv,co)
def dl(zv,co):return mp.dirichlet(zv,co,1)/L(zv,co)
def zz(zv):return mp.zeta(zv,derivative=1)/mp.zeta(zv)
def av(zv):return (dl(zv,chi7)-zz(zv)+dl(zv,chi28)-dl(zv,chi4))/2
checks=[]
for re,im in [('0.3','0.7'),('0.8','1.25'),('1.4','0.4')]:
 zv=mp.mpc(re,im)
 residual=abs(av(zv)+av(1-zv)+mp.log(7))
 assert residual<mp.mpf('1e-75')
 checks.append({'s':str(zv),'absolute_residual':mp.nstr(residual,18)})

out={
 'symbolic_assertions_passed':True,
 'Phi_double_pole_coefficient':str(s.simplify(series.coeff(z,-2))),
 'Phi_simple_pole_coefficient':str(s.simplify(series.coeff(z,-1))),
 'inverse_Mellin_residue_at_zero':str(res0),
 'tail_derivative_identity':True,
 'zero_kernel_identity':True,
 'existing_cancellation_constants':{'coarse':127,'rank_45':str(Fraction(39991,891)),'rank_65':65,'completion_43':str(Fraction(42500,999))},
 'integer_remainder_coefficient':245763,
 'ceiling_remainder_coefficient':str(Fraction(245763)+Fraction(1,3840)),
 'original_floor_coefficient':491538,
 'formal_floor_coefficient':491552,
 'functional_equation_diagnostic':{'Q':4,'d':7,'digits':mp.mp.dps,'checks':checks},
 'scope':'Symbolic identities and a high-precision numerical diagnostic. No zero-count computation and no Lean verification.'
}
print(json.dumps(out,indent=2))
