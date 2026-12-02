#!/usr/bin/env python3
"""Certify the elementary good-prime bound d < 10^204 for Q=18480.

Run from return root: python calculations/density/certify_prime_bound.py
Requires python-flint 0.9.0; uses only Arb balls for all real comparisons.
The analytic implication is proved in notes/PRIME-BOUND.md.
No floating-point optimiser and no L-function zero search are used here.
"""
from pathlib import Path
from math import gcd
from fractions import Fraction
import json, platform, hashlib, sys
import flint
from flint import arb, arb_series, ctx

HERE=Path(__file__).resolve().parent
ctx.prec=320
Q=18480
PHI=3840
PRIMES=(2,3,5,7,11)

def R(q):
    q=Fraction(q)
    return arb(q.numerator)/q.denominator

def product(xs):
    z=arb(1)
    for x in xs:z*=x
    return z

def rows():
    """Divisor inversion of exact unit, parity and real-character counts.

    Sum of all characters at -1 is phi(m) iff -1=1 in units.
    Sum of real characters at -1 is #real iff -1 is a square in units.
    Primitive conductor counts follow by divisor inversion.
    Twist by chi_d reverses parity because d=7 mod 8.
    """
    divisors=[m for m in range(1,Q+1) if Q%m==0]
    allp={};diffp={};realp={};realdiffp={};out=[]
    for m in divisors:
        units=[a for a in range(m) if gcd(a,m)==1]
        sub=[n for n in divisors if n<m and m%n==0]
        real_total=sum((a*a-1)%m==0 for a in units)
        allp[m]=len(units)-sum(allp[n] for n in sub)
        diffp[m]=(len(units) if (m-2)%m==0 else 0)-sum(diffp[n] for n in sub)
        realp[m]=real_total-sum(realp[n] for n in sub)
        minus_one_square=(m-1)%m in {a*a%m for a in units}
        realdiffp[m]=(real_total if minus_one_square else 0)-sum(realdiffp[n] for n in sub)
        for parity in (0,1):
            aa=allp[m]+(-1)**parity*diffp[m]
            rr=realp[m]+(-1)**parity*realdiffp[m]
            assert aa%2==0 and rr%2==0
            aa//=2;rr//=2
            assert 0<=rr<=aa and (aa+rr)%2==0
            if aa:
                out.append(dict(M=m, primitive_parity=parity, twist_parity=1-parity,
                    primitive_characters=aa, real_primitive_characters=rr,
                    conjugation_orbits=(aa+rr)//2))
    assert sum(r['primitive_characters'] for r in out)==3840
    assert sum(r['real_primitive_characters'] for r in out)==64
    assert sum(r['conjugation_orbits'] for r in out)==1952
    assert [sum(r['conjugation_orbits'] for r in out if r['twist_parity']==j) for j in (0,1)]==[976,976]
    return out

ROWS=rows()
E=(Fraction(1,134),Fraction(1,140))
PI=arb.pi()
C=(1/(4*(PI/2).cosh()),1/(8*PI*(PI/2).sinh()))
B=(PI/24,PI/(24*(2*PI*arb(1).exp()).sqrt()))
assert 1-arb.const_euler()+arb(3).zeta()/4 < PI.log()
assert B[0]<R('25/4') and B[1]<R('25/4')

def W(a,j):
    x=a+j
    return (x/(2*PI*arb(1).exp()))**x

def coefficients(M,j):
    e=R(E[j]); a=R('1/2')+e; s=1+e
    zz=arb_series([s,1],2).zeta()
    z,zprime=zz[0],zz[1]
    logderiv=zprime/z
    factor=(1+2**(-a))**2/(1+2**(-2*a))
    DA=W(a,j)*factor*(2*a).zeta()**3/(4*a).zeta()
    DB=W(a,j)*factor*(2*a).zeta()/(4*a).zeta()
    Z=z
    for p in PRIMES:
        if M%p:continue
        if p==2:
            DA*=(1-2**(-a))**2
            DB/=(1+2**(-a))**2
        else:
            DA*=(1-arb(p)**(-2*a))**2/(1+arb(p)**(-2*a))
            DB/=1+arb(p)**(-2*a)
        Z*=1-arb(p)**(-s)
        logderiv+=arb(p).log()/(arb(p)**s-1)
    Zprime=Z*logderiv
    O=2*W(R('3/2')+e,j)*(Z**2-2*Z*Zprime)
    assert DA>0 and DB>0 and O>0 and Zprime<0
    def F(d):
        d=d/M
        return d.sqrt()/e+((d+O).sqrt()-d.sqrt())/(1+e)
    K=(F(DA)+F(DB))**2
    return dict(D=DA,D_mu=DB,O=O,K=K)

COEFFICIENTS={(r['M'],r['twist_parity']):coefficients(r['M'],r['twist_parity']) for r in ROWS}

def evaluate(N):
    X=arb(10)**N;L=X.log()
    assert X>8*10**9 and L>24
    supply_normalised=(1-24/L)/(PHI*L)
    contributions=[];sums=[arb(0),arb(0)]
    for r in ROWS:
        M,j,o=r['M'],r['twist_parity'],r['conjugation_orbits']
        e=R(E[j]);logT=(L+arb(M).log())/2
        T=logT.exp()
        assert T>=1 and B[j]/T<R('25/4')
        J_squared_threshold=2*(C[j]**R('6/5')*(T/B[j])**R('1/5')-R('25/4'))
        assert J_squared_threshold>0
        K=COEFFICIENTS[M,j]['K']
        # Sum_{1<=v<=X} J_v^2 <= K T^(2+2e); divide counts by X.
        bad_normalised=o*K*((2+2*e)*logT-L).exp()/J_squared_threshold
        sums[j]+=bad_normalised
        contributions.append(dict(**r, mean_constant=str(K),
            squared_tail_threshold=str(J_squared_threshold),
            bad_count_div_X=str(bad_normalised),
            bad_to_supply=str(bad_normalised/supply_normalised)))
    total=sum(sums,arb(0));ratio=total/supply_normalised
    return dict(decimal_exponent=N,log_X=str(L),
        prime_supply_div_X=str(supply_normalised),
        bad_count_div_X=str(total),bad_to_supply=str(ratio),
        positive_supply_margin_div_X=str(supply_normalised-total),
        log_supply_over_bad=str(-ratio.log()),
        parity_bad_to_supply=[str(v/supply_normalised)for v in sums],
        passed=bool(ratio<1),contributions=contributions)

FAIL=evaluate(203)
PASS=evaluate(204)
assert not FAIL['passed'] and PASS['passed']
assert arb(PASS['bad_to_supply'])<R('874/1000')
assert arb(PASS['log_supply_over_bad'])>R('135/1000')
output={
    'schema':'rubinstein-r6-good-prime-bound/1',
    'Q':Q,'residue_class':9239,'phi_Q':PHI,
    'beta':'3/4','height':1,'conclusion':'There exists an eligible good prime d < 10^204.',
    'precision_bits':ctx.prec,'python':platform.python_version(),'python_flint':flint.__version__,
    'averaging_cutoff':'v <= X','conductor_scales':'T_M^2 = M X',
    'epsilon_half_by_twist_parity':[str(q)for q in E],
    'gamma_squared_minima':[str(q)for q in C],
    'right_boundary_constants':[str(q)for q in B],
    'character_totals':3840,'real_characters':64,'conjugation_orbits':1952,
    'orbits_by_twist_parity':[976,976],
    'coefficients':[dict(M=M,twist_parity=j,**{k:str(v)for k,v in row.items()})
        for (M,j),row in COEFFICIENTS.items()],
    'fixed_parameter_previous_exponent':FAIL,'certificate':PASS,
    'scope':'Classical written proof plus interval arithmetic. No explicit good prime, no zero counts, no Lean verification, and no optimality over other parameters or methods.',
    'analytic_derivation':'notes/PRIME-BOUND.md',
    'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'all_assertions_passed':True}
(HERE/'prime_bound.output.json').write_text(json.dumps(output,indent=2)+'\n')
(HERE/'conductor_parity_orbits.json').write_text(json.dumps(ROWS,indent=2)+'\n')
print(json.dumps({k:output[k]for k in ['precision_bits','epsilon_half_by_twist_parity','gamma_squared_minima','right_boundary_constants','character_totals','real_characters','conjugation_orbits','orbits_by_twist_parity']},indent=2))
for t in [FAIL,PASS]:
 print(json.dumps({k:v for k,v in t.items()if k!='contributions'},indent=2))
print('All interval comparisons passed. Certified existence bound: d < 10^204.')
