#!/usr/bin/env python3
"""Certify constants in the conditional conductor-four explicit formula.

Run from calculations/: python3 spectral_bound.py
The script certifies numerical constants only. The use of RH and of linear
independence is stated in notes/CONDUCTOR-4-OSCILLATION.md, not verified here.
"""
from pathlib import Path
from flint import arb, ctx
from fractions import Fraction
import json

ctx.prec = 256
pi, gamma = arb.pi(), arb.const_euler()
lgammaquarter = (arb(1)/4).gamma().log()
ld = gamma + 2*arb(2).log() + 3*pi.log() - 4*lgammaquarter
R = (arb(1)/4).gamma()**2 / (4*pi.sqrt())
K = (2*pi).log()/2 + arb(16).log() - 2*R.log()
E0 = ld - gamma + 2*arb(2).log()
Szeta = 2 + gamma - (4*pi).log()
Sbeta = (4/pi).log() - gamma + 2*ld
S = Szeta + Sbeta
assert (S - (2-2*pi.log()+2*ld)).contains(0)
assert S > arb(20175939785582799649)/10**20
assert S < arb(20175939785582799650)/10**20
assert K-E0 > arb(1402)/1000 and K-E0 < arb(1403)/1000

# For n>=1e8 the elementary remainder differs from K-E0 by <1e-6.
# b_n decreases with n, so b_101 is already more than sufficient here.
b101 = Fraction(6,5**51)
remainder = Fraction(1,10**8) + Fraction(1,12*10**8) + \
    Fraction(1,360*(10**8)**3) + 2*b101/(1-b101)
assert remainder < Fraction(1,10**6)
assert Fraction(1403,1000)+remainder < Fraction(141,100)
bound_at_1e8 = S + (arb(10**8).log()/2+arb(141)/100)/arb(10**8).sqrt()
assert bound_at_1e8 < arb(203)/1000
# (.5 log x+1.41)/sqrt(x) is decreasing for x>=1e8:
assert arb(1)/2-arb(10**8).log()/4-arb(141)/200 < 0

out = {'schema':'round6-conductor4-spectral-constant/1','precision_bits':ctx.prec,
       'L_log_derivative_at_1':str(ld),'zeta_zero_coefficient_mass_under_RH':str(Szeta),
       'beta_zero_coefficient_mass_under_RH':str(Sbeta),
       'combined_mass_under_RH':str(S),
       'certified_combined_mass_decimal_interval':[
           '0.20175939785582799649','0.20175939785582799650'],
       'K4':str(K),'elementary_remainder_constant':str(E0),'K4_minus_E0':str(K-E0),
       'uniform_envelope_coefficient_at_1e8':str(bound_at_1e8),
       'conditional_RH_envelope': '|Delta(n)| < 0.203 sqrt(n), n=1 mod 4, n>=1e8',
       'conditional_RH_and_joint_LI_limsup':str(S),
       'assumption_status':'RH and joint LI are hypotheses; this is not a zero verification.'}
Path(__file__).with_suffix('.output.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
