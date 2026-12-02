#!/usr/bin/env python3
"""Exact local examples and the elementary part of the d=9239 claim.

Run: python arithmetic_local_checks.py > arithmetic_local_checks.log
This does not reproduce the unspecified number-field valuation census at d=9239.
"""
import json, math
from fractions import Fraction
from pathlib import Path

def primes(n):
    return [p for p in range(2,n+1) if all(p%d for d in range(2,math.isqrt(p)+1))]
def vp_factorial(n,p):
    ans=0
    while n:n//=p;ans+=n
    return ans
def main():
    d=9239;forms=[]
    for a in range(1,math.isqrt(d//3)+1):
        for b in range(-a,a+1):
            if (b*b+d)%(4*a):continue
            c=(b*b+d)//(4*a)
            if a>c or math.gcd(a,math.gcd(b,c))!=1:continue
            if (abs(b)==a or a==c) and b<0:continue
            forms.append([a,b,c])
    assert len(forms)==139
    inert=[p for p in primes(71) if p!=2 and pow((-d)%p,(p-1)//2,p)==p-1]
    assert inert==[19,23,29,31,41,47,59,61,67,71]
    examples=[]
    for p,h,a,w in [(19,1,241,7),(19,1,241,13),(19,3,20577,2)]:
        gain=Fraction(a,p**h);cost=min(gain,w);ramp=gain-cost
        examples.append({'p':p,'h':h,'a':a,'partner_weight':w,'partner_of_1_mod_18480':(-p**h)%18480,
          'a_side_cost':str(gain),'partner_side_cost':str(w),'cheaper_cost':str(cost),'ramp':str(ramp)})
    U=[[19,0],[8,1]];v=[2,3]
    image=[sum(U[i][j]*v[j] for j in range(2)) for i in range(2)]
    assert image==[38,19] and U[0][0]*U[1][1]-U[0][1]*U[1][0]==19
    theta_units=[]
    for p in inert:
        for m in range(1,p):
            n=m*(p+1)
            assert n<p*p and vp_factorial(n,p)==m
        theta_units.append({'p':p,'orders': [m*(p+1) for m in range(1,p)],
          'factorial_check':'v_p((m(p+1))!)=m for every 1<=m<p'})
    out={'d':d,'d_is_prime':d in primes(d),'class_number':len(forms),'reduced_primitive_forms':forms,
      'inert_primes_at_most_71':inert,'odd_orders_1_through_241':121,
      'orders_after_omitting_identically_zero_tau3':120,
      'valuation_census_status':'NOT_REPRODUCED: the exact algebraic model, scaling and prime-ideal valuation convention are not supplied for this claim.',
      'ramp_examples':examples,'one_block_matrix':{'matrix':U,'vector':v,'image':image,'determinant':19},
      'theta_unit_family_factorial_checks':theta_units}
    Path('arithmetic_local_checks.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k not in ['reduced_primitive_forms','theta_unit_family_factorial_checks']},indent=2))

if __name__=='__main__':main()
