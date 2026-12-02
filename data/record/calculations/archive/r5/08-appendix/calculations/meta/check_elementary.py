#!/usr/bin/env python3
"""Exact independent checks of the short arithmetic used in the revised text."""
from fractions import Fraction as Q
from pathlib import Path
import json

shell3 = Q(24, 1000)
tail = 8 * (Q(1, 5**5) + Q(1, 8*5**4))
assert shell3 == Q(3, 125)
assert tail == Q(13, 3125)
assert 125*(shell3+tail) == Q(88, 25) < 6
log_tail = Q(3, 644*9**80)
assert log_tail < Q(1, 2**160)
assert Q(12**2, 120) == Q(6, 5)
assert 2 != 1*(2*3)  # rectangular X=(1,0)^t, B=diag(2,3)
result = {
    'shell_three': str(shell3),
    'remaining_shell_bound': str(tail),
    'sharp_pole_constant': str(125*(shell3+tail)),
    'certificate_majorant_constant': 6,
    'log_series_tail_less_than_2_power_minus_160': True,
    'first_scalar_gram_determinant': '6/5',
    'rectangular_counterexample': {'det_XtBX': 2, 'det_XtX_times_det_B': 6},
    'all_assertions_passed': True,
}
Path(__file__).with_suffix('.output.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result, indent=2))
