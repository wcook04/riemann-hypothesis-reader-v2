#!/usr/bin/env python3
"""Independent native Hurwitz-jet checks of several twisted conductors."""
import json
import time
from pathlib import Path

from flint import acb, acb_series, arb, ctx, dirichlet_char, fmpz

ROOT = Path(__file__).resolve().parent
D = 9239
ctx.prec = 128
ctx.cap = 2
assert fmpz(D).is_prime()

checks = []
for f, r in [(3, 2), (4, 3), (5, 2), (5, 4), (8, 3), (16, 3)]:
    data = json.loads((ROOT / 'constant_certificate' / f'conductor_{f:05}.json').read_text())
    row = next(t for t in data['rows'] if t['conrey_number'] == r)
    # Coprime local Conrey labels combine by the ordinary CRT.
    nr = (r + f * (((D - 1 - r) * pow(f, -1, D)) % D)) % (f * D)
    chi = dirichlet_char(f * D, nr)
    assert chi.conductor() == f * D
    base = dirichlet_char(f, r)
    for n in range(1, 21):
        symbol = 0 if n % D == 0 else 1 if pow(n, (D-1)//2, D) == 1 else -1
        assert chi(n).overlaps(base(n) * symbol)
    start = time.monotonic()
    jet = acb_series([1, 1]).dirichlet_l(chi)
    native = jet[1] / jet[0]
    our = acb(arb(row['twisted_log_derivative']['real']), arb(row['twisted_log_derivative']['imag']))
    assert native.overlaps(our), (f, r, native, our)
    result = {
        'inducing_conductor': f,
        'inducing_conrey_number': r,
        'twisted_conductor': f * D,
        'twisted_conrey_number': nr,
        'native_Hurwitz_log_derivative': {'real': native.real.str(40, more=True), 'imag': native.imag.str(40, more=True)},
        'batched_functional_equation_log_derivative': row['twisted_log_derivative'],
        'overlap': True,
        'seconds': time.monotonic() - start,
    }
    print(json.dumps(result), flush=True)
    checks.append(result)

(ROOT / 'independent_checks.output.json').write_text(json.dumps({'D_certified_prime': True, 'checks': checks}, indent=2) + '\n')
