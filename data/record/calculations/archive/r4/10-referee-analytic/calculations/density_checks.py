#!/usr/bin/env python3
"""Exact exponents and Arb verification for the analytic referee's twist bounds.

Command: python3 calculations/density_checks.py
Dependency: python-flint 0.9.0. Calculations use 256-bit Arb balls.
The inequalities for the detector and mean are proved in notes/DENSITY-DIRICHLET.md;
this script verifies parameter arithmetic and numerical consequences only.
"""
from fractions import Fraction as F
from pathlib import Path
import json
from flint import arb, ctx

ctx.prec = 256
Q, PHI = 18480, 3840

def A(x):
    if isinstance(x,F): return arb(x.numerator)/x.denominator
    return arb(x)

def constants(e, r):
    e, r = A(e), A(r)
    a1, a2 = arb(1)/2+e, arb(3)/2+e
    c_ms = 9*a1**(2*a1)*(1+arb(2)**a1)*(1+1/(2*e))**3 + 18*a2**(2*a2)*(1+2/e)**3
    c_j = 2*c_ms.sqrt()/e
    eta = (r-e)/2
    k = PHI*c_j*A(Q)**(1-eta)
    return c_ms,c_j,eta,k

def candidate(name,e,r,beta,H,decimal_exponent,detector_decay=None):
    w=(2*beta-1)/3
    lam=w-2*r*(1-w) if detector_decay is None else detector_decay
    eta=(r-e)/2
    assert e>0 and r>e and lam>0
    c_ms,c_j,eta_ball,k=constants(e,r)
    assert eta_ball.contains(A(eta))
    log_x=decimal_exponent*arb(10).log()
    # Larger than the sufficient detector threshold using 144, giving a factor-2 safety margin.
    detection_margin = A(lam)/2*(A(Q).log()+log_x)-((144*arb.pi()**2).log()+5*H*H)
    count_margin = A(eta)*log_x-(2*PHI*k*log_x).log()
    assert log_x>48
    assert log_x>A(8*10**9).log()
    assert detection_margin>0
    assert count_margin>0
    return dict(name=name, beta=str(beta), w=str(w), mean_loss=str(e), detector_power=str(r),
                detector_decay=str(lam), counting_saving=str(eta), H=H,
                C_ms=str(c_ms), C_J=str(c_j), K=str(k), bound='10^'+str(decimal_exponent),
                log_X=str(log_x), detection_log_margin=str(detection_margin),
                count_log_margin=str(count_margin),
                gamma_upper_to_lower_ratio_bound=str(arb(1)/2*(-detection_margin).exp()),
                bad_prime_upper_to_good_supply_lower_ratio=str((-count_margin).exp()),
                all_ball_inequalities_certified=True)

beta=F(3,4)
rows=[
 candidate('Retained original detector and mean; direct prime comparison', F(1,36),F(1,18),beta,1,1496, F(1,18)),
 candidate('Separated detector and mean powers', F(1,250),F(11,125),beta,1,531),
]
# Root-requested simple asymptotic witness (no explicit size claim).
r,e=F(9,100),F(1,200)
w=(2*beta-1)/3
assert w-2*r*(1-w)==F(1,60)
assert (r-e)/2==F(17,400)
assert F(17,400)>F(1,25)
assert 8*(2-beta)*F(1,25)<2*beta-1
# Verify useful rounded constants independently from the display strings.
c_ms,c_j,eta,k=constants(F(1,250),F(11,125))
assert c_j < 44010475
assert k < A(2068)*10**12
result=dict(precision_bits=ctx.prec,Q=Q,phi_Q=PHI,parameterised_conclusion='8(2-beta) eta + 3 pi A < 2 beta - 1 implies B_Q(X,A log X;beta) = O(X^(1-eta))',
            exact_asymptotic_witness=dict(beta='3/4',r='9/100',mean_loss='1/200',decay='1/60',saving='17/400',example_target_saving='1/25'),
            rows=rows,
            scope='Arb verifies constants and inequalities. The underlying analytic estimates are proved separately. No Lean compilation or numerical search for twist zeros is performed.',
            primary_prime_supply='Bennett-Martin-O\'Bryant-Rechnitzer, Illinois J. Math. 62 (2018), Theorem 1.2 and (1.10)-(1.11), arXiv:1802.00085v3 pp.4-5. q=18480, x>=8*10^9; |theta-x/phi|<x/(160 log x).')
path=Path(__file__).with_name('density_checks.output.json')
path.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
