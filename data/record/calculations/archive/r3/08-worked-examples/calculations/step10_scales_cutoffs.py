#!/usr/bin/env python3
"""Step 10: exact exponent bookkeeping and actual small-cutoff prime sums.

Run: python3 calculations/step10_scales_cutoffs.py
Requires mpmath. Exponents and prime-sum coefficients use exact integers/Fraction.
Decimal logarithms are evaluated at 70 digits, not interval-certified.
"""
from fractions import Fraction as F
from math import isqrt
import mpmath as mp

mp.mp.dps = 70
print('STEP 10: scale of the stated cost bounds')
print('epsilon=1/200; x=2^k; L=x^epsilon=log(b); normalised cost scale m^2/(x*L^2)')
for k in (600,1200,1800):
    L_exp=F(k,200); chosen_m_exp=F(k,2); larger_m_exp=F(2*k,3)
    ratio_exp=2*chosen_m_exp-k-2*L_exp
    counter_exp=2*larger_m_exp-k-2*L_exp
    assert ratio_exp == -F(k,100)
    assert counter_exp == F(97*k,300)
    print(f'x=2^{k}; L=2^{L_exp}; m=2^{chosen_m_exp}; ratio=2^({ratio_exp}); gain 1/m=2^(-{chosen_m_exp})')
    print(f'  counterfactual m=x^(2/3)=2^{larger_m_exp}: ratio=2^{counter_exp}')
print('These are ratios of stated scales; hidden constants are not evaluated, and admissible data require m<=2sqrt(x).')

print('\nAbsorption of the errors in (M), at L=log(b)=128')
L=mp.mpf(128)
log_term=2*L+mp.log(2)+mp.log1p(mp.exp(-2*L)/2)
paper_units=7+40*log_term/L
formal_units=8+40*log_term/L
assert paper_units <= 127 <= L and formal_units <= 128 <= L
print('paper allowance divided by E =',mp.nstr(paper_units,32))
print('formal allowance divided by E =',mp.nstr(formal_units,32))
print('coarse sufficient inequalities: paper <=127 E<=L E; formal <=128 E<=L E')
print('This checks only the final absorption, not a threshold for existence of all proof data.')

print('\nDistant-tail exponent calculation')
eps, eta, B, k = F(1,200), F(7,200), 4800, 60000
assert B*eps == 24
paper_tail_exp = B-4*k
target_exp = -2*k
formal_log_x1_exp = k*eps/12
assert formal_log_x1_exp == 25
assert -B*formal_log_x1_exp == target_exp
assert paper_tail_exp <= target_exp
phi_Q=3840
C=64*phi_Q+3
paper_real=128*phi_Q+18
formal_real=128*phi_Q+32
assert paper_real == 2*C+12 and formal_real == 2*C+26
assert formal_real < 2**(k//200)
print(f'epsilon={eps}; eta={eta}; B={B}; x=2^{k}')
print(f'paper: (log x1)^(-B) <= 2^B*x^(-4)=2^({paper_tail_exp}) <= x^(-2)=2^({target_exp})')
print(f'formal: log x1>=x^(epsilon/12)=2^{formal_log_x1_exp}, hence tail <=2^({target_exp})')
print(f'phi(18480)={phi_Q}; C={C}; real coefficients: paper={paper_real}, formal={formal_real}')
print(f'x^epsilon=2^{k//200} exceeds both fixed coefficients')
print(f'integer exponent=-1/2+6epsilon={-F(1,2)+6*eps}; after absorption={-F(1,2)+7*eps}=-1/2+eta')
print('Scope: conditional arithmetic conversion once the fixed-modulus PNT estimate applies; its onset is not computed.')


def chi(n):
    if n%23==0: return 0
    return 1 if pow(n%23,11,23)==1 else -1


def weighted_sum(y):
    """Return coefficients of log(p) in S_{23,Q=3}(y)."""
    out={}
    for n in range(2,y.numerator//y.denominator+1):
        if n%3!=1: continue
        p=next((p for p in range(2,isqrt(n)+1) if n%p==0),n)
        rest=n
        while rest%p==0: rest//=p
        if rest!=1: continue
        v=(1-chi(n))*(F(1,n)-1/y)
        out[p]=out.get(p,F(0))+v
    return {p:c for p,c in out.items() if c}


def value(coeff):
    return mp.fsum(mp.mpf(c.numerator)/c.denominator*mp.log(p) for p,c in coeff.items())


def rdiff(y,z):
    return value(weighted_sum(y))-value(weighted_sum(z))-mp.log(mp.mpf(y.numerator)*z.denominator/(y.denominator*z.numerator))/2


print('\nReal cutoffs for d=23,Q=3; centring constant cancels in every difference')
for y in (F(15,2),F(21,2)):
    n=y.numerator//y.denominator
    N=n+1
    sy,sn,sN=weighted_sum(y),weighted_sum(F(n)),weighted_sum(F(N))
    assert value(sn) <= value(sy) <= value(sN)
    df=rdiff(y,F(n));dc=rdiff(y,F(N))
    floor_bound=12/mp.mpf(str(y.numerator))*y.denominator
    ceiling_bound=mp.mpf(y.denominator)/(2*y.numerator)
    assert df<=floor_bound and dc<=ceiling_bound
    print(f'y={y}; floor={n}; ceiling={N}; exact S(y) log coefficients={sy}')
    print('  R(y)-R(floor y)=',mp.nstr(df,35))
    print('  R(y)-R(ceil y)=',mp.nstr(dc,35))
    print('  12/y=',mp.nstr(floor_bound,25),'; 1/(phi(Q)y)=',mp.nstr(ceiling_bound,25))
assert rdiff(F(15,2),F(7)) > 0 and rdiff(F(21,2),F(10)) < 0
print('S is increasing in these intervals; R increases in the first and decreases in the second.')
print('All exact scale/constant assertions and numerical cutoff comparisons: PASS')
