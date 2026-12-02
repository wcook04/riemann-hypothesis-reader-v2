#!/usr/bin/env python3
"""Necessary scale bounds and an explicit conditional scalar-scale witness.
Run: python calculations/admissibility/check_scales.py
This does not supply the unknown vacuum constant or the prime windows.
"""
from fractions import Fraction
from pathlib import Path
from math import isqrt,gcd
from flint import arb,ctx
import json
ctx.prec=256
Q=18480;d=9239;Cmin=Q+2*d+6
eps=Fraction(1,200)
yfactor=6*10**12/arb(eps.numerator)*eps.denominator
n=(594*Q*d*eps.denominator)//eps.numerator+1
# Reduced positive binary quadratic forms of fundamental discriminant -9239.
forms=[]
for a in range(1,isqrt(d//3)+2):
 for b in range(-a,a+1):
  if (b*b+d)%(4*a):continue
  c=(b*b+d)//(4*a)
  if a>c or gcd(gcd(a,abs(b)),c)>1:continue
  if (abs(b)==a or a==c) and b<0:continue
  forms.append([a,b,c])
assert len(forms)==139
h=len(forms)
y=yfactor*Cmin
wlog=arb(10**12)*Cmin
# Every assertion corresponds to one field of Parameters.IsLargeScale.
margins={
 'log_W_le': y-100*(6*wlog+1),
 'const_le': wlog-10**12*Cmin,
 'mul_y_le_W_log':wlog-(2*10**6*y).log(),
 'classNumber_le_log':wlog-arb(2*h+2).log(),
 'n_positive':arb(n),
 'add_one_le_log':wlog-arb(n+1).log(),
 'le_mul_log_W': n*wlog-99*Q*d*y,
 'pow_le_log':wlog-n*(5184*y).log(),
 'mul_two_pow_le_log':wlog-(7776*y*n).log()-n*arb(2).log(),
 'monotone_pow_margin_derivative':arb(10**12)-arb(n)/Cmin,
 'monotone_linear_margin_derivative':arb(10**12)-arb(1)/Cmin}
assert margins['const_le']==0
assert all(v>0 for k,v in margins.items()if k!='const_le')
out=dict(schema='rubinstein-r6-admissibility/1',Q=Q,d=d,C_lower_bound=Cmin,
 necessary_loglog_b=10**12*Cmin,necessary_log_x=10**14*Cmin,
 necessary_log10_x=str(arb(10**14*Cmin)/arb(10).log()),
 epsilon=str(eps),large_scale_log_x_factor=str(yfactor),
 large_scale_log_x_at_minimum_C=str(y),large_scale_log10_x_at_minimum_C=str(y/arb(10).log()),
 auxiliary_n=n,class_number=h,reduced_forms=forms,
 scalar_margins_at_C_minimum={k:str(v)for k,v in margins.items()},
 interpretation='For each C>=36964 that bounds the actual pinned constantBound, the scalar IsLargeScale inequalities hold with epsilon=1/200, log x=1200000000000000*C and the stated n. Missing: a certified upper bound for actual constantBound and the prime-window witness. This is not a full admissibility threshold or a minimum.',
 all_assertions_passed=True)
P=Path(__file__).resolve().parent
(P/'scales.output.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items()if k!='reduced_forms'},indent=2))
