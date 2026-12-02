#!/usr/bin/env python3
"""Small checks for the newcomer repairs, not a proof-verification run.

Run: python3 calculations/analytic_checks.py
Requires mpmath 1.3.0. The rational exponent calculations are exact.
The finite Gaussian sums are 80-digit numerical checks of normalisation;
the mathematical justification is MV, Theorem 10.6, and the change of variable
written in notes/ANALYTIC_REVIEW.md. They are not interval certificates.
"""

from fractions import Fraction as F
import json
import mpmath as mp

mp.mp.dps = 80


def rational(x):
    return str(x)


def theta(values, j, u, conjugate=False):
    q = len(values)
    return mp.sqrt(u) * mp.fsum(
        (mp.conj(values[n % q]) if conjugate else values[n % q])
        * (n*u)**j * mp.exp(-mp.pi*n*n*u*u)
        for n in range(1, 401)
    )


families = [
    ("quadratic_mod_4", [0, 1, 0, -1], 1),
    ("quadratic_mod_5", [0, 1, -1, -1, 1], 0),
    ("quartic_mod_5", [0, 1, mp.j, -mp.j, -1], 1),
]
theta_rows = []
for name, values, j in families:
    q = len(values)
    gauss = mp.fsum(values[a] * mp.exp(2*mp.pi*mp.j*a/q) for a in range(q))
    root_number = gauss / (mp.j**j * mp.sqrt(q))
    for u in [mp.mpf("0.2"), mp.mpf("0.7"), mp.mpf("1.3")]:
        other = 1/(q*u)
        residual = abs(theta(values,j,u)-root_number*theta(values,j,other,True))
        assert residual < mp.mpf("1e-70")
        theta_rows.append({
            "character": name, "q":q, "parity":j,
            "u":str(u), "reflected_u":mp.nstr(other,30),
            "absolute_residual":mp.nstr(residual,8),
            "terms_per_sum":400,
        })

beta = F(3,4)
delta = (beta-F(1,2))/9
weight = (beta-F(1,2))/(2-F(1,2))
interpolation = 4*delta*(1-weight)-weight
assert interpolation == -2*delta-24*delta*delta == F(-2,27)
bad_exponent = (2+delta-2*delta)/2
assert bad_exponent == F(71,72)

epsilon = F(1,200)
tail_B = F(24,1)/epsilon
assert tail_B == 4800
assert tail_B*epsilon/12 == 2
main_exponent = F(-1,2)+6*epsilon
final_exponent = main_exponent+epsilon
assert main_exponent == F(-47,100)
assert final_exponent == F(-93,200)
phi = 3840
integer_C = 64*phi+3
ceil_C = F(integer_C,1)+F(1,phi)
paper_floor_C = 2*integer_C+12
formal_floor_C = 2*integer_C+26

result = {
    "scope": "Finite numerical normalisation checks and exact rational algebra only; no Lean elaboration or proof certification.",
    "mpmath_version": mp.__version__,
    "precision_decimal_digits": mp.mp.dps,
    "theta_involution_checks": theta_rows,
    "detector_at_beta_three_quarters": {
        "delta":rational(delta), "right_boundary_weight":rational(weight),
        "full_interpolation_exponent_in_T":rational(interpolation),
        "exported_weaker_exponent_in_T":rational(-2*delta),
        "bad_prime_exponent_in_X":rational(bad_exponent),
    },
    "tail_and_interpolation_algebra": {
        "epsilon":rational(epsilon), "B":int(tail_B),
        "tail_exponent_in_x":rational(-tail_B*epsilon/12),
        "integer_exponent":rational(main_exponent),
        "final_exponent":rational(final_exponent),
        "integer_coefficient":integer_C,
        "adapted_ceiling_coefficient_exact":rational(ceil_C),
        "original_floor_coefficient":paper_floor_C,
        "pinned_formal_floor_coefficient":formal_floor_C,
    },
    "status":"passed",
}
print(json.dumps(result,indent=2))
