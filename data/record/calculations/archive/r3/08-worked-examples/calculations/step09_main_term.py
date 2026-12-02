#!/usr/bin/env python3
"""Step 9: exact numerical instances of the final A/B/C inequalities.

Run: python3 calculations/step09_main_term.py
These are arithmetic models of inequalities, not constructed automorphic forms.
"""
from fractions import Fraction as F

print('STEP 9: cancellation of the shared h')
D, E, delta, m, b = 100, F(5), F(100), 10, 20
print(f'D={D}; E={E}; delta={delta}; m={m}; toy near-full-rank parameter b={b}')
for n, h in ((100,10**12),(99,1000)):
    assert (1-F(4,b*b))*D <= n <= D
    r = F((n-D)*h+(3*D+n)*E+2*delta,n)  # r=m*rem; saturate both bounds.
    rem = r/m
    c = n*(h-r+E)
    lower = D*(h-3*E)
    assert lower == c+2*delta
    before_drop = (n-D)*h+(3*D+n)*E+2*delta
    after_drop = (3*D+n)*E+2*delta
    assert n*r == before_drop <= after_drop
    paper_coarse = 7*E+F(4*delta,D)
    lean_coarse = 8*E+F(4*delta,D)
    assert r <= after_drop/n <= paper_coarse <= lean_coarse
    print(f'n={n}; h={h}; c={c}; m*rem={r}; rem={rem}')
    print(f'  lower D(h-3E)={lower}; c+2delta={c+2*delta}: equal')
    print(f'  (n-D)h={(n-D)*h}; n*m*rem={before_drop}; after dropping h: {after_drop}')
    print(f'  bound retaining n={after_drop/n}; paper coarse={paper_coarse}; formal coarse={lean_coarse}')
print('For n=D, changing h leaves the bound m*rem<=22 unchanged.')
print('For n<D, h>=0 makes its remaining coefficient nonpositive; dropping it preserves the upper bound.')
print('Scope: the same toy c satisfies both displayed inequalities; arithmetic consistency is exact.')
