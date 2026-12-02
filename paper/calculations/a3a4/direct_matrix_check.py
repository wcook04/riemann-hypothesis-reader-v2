#!/usr/bin/env python3
"""Peer check the spectral certificate against serialized exact Pi/Gram data.

Run from this directory:
  python3 direct_matrix_check.py > direct_matrix_check.output.txt

Inputs: a4_chain.json, a4_spectral_certificate.json, and the spectral script
for its exact rational conversion and rational root-isolation function.
The matrix evaluation route is independent of its derivative Fourier sums.
"""
import importlib.util
import json
from pathlib import Path
from flint import arb, acb, ctx

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('spectral', HERE/'a4_spectral_certificate.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
ctx.prec = 768
alpha, _ = m.real_root()
delta = acb(0, arb(23).sqrt())
omega = acb(-arb(1)/2, arb(3).sqrt()/2)
data = json.loads((HERE/'a4_chain.json').read_text())
result = json.loads((HERE/'a4_spectral_certificate.json').read_text())


def ev(coefficients):
    return sum((m.rational(coefficients[j])*alpha**j for j in range(3)), arb(0))


def ev6(coefficients):
    return acb(ev(coefficients['x'])) + delta*ev(coefficients['y'])


first_column = [ev6(data['Pi'][j][0]) for j in range(3)]
for k in range(3):
    eigenvalue = sum((first_column[j]*omega**(-k*j) for j in range(3)), acb(0))
    assert eigenvalue.imag.contains(0)
    hits = [j for j, x in enumerate(result['mu_intervals'])
            if (eigenvalue.real-arb(x)).contains(0)]
    assert len(hits) == 1, (k, hits)
    print('Direct Pi eigenvalue', k, 'matches tau-derived mode', hits[0])

logdet = m.rational(data['detPi']).log()
base = [ev(c) for c in data['gram_diagonals'][0]['coefficients']]
for row in data['gram_diagonals'][1:]:
    t = row['m']-1
    now = [ev(c) for c in row['coefficients']]
    change = sum(((now[j]/base[j]).log() for j in range(9)), arb(0))-3*t*logdet
    expected = arb(result['L_t_plus_1_minus_L_1'][str(t)])
    assert (change-expected).contains(0)
    print('Direct exact Gram diagonal ratio matches centred spectral change for t =', t)
    print(change)

assert result['first_integer_t_above_0_05'] == result['last_integer_t_below_0_05']+1
print('All independent direct-matrix consistency checks passed at 768 bits.')
