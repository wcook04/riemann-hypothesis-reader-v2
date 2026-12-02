#!/usr/bin/env python3
"""Check complete character coverage and sum the stored outward enclosures."""
import hashlib
import json
import math
from pathlib import Path

from flint import acb, arb, ctx, dirichlet_char, fmpz

ctx.prec = 192
ROOT = Path(__file__).resolve().parent
FOLDER = ROOT / 'constant_certificate'
Q, D = 18480, 9239
assert fmpz(D).is_prime()


def number(row):
    return acb(arb(row['real']), arb(row['imag']))


expected = {(f, r) for f in range(1, Q+1) if Q % f == 0
            for r in ([1] if f == 1 else range(1, f))
            if math.gcd(r, f) == 1
            and dirichlet_char(f, r).conductor() == f}
actual = set()
total = acb(0)
nonzero = 0
rows = []
file_hashes = {}
for file in sorted(FOLDER.glob('conductor_*.json')):
    data = json.loads(file.read_text())
    assert data['precision_bits'] == 192 and data['step_bits'] == 40
    assert data['gaussian_cutoff'] == 80
    file_hashes[file.name] = hashlib.sha256(file.read_bytes()).hexdigest()
    for row in data['rows']:
        key = (row['conductor'], row['conrey_number'])
        assert key not in actual
        actual.add(key)
        for name in ['twisted_L_at_1', 'untwisted_L_at_1']:
            if row[name] is not None:
                assert not number(row[name]).contains(0)
                nonzero += 1
        recomputed = number(row['twisted_log_derivative'])
        if row['untwisted_log_derivative'] is not None:
            recomputed -= number(row['untwisted_log_derivative'])
        assert recomputed.overlaps(number(row['difference']))
        total += number(row['difference'])
        rows.append(row)
assert actual == expected and len(actual) == 3840
assert nonzero == 7679
c = (total - arb.const_euler() - 1) / 3840
assert c.imag.contains(0)
lo = arb('-0.003721789078745664263')
hi = arb('-0.003721789078745664261')
assert lo < c.real < hi
summary = json.loads((FOLDER/'summary.json').read_text())
assert summary['complete'] and number(summary['c_ball']).overlaps(c)
assert summary['script_sha256'] == hashlib.sha256((ROOT/'certify_constant.py').read_bytes()).hexdigest()
native = json.loads((FOLDER/'independent_hurwitz_jet_checks.json').read_text())
twisted = json.loads((ROOT/'independent_checks.output.json').read_text())['checks']
assert len(native) == 15 and len(twisted) == 6
assert all(row['overlap'] for row in native + twisted)
output = {
    'schema': 'rubinstein-centring-ledger-verification/1',
    'characters_exactly_covered': len(actual),
    'nonzero_L_balls_checked': nonzero,
    'native_jet_crosschecks': len(native) + len(twisted),
    'strict_decimal_enclosure': ['-0.003721789078745664263', '-0.003721789078745664261'],
    'reconstructed_c_ball': {'real': c.real.str(55, more=True), 'imag': c.imag.str(55, more=True)},
    'conductor_file_sha256': file_hashes,
    'passed': True,
}
(ROOT/'verify_constant_ledger.output.json').write_text(json.dumps(output, indent=2) + '\n')
print(json.dumps({k: v for k, v in output.items() if k != 'conductor_file_sha256'}, indent=2))
