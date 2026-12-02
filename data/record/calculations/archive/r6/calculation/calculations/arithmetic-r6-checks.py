#!/usr/bin/env python3
"""Independent exact arithmetic for the round-six arithmetic notes.

Run: python3 calculations/arithmetic-r6-checks.py
Only the standard library is required. Fractions and integer assertions are
exact; float logarithms are labelled diagnostics. Universal inequalities are
proved in notes/arithmetic-editing.md. This is neither a CM theta computation
nor a Lean build, and it constructs no admissible global datum.
"""
from fractions import Fraction as F
from math import factorial, isqrt, ceil, log, comb
import json


def vf(n, p):
    total = 0
    while n:
        n //= p
        total += n
    return total


def vp(n, p):
    if n == 0:
        raise ValueError('valuation of zero')
    n, total = abs(n), 0
    while n % p == 0:
        n //= p
        total += 1
    return total


def ds(n, p):
    total = 0
    while n:
        n, r = divmod(n, p)
        total += r
    return total


def isprime(n):
    return n >= 2 and all(n % k for k in range(2, isqrt(n)+1))


out = {'scope': __doc__.strip(), 'status': 'all assertions passed'}

# All-multiple theta valuation. The product identity proves the entire unit
# interval without appealing to a finite test range.
tested = 0
for p in [3, 5, 7, 11, 19, 23, 31]:
    for m in range(1001):
        n = m*(p+1)
        value = vf(n,p)-m-vf(m,p)
        digital = F(m+ds(m,p)-ds(n,p),p-1)
        # vp(prod_{j=1}^m(pm+j)) = vf((p+1)m)-vf(pm).
        product = vf(n,p)-vf(p*m,p)
        assert value == product == digital
        assert (value == 0) == (m < p)
        tested += 1
    for r in range(p):
        # Strict gap for a lower exponential-factor summand; vp(m)>=0.
        assert F(p-2,p-1)-F(r,p*p-1) > 0
    for m in range(1001):
        assert F(m,p-1)-vf(m,p) >= 0
out['theta'] = {
    'integer_identities': tested,
    'p19': [{'m':m,'order':20*m,'valuation':vf(20*m,19)-m-vf(m,19)}
            for m in [0,1,18,19,20,37,361]],
    'conditional_residue_gap_at_p3_r2': str(F(1,2)-F(2,8)),
    'compensating_exponential_scalar': 'm/(p-1)-vp(m!)>=0; m is the power index',
}

