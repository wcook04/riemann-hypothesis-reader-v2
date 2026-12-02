#!/usr/bin/env python3
"""Check the path sign and a negative signed-height example exactly."""
import json
from fractions import Fraction

lam1 = (2 - 1) * 2**2 * (2 + 1)
rows = []
for k in range(7):
    full_weight = (-lam1)**k
    normalised = Fraction(full_weight, 4**k)
    assert normalised == (-3)**k
    assert normalised.denominator == 1 and normalised.numerator % 2 == 1
    rows.append({'k': k, 'alternating_path_weight': full_weight,
                 'weight_divided_by_4_to_k': int(normalised)})

# For z=2, the fixed multiplier H=1/2 makes H*z=1 at every place.
# Its archimedean exponent is alpha=-log(2), and every finite cost is 0.
# Thus the signed height bound can be negative.
z, multiplier = Fraction(2), Fraction(1, 2)
assert z * multiplier == 1
print(json.dumps({
    'lambda_1': lam1,
    'alternating_paths': rows,
    'signed_height_example': {
        'z': str(z), 'common_multiplier': str(multiplier),
        'product_at_every_place': str(z * multiplier),
        'archimedean_exponent': '-log(2)',
        'all_finite_allowances': 0,
        'admissible_height_bound': '-log(2)',
        'conjugate_log_size': 'log(2)',
        'scalar_inequality': '-h = log(2) <= log(2)',
    },
}, indent=2))
