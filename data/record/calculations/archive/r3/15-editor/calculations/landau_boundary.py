#!/usr/bin/env python3
"""Exact checks for the corrected Landau question.

Command: python3 calculations/landau_boundary.py
Requires SymPy (run with 1.14.0).

The conclusion about the abscissa is analytic, not a numerical inference:
1+cos(v) is nonnegative, bounded, and has integral T+sin(T) on [0,T].
Thus its Laplace integral converges for Re(s)>0 and diverges at s=0.
Its continued transform also has two nonreal boundary poles.
"""
import json
import sympy as sp

v = sp.symbols("v", real=True, nonnegative=True)
s = sp.symbols("s")
positive = 1 + sp.cos(v)
transform = 1 / s + s / (s**2 + 1)
calculated = sp.laplace_transform(positive, v, s, noconds=False)
assert sp.simplify(calculated[0] - transform) == 0
residues = {str(z): str(sp.residue(transform, s, z)) for z in [0, sp.I, -sp.I]}
assert residues == {"0": "1", "I": "1/2", "-I": "1/2"}
signed = s / (s**2 + 1)
assert sp.limit(signed, s, 0) == 0
assert sp.simplify(sp.integrate(positive, (v, 0, sp.symbols("T", positive=True)))
                   - (sp.symbols("T", positive=True) + sp.sin(sp.symbols("T", positive=True)))) == 0

result = {
    "sympy_version": sp.__version__,
    "nonnegative_density": str(positive),
    "transform": str(transform),
    "laplace_convergence_abscissa": str(calculated[1]),
    "residues": residues,
    "integral_to_T": "T + sin(T), which tends to infinity",
    "signed_density": "cos(v)",
    "signed_transform": str(signed),
    "signed_transform_value_at_zero": "0",
    "interpretation": "Positivity forces a singularity at the real abscissa; it does not exclude nonreal boundary singularities.",
    "checks_passed": True,
}
print(json.dumps(result, ensure_ascii=False, indent=2))