# Exact field and partner examples from the retained questions.
Q,d,q,p = 18480,9239,4490640,19
assert q == Q*3**5 and isprime(d) and isprime(p)
assert pow(-d,(p-1)//2,p) == p-1
assert (-p)%q == 4490621 and (-p)%Q == 18461
assert p*p == 361 and (p*p)%q != 1
assert ((-d)**9+1)%19 == 0
restricted=258721
assert isprime(restricted) and restricted%Q == 1
assert pow(-d,(restricted-1)//2,restricted)==restricted-1
assert (-restricted)%q == 4231919
assert ((-restricted)%q)%Q == Q-1
out['partner_examples'] = {'d':d,'p':p,'q':q,'partner':(-p)%q,
                           'restricted_prime':restricted,'restricted_partner':(-restricted)%q}

# EGF recurrence from sl''=-2 sl^3, all integer arithmetic.
A=[0]*66
A[1]=1
for n in range(64):
    triple=0
    for i in range(n+1):
        for j in range(n-i+1):
            k=n-i-j
            triple += comb(n,i)*comb(n-i,j)*A[i]*A[j]*A[k]
    A[n+2]=-2*triple
assert {n:A[n] for n in [1,5,9,13,17]} == {
    1:1,5:-12,9:3024,13:-4390848,17:21224560896}
assert all(A[n]==0 for n in range(66) if n%4!=1)
assert vp(A[17],3)==6 and 17*3//8==6
assert F(A[5]**2,factorial(5))==F(6,5)
assert vp(factorial(8),3)==2 and 8*3//8==3
for n in range(1,62):
    assert (A[n+4]-3*A[n])%5==0
out['lemniscate']={'A1':A[1],'A5':A[5],'A9':A[9],'A13':A[13],
                   'A17':A[17],'v3_A17':vp(A[17],3),'fifth_squared_norm':'6/5',
                   'oddness_counterexample_v3_8_factorial':2,'split5_checked_through':65}

# Rowwise and directional costs remain exact.
assert factorial(3)*factorial(1)==6
assert factorial(3)*factorial(1)*3**8*F(8,3)==104976
a=57
assert F(a,19)==3 and min(F(a,19),F(a,57))==1
assert max(F(a,19)-F(a,57),0)==2
out['row_and_ramp']={'row_factorials':'3!*1!=6','squared_row_charge':104976,
                     'a57_p19_kappa1_cost':1,'ramp_gain':2}

# Exact constants in the stronger recurrence and restrictions.
assert F(9,2)+5 == F(19,2)
assert F(39,2)+F(1,2)==20
assert F(13,32)-F(2,5)==F(1,160)
assert F(1,2)/(1-F(5,81)) < 1
# exp(5)>124 follows from this positive finite Taylor sum, so log(124)<5.
exp5_lower=sum(F(5**k,factorial(k)) for k in range(9))
assert exp5_lower > 124
assert 81-4*(1+5)>0
# For b>=3: 3log2+2logb-2>0, since log2>=1/2, logb>=log3>=2/3.
assert 3*F(1,2)+2*F(2,3)-2 > 0
b=10;D=10000;DX=100
old_count=ceil(250*log(50))
new_count=ceil(200*log(19962))
assert (old_count,new_count)==(979,1981)
new_budget=2*D*(1+log(19962))
assert new_count*DX<=new_budget<218032
assert new_budget < 5*D*log(201)
out['rank']={'moment_error':9,'energy_error':5,'recurrence_threshold':19,
             'stopping_threshold':'39/2','restriction_allowance':'1/2',
             'final_missing_coefficient':20,'log124_upper':5,
             'exp5_rational_lower_bound':str(exp5_lower),
             'b10_model':{'D':D,'DX':DX,'old_count':old_count,'new_count':new_count,
                         'new_budget_float_diagnostic':new_budget,'retained_rank':9980}}

# Unabsorbed completion: (20/b^4)(2x1^2b^2+b).
for b in [3,10,64]:
    for x1 in [1,2,10]:
        lhs=F(20,b**4)*(2*x1*x1*b*b+b)
        rhs=F(40*x1*x1,b*b)+F(20,b**3)
        assert lhs==rhs
L=35;rho=F(999,1000)
assert 1-F(20,64**4)>=rho
assert F(2,L**4)<F(1,1000)
c35=1+(33+F(16,35)+F(1,1000))/rho
assert c35 < 35
c45=F(39991,891)
assert c45 < 45
chain=F(12,100)+F(8,10)+F(40,10000)
assert chain == F(231,250) < 1
out['completion_and_cancellation']={
    'completion_per_target_dimension':'40*x1^2/b^2+20/b^3',
    'index_per_target_dimension':'4*(1+log(2*b^4-38))*f*a*L^3',
    'coefficient35_upper':str(c35),'gap_below35':str(35-c35),
    'coefficient35_float_diagnostic':float(c35),
    'coefficient45_upper':str(c45),'gap_below45':str(45-c45),
    'chain_ratio_at_L10':str(chain),
    'hypotheses':'All preceding construction, admissibility, positivity, moment, source-energy, index and completion hypotheses remain. No cutoff for producing admissible data is inferred.'}

# Two independent carrying determinants, and one original Gram determinant.
gram_original=4*2**2*3**2
gram_twisted=4*5**2*7**2
assert (gram_original,gram_twisted)==(144,4900)
assert F(gram_original,gram_twisted)==F(36,1225)
assert F(1,25)*25==1
out['local_determinants']={'original':144,'twisted':4900,'ratio':'36/1225',
                           'two_index_identity':'(1/25)*5^2=1'}

print(json.dumps(out,indent=2,sort_keys=True))
