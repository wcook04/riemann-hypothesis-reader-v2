#!/usr/bin/env python3
"""Exact symbolic accounting for Appendix A.5. Run from this directory."""
import json
from pathlib import Path
import sympy as sp

n,D,h,E,delta,m,rem,rho = sp.symbols('n D h E delta m rem rho', positive=True)
c=n*(h-m*rem+E)
lower_slack = c+2*delta-D*(h-3*E)
rearranged = (n-D)*h+(n+3*D)*E+2*delta-n*m*rem
assert sp.expand(lower_slack-rearranged)==0
rho_expression = sp.cancel(((n+3*D)*E+2*delta)/n).subs(n,rho*D)
target = (1+3/rho)*E+2*delta/(rho*D)
assert sp.simplify(rho_expression-target)==0
assert 1+3/sp.Rational(1,2)==7
formal = 4*D*E+2*delta
assert sp.simplify(formal/(D/2)-(8*E+4*delta/D))==0
t = sp.symbols('t',positive=True)
coefficient=1+3/(1-4*sp.exp(-2*t))+20*(2*t+sp.log(2+sp.exp(-2*t)))/((1-4*sp.exp(-2*t))*t)
assert sp.limit(coefficient,t,sp.oo)==44
result={
    'exact_rearrangement':True,
    'rank_ratio_identity':True,
    'paper_half_rank_coefficient':7,
    'formal_half_rank_coefficient':8,
    'full_rank_limit_before_index':4,
    'limiting_total_coefficient_after_index':44,
    'hypotheses':['n>0','D>0','n<=D','h>=0','E>=0','delta>=0','n>=D/2 for the half-rank bounds'],
    'note':'Symbolic identity check. The hypotheses and inequality directions are justified in A.5.'
}
Path('cancellation.output.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
