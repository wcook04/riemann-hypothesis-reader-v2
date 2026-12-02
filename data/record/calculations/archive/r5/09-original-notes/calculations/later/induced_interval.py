#!/usr/bin/env python3
"""Certified decimal interval for the induced chi_4 value at s=2.

Command: python3 audit/later/calculations/induced_interval.py
Decimal rounding is directed throughout. The complete period has total zero
and partial sums between -4 and 4. At N=10Q the tail bound is 4/N^2 by Abel
summation. No special-function evaluation enters the enclosure.
"""
from decimal import Decimal, Context, ROUND_FLOOR, ROUND_CEILING
from math import gcd
import json
Q=73920;N=10*Q
period=[(1 if n%4==1 else -1) if gcd(n,Q)==1 else 0 for n in range(1,Q+1)]
total=0;low=0;high=0
for a in period:
 total+=a;low=min(low,total);high=max(high,total)
assert (total,low,high)==(0,-4,4)
lo=Context(prec=50,rounding=ROUND_FLOOR);hi=Context(prec=50,rounding=ROUND_CEILING)
sl=Decimal(0);su=Decimal(0)
for n in range(1,N+1):
 a=period[(n-1)%Q]
 if a:
  sl=lo.add(sl,lo.divide(Decimal(a),Decimal(n*n)))
  su=hi.add(su,hi.divide(Decimal(a),Decimal(n*n)))
tail=hi.divide(Decimal(4),Decimal(N*N))
lower=lo.subtract(sl,tail);upper=hi.add(su,tail)
assert Decimal('1.005208770349643')<=lower<=upper<=Decimal('1.005208770364285')
print(json.dumps({'modulus':Q,'terms':N,'period_total':total,'partial_sum_range':[low,high],
 'decimal_precision':50,'partial_sum_lower':str(sl),'partial_sum_upper':str(su),
 'tail_bound_upper':str(tail),'certified_lower':str(lower),'certified_upper':str(upper),
 'inside_inherited_interval':True},indent=2))
