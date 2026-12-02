#!/usr/bin/env python3
"""Exact checks for revised Section 6.

Command (from the return ZIP root):
    python3 calculations/cm_checks.py
Dependencies: Python 3.12+, python-flint 0.9.0, sympy 1.14.0.
Writes cm_results.json and cm_excess_valuations.csv beside this script.

The sequence is computed by applying the derivation D x=y, D y=-2 x^3,
with y^2=1-x^4. If D^(4m+1)x = y*Q_m(x^4), two applications of D^2 give
an exact three-term update in the powers of x^4. No divisibility bound is
used to generate any derivative.
"""
from __future__ import annotations
import csv
from fractions import Fraction
from hashlib import sha256
import json
from math import comb, factorial, isqrt
from pathlib import Path
import sys
from flint import fmpz, fmpq, fmpq_series, ctx
import flint
import sympy as sp

ROOT=Path(__file__).resolve().parent
MAX_N=6001

def primes_to(n: int) -> list[int]:
    mark=bytearray(b'\x01')*(n+1)
    mark[0:2]=b'\x00\x00'
    for p in range(2,isqrt(n)+1):
        if mark[p]:mark[p*p:n+1:p]=b'\x00'*(((n-p*p)//p)+1)
    return [p for p in range(2,n+1) if mark[p]]

def valuation(n: int | fmpz, p: int) -> int:
    n=abs(n)
    if n==0:raise ValueError('valuation of zero')
    v=0
    while n%p==0:
        n//=p;v+=1
    return v

def derivatives(n: int) -> dict[int,fmpz]:
    q=[fmpz(1)]; out={1:q[0]}
    for m in range((n-1)//4):
        r=[fmpz(0)]*(m+2)
        for j,c in enumerate(q):
            k=4*j
            if j:r[j-1]+=c*(k*(k-1)*(k-2)*(k-3))
            r[j]-=c*(k*k*(k-1)*(k+1)+(k+2)**2*(k+3)*(k+1))
            r[j+1]+=c*((k+2)*(k+3)*(k+4)*(k+5))
        q=r;out[4*(m+1)+1]=q[0]
    return out

A=derivatives(MAX_N)
assert [int(A[n]) for n in [1,5,9,13,17]]==[1,-12,3024,-4390848,21224560896]
assert A[13] == -(2**6)*(3**4)*7*(11**2)
assert A[17] == (2**8)*(3**6)*(7**2)*11*211
assert valuation(A[13],11)==2
# Independent direct exponential-series recurrence from sl''=-2 sl^3.
ind=[0]*66;ind[1]=1
for n in range(64):
    ind[n+2]=-2*sum(comb(n,i)*comb(n-i,j)*ind[i]*ind[j]*ind[n-i-j]
                      for i in range(n+1) for j in range(n-i+1))
assert all(ind[n]==int(A.get(n,0)) for n in range(66))
primes=primes_to(8101);inert=[p for p in primes if p%4==3 and p<=MAX_N]
excess=[];total=0;equal=0;violations=[]
for n,a in A.items():
    for p in inert:
        if p>n:break
        forced=n*p//(p*p-1);quot,rem=divmod(abs(a),fmpz(p)**forced)
        if rem:
            violations.append({'p':p,'a':n,'forced':forced});continue
        extra=valuation(quot,p);actual=forced+extra;total+=1
        if extra:excess.append({'p':p,'a':n,'forced':forced,'actual':actual,'excess':extra})
        else:equal+=1
assert not violations
with (ROOT/'cm_excess_valuations.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['p','a','forced','actual','excess']);w.writeheader();w.writerows(excess)
# Verify the prime-mod-p congruence at every odd p<=199 and all 1<=a with a+p-1<=6001.
recurrence_count=0
for p in primes:
    if p<3:continue
    if p>199:break
    ap=int(A.get(p,0)%p)
    if p%4==1:
        r=(p-1)//4
        assert ap==((-1)**r*comb((p-1)//2,r))%p
    else:assert ap==0
    residues={n:int(v%p) for n,v in A.items()}
    for n in range(1,MAX_N-p+2):
        assert residues.get(n+p-1,0)==(ap*residues.get(n,0))%p
        recurrence_count+=1
# Published n=2001 example, with extraction bounds made explicit.
a2001=A[2001]; inert2001=[p for p in primes if p<2001 and p%4==3]
assert all(valuation(a2001,p)==2001*p//(p*p-1) for p in inert2001)
split6000=[p for p in primes if p<6000 and p%4==1]
assert all(a2001%p for p in split6000)
assert a2001%8101==0
split2000=[p for p in primes if p<2000 and p%4==1]
split_pairs=[{'p':p,'r':n} for p in split2000 for n in range(5,p,4) if A[n]%p==0]
expected=sum(Fraction((p-5)//4,p) for p in split2000)
# The residue 1 cannot contribute because A_1=1; exclude it from the heuristic count.
assert len(split_pairs)==35
assert min(row['p'] for row in split_pairs)==157
assert [row['r'] for row in split_pairs if row['p']==157]==[101]
# Triplication from doubling and the addition formula, with y^2=1-x^4.
x=sp.symbols('x');B=1+x**4
num=2*x*(1-x**4)*B+x*(1-6*x**4+x**8)
den=B**2+4*x**4*(1-x**4)
assert sp.expand(num-x*(3-6*x**4-x**8))==0
assert sp.expand(den-(1+6*x**4-3*x**8))==0
# Sigma for g_2=4, g_3=0: wp=z^-2+sum b_m z^(4m-2), (log sigma)''=-wp.
# Its integral derivative at n=401 provides the printed comparison with the elliptic model.
ctx.cap=102
wp=[fmpq(0)]*101;wp[1]=fmpq(1,5)
for m in range(2,101):
    wp[m]=6*sum((wp[i]*wp[m-i] for i in range(1,m)),fmpq(0))/((4*m-2)*(4*m-3)-12)
log_sigma=[fmpq(0)]+[-wp[m]/((4*m-1)*(4*m)) for m in range(1,101)]
sigma401=fmpq_series(log_sigma,prec=101).exp()[100]*fmpz(factorial(401))
assert sigma401.q==1 and valuation(sigma401.p,3)==48
# Direct symbolic differential-equation verification of the new theta congruence at p=19.
a,b=sp.symbols('A b');U=[sp.Integer(0)]*21;T=[sp.Integer(0)]*21;L=[sp.Integer(0)]*21
for n in range(19):
    U[n+2]=sp.expand(6*sum(comb(n,k)*U[k]*U[n-k] for k in range(n+1))+a*U[n]+(2 if n==0 else 0))
L[2]=b
for n in range(3,21):L[n]=-U[n-2]
T[0]=sp.Integer(1)
for n in range(20):T[n+1]=sp.expand(sum(comb(n,k)*L[k+1]*T[n-k] for k in range(n+1)))
assert sp.Poly(T[20]+U[18],a,b,modulus=19).is_zero
# The general proof is Leibniz at n=p; the symbolic check supplies one reproducible instance.
Q=18480;d=9239;q=Q*3**5;p=19
assert all(d%k for k in range(2,isqrt(d)+1))
assert pow(-d,(p-1)//2,p)==p-1
assert ((-d)**9+1)%19==0
restricted_p=258721
assert all(restricted_p%k for k in range(2,isqrt(restricted_p)+1))
assert restricted_p%Q==1 and pow(-d,(restricted_p-1)//2,restricted_p)==restricted_p-1
ramp_a=57;ramp_kappa=2;nominal=Fraction(ramp_a,p)
results={
 'dependencies':{'python':sys.version.split()[0],'python_flint':flint.__version__,'sympy':sp.__version__},
 'derivatives':{'maximum_n':MAX_N,'nonzero_indices':len(A),'first_values':{str(n):str(A[n]) for n in [1,5,9,13,17,49]},'sequence_sha256':sha256(''.join(f'{n}:{v}\n' for n,v in A.items()).encode()).hexdigest(),'independent_cubic_recurrence_maximum_n':65},
 'sharp_bound_scan':{'range':'primes p=3 mod 4 and indices a=1 mod 4 with p<=a<=6001','pairs':total,'equalities':equal,'excesses':len(excess),'violations':len(violations),'equality_fraction':str(Fraction(equal,total)),'equality_percent':100*equal/total,'excess_csv':'cm_excess_valuations.csv','maximum_excess':max(row['excess'] for row in excess),'maximum_excess_pairs':[row for row in excess if row['excess']==max(r['excess'] for r in excess)]},
 'prime_congruence_scan':{'maximum_prime':199,'maximum_index':MAX_N,'pairs_checked':recurrence_count,'violations':0},
 'example_2001':{'decimal_digits':len(str(abs(a2001))),'inert_primes_below_2001':len(inert2001),'all_inert_exponents_equal_forced':True,'exponents':{str(p):valuation(a2001,p) for p in [2,3,7,11]},'split_primes_below_6000':len(split6000),'split_divisors_below_6000':[],'valuation_at_8101':valuation(a2001,8101),'larger_inert_factors':'not excluded by this computation'},
 'split_prime_scan':{'split_primes_below_2000':len(split2000),'vanishing_pairs':len(split_pairs),'heuristic_expected_excluding_r1':float(expected),'first_prime':min(row['p'] for row in split_pairs),'pairs':split_pairs},
 'triplication':{'numerator_identity':True,'denominator_identity':True,'reduction_mod_3':'-T^9'},
 'sigma_example':{'g2':4,'g3':0,'derivative_order':401,'derivative_integral':True,'valuation_at_3':48,'model_floor':401*3//8},
 'theta_p19':{'U18':str(U[18]),'T20_plus_U18_zero_mod_19':True,'unit_assertion':'uses pinned theorem New.CMLattice.norm_coeff_taylorVia_translatedX_eq_one; not proved by symbolic calculation'},
 'partner_example':{'d':d,'p':p,'q':q,'partner_of_1':(-p)%q,'partner_of_1_h2':pow(p,2,q),'euler_criterion':pow(-d,(p-1)//2,p),'one_beta_integer_coefficient':str(((-d)**9+1)//19)},
 'restricted_partner_example':{'p':restricted_p,'q':q,'partner_of_1':(-restricted_p)%q,'partner_mod_Q':(-restricted_p)%Q},
 'ramp_example':{'p':p,'h':1,'a':ramp_a,'kappa_partner':ramp_kappa,'nominal_gain':str(nominal),'source_cost':str(nominal),'partner_cost':ramp_kappa,'retained_gain':str(max(nominal-ramp_kappa,0))}
}
(ROOT/'cm_results.json').write_text(json.dumps(results,indent=2)+'\n')
print('Exact integer recurrence: all nonzero A_a through a=6001 computed.')
print('Independent cubic recurrence: agreement through a=65.')
print(f'Sharp bound: {total} pairs, {equal} equalities, {len(excess)} excesses, no violations; {100*equal/total:.9f}% equality.')
print(f'Prime congruence: {recurrence_count} pairs checked; no violations.')
print(f'A_2001: {len(str(abs(a2001)))} digits; all {len(inert2001)} inert primes below 2001 attain the bound.')
print(f'No split prime below 6000 divides A_2001; v_8101(A_2001)={valuation(a2001,8101)}.')
print(f'Split-prime table: {len(split2000)} primes below 2000; {len(split_pairs)} zero pairs; heuristic {float(expected):.9f}.')
print('Triplication numerator and denominator: exact symbolic identities pass.')
print('Lemniscatic sigma (g2=4,g3=0): v_3(sigma^(401)(0))=48; model floor=150.')
print('Theta derivative: T_20 + U_18 = 0 modulo 19 as a polynomial in A and b.')
print('Partner and ramp examples: exact integer checks pass.')
print('Outputs: cm_results.json, cm_excess_valuations.csv.')
