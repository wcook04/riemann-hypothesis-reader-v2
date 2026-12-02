#!/usr/bin/env python3
"""Exact rational checks for the common-main-term comparison.

Run: python calculations/main_term/check_budgets.py
The rational certificates use fractions only. Decimal evaluations at the end
illustrate the unrounded formulas; they are not interval certificates or data
from an admissible automorphic construction.
"""
from fractions import Fraction as F
from decimal import Decimal as D, localcontext
from pathlib import Path
import json

here=Path(__file__).resolve().parent
constants={
 'coarse_127': F(1)+F(3)*2+4*30,
 'retained_65': F(1)+F(63)*F(64,63),
 'retained_39991_891': F(1)+(F(43)+F(20,45))*F(100,99),
 'sharp_42500_999': F(1)+(F(1)+F(1,1000)+F(81,2))*F(1000,999),
 'new_34400_999': F(1)+(F(1)+F(1,1000)+F(162,5))*F(1000,999),
 'stopped_18200_999': F(1)+(F(1)+F(1,1000)+F(81,5))*F(1000,999),
 'rank_budget_1350002_124875': F(1)+(F(1)+F(1,1000)+F(550001,62500))*F(1000,999),
}
assert constants['coarse_127']==127
assert constants['retained_65']==65
assert constants['retained_39991_891']==F(39991,891)<45
assert constants['sharp_42500_999']==F(42500,999)<43
assert constants['new_34400_999']==F(34400,999)<35
assert constants['stopped_18200_999']==F(18200,999)<19
assert constants['rank_budget_1350002_124875']==F(1350002,124875)<11
assert F(4,64**2)<F(1,1000)
assert F(20,64**4)<F(1,1000)
assert F(2,40**4)<F(1,1000)
assert F(3,40**4)<F(1,1000)
assert F(1,2*841)<F(1,1000)
assert 152<=500**2 and 32<=500**5
assert F(1)+40+F(40**2,2)>=64
assert F(40)+F(20,45)==F(364,9)
assert F(40)+F(20,40)==F(81,2)
assert F(32)+F(16,40)==F(162,5)
assert F(16)+F(8,40)==F(81,5)
assert F(8)+F(16,1000000)+F(32,40)==F(550001,62500)
assert 32*F(39991,891)<1440
assert 32*F(34400,999)<1120
assert 32*F(18200,999)==F(582400,999)<608
assert 32*F(1350002,124875)==F(43200064,124875)<352
# Exact worked comparison already printed in sec-abc.
D0,h,E,delta=100,1000,5,100
full=F(22); near=F(1195,99)
assert D0*(h-3*E)==100*(h-full+E)+2*delta==98500
assert D0*(h-3*E)==99*(h-near+E)+2*delta==98500
# Rational sharp lower-bound extraction is an identity plus a nonnegative cost.
# Difference of right minus left = nonnegative product-formula expression +
# (D*b - U), so its sign follows from the two written hypotheses.
identity={'right_minus_left':'(c+2delta+U+D*(b+E-h)) + (D*b-U)',
          'equals':'c+2delta-D*(h-E-2*b)'}
rows=[]
with localcontext() as ctx:
 ctx.prec=90
 for Lv in [40,45,100,1000]:
  L=D(Lv); b=L.exp(); oldrho=D(1)-D(4)/(b*b); newrho=D(1)-D(20)/(b**4)
  tail=(D(2)+D(1)/(b*b)).ln()
  coarse=D(1)+(D(43)+D(20)*tail/L)/oldrho
  sharp=D(1)+(D(41)+D(20)*tail/L+D(2)/(L**4))/oldrho
  sharper=D(1)+(D(1)+D(8)*(D(1)+(D(2)*b**4-D(38)).ln())/L+D(2)/(L**4))/newrho
  stopped=D(1)+(D(17)+D(8)/L+D(2)/L**4)/oldrho
  u=(L/D(1000000)).exp(); completionrho=D(1)-D(1)/(D(2)*u**2*b)
  completion=D(1)+(D(1)+D(8)*(D(1)+(D(8)*u**2*b).ln())/L+D(3)/L**4)/completionrho
  rows.append({'L':Lv,'normalised_three_E_old_budget':str(+coarse),
               'normalised_E_plus_2b_old_budget_fx_1':str(+sharp),
               'normalised_E_plus_2b_new_budget_fx_1':str(+sharper),
               'normalised_E_plus_2b_stopped_budget_fx_1':str(+stopped),
               'normalised_E_plus_3b_rank_budget_fx_1_u_exp_L_over_1e6':str(+completion)})
result={
 'rational_coefficients':{k:str(v) for k,v in constants.items()},
 'rational_margins':{'45_minus_retained':str(F(45)-constants['retained_39991_891']),
                     '43_minus_sharp':str(F(43)-constants['sharp_42500_999']),
                     '35_minus_new':str(F(35)-constants['new_34400_999']),
                     '19_minus_stopped':str(F(19)-constants['stopped_18200_999']),
                     '11_minus_rank_budget':str(F(11)-constants['rank_budget_1350002_124875']),
                     'sharp_minus_new':str(constants['sharp_42500_999']-constants['new_34400_999'])},
 'integer_cutoff_factors':{'retained_exact':str(32*constants['retained_39991_891']),
                          'retained_rounded':1440,
                          'new_exact':str(32*constants['new_34400_999']),
                          'new_rounded':1120,
                          'stopped_exact':str(32*constants['stopped_18200_999']),
                          'stopped_rounded':608,
                          'rank_budget_exact':str(32*constants['rank_budget_1350002_124875']),
                          'rank_budget_rounded':352},
 'small_cost_checks':{'four_over_64_squared':str(F(4,64**2)),
                       'twenty_over_64_fourth':str(F(20,64**4)),
                       'two_over_40_fourth':str(F(2,40**4)),
                       'three_over_40_fourth':str(F(3,40**4)),
                       'completion_rank_loss_at_u_1_b_841':str(F(1,1682)),
                       'quadratic_exp_lower_at_40':str(F(1)+40+F(40**2,2))},
 'sharp_lower_identity':identity,
 'worked_comparison':{'full_rank_t':str(full),'near_full_rank_t':str(near),
                      'common_value':98500},
 'illustrative_decimal_formula_values':rows,
 'decimal_scope':'90-digit Decimal evaluations of scalar bounds, without a claim of interval certification or realisation by admissible forms.',
 'status':'all exact rational assertions passed'
}
(here/'check_budgets.output.json').write_text(json.dumps(result,indent=2)+'\n')
(here/'check_budgets.command.txt').write_text('python calculations/main_term/check_budgets.py\n')
print(json.dumps(result,indent=2))
