#!/usr/bin/env python3
"""Exact arithmetic for Section 11. Standard-library-only; no theta integral is evaluated."""
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path


def add(z, w):
    return z[0] + w[0], z[1] + w[1]


def neg(z):
    return -z[0], -z[1]


def mul(z, w):
    return z[0] * w[0] - z[1] * w[1], z[0] * w[1] + z[1] * w[0]


def power(z, n):
    r = (1, 0)
    for _ in range(n):
        r = mul(r, z)
    return r


def divides(z, w):
    """Gaussian z divides Gaussian w."""
    n = z[0] ** 2 + z[1] ** 2
    a, b = mul(w, (z[0], -z[1]))
    return a % n == 0 and b % n == 0


lam = (1, 1)
lam3 = power(lam, 3)
units = [(1, 0), (0, 1), (-1, 0), (0, -1)]
reps = []
for z in product(range(4), repeat=2):
    if not any(divides(lam3, add(z, neg(r))) for r in reps):
        reps.append(z)
assert len(reps) == 8
unit_reps = [z for z in reps if not divides(lam, z)]
assert len(unit_reps) == 4


def epsilon(z):
    candidates = [u for u in units if divides(lam3, add(z, neg(u)))]
    assert len(candidates) == 1
    return candidates[0]


assert {epsilon(z) for z in unit_reps} == set(units)
for z, w in product(unit_reps, repeat=2):
    assert epsilon(mul(z, w)) == mul(epsilon(z), epsilon(w))
for z in unit_reps:
    ez = epsilon(z)
    assert epsilon((z[0], -z[1])) == (ez[0], -ez[1])
assert divides(power(lam, 2), (-2, 0))
assert not divides(lam3, (-2, 0))
assert epsilon((-1, 0)) == (-1, 0)
for n in range(-31, 32, 2):
    assert epsilon((n, 0)) == ((1 if n % 4 == 1 else -1), 0)
assert epsilon((3, 2)) == (1, 0)


def conductor_exponent(k):
    for a in range(4):
        modulus = power(lam, a)
        # The character epsilon^k factors through this quotient exactly when
        # it is constant on all equal residue classes among the four units.
        if all(not divides(modulus, add(u, neg(v))) or power(u, k) == power(v, k)
               for u, v in product(units, repeat=2)):
            return a
    raise AssertionError("character does not factor through lambda^3")


assert [conductor_exponent(k) for k in range(1, 5)] == [3, 2, 3, 0]
N = 13
mu4 = {1, 5, 8, 12}
assert len({pow(2, j, N) for j in range(12)}) == 12
cosets = [sorted({r * u % N for u in mu4}) for r in [1, 2, 4]]
assert sorted(sum(cosets, [])) == list(range(1, 13))
assert (3 + 2 * 5) % N == 0

# Exact Q(zeta_3): (a,b) denotes a+b*zeta with zeta^2=-1-zeta.
def zmul(z, w):
    return (z[0] * w[0] - z[1] * w[1],
            z[0] * w[1] + z[1] * w[0] - z[1] * w[1])


zeta = (F(0), F(1))
trace, p = (F(0), F(0)), (F(1), F(0))
for _ in range(12):
    trace = add(trace, p)
    p = zmul(p, zeta)
assert trace == (0, 0)
assert zmul((F(1), F(-1)), (F(2, 3), F(1, 3))) == (1, 0)
class_mass = F(1, 12)
norm_sq = 3 * class_mass
assert norm_sq == F(1, 4)
assert norm_sq / class_mass == 3

pairs = [("X0 to X1", 1, 12), ("X1 to X2", 12, 23),
         ("Y0 to Y1", 2, 12), ("Y1 to Y2", 12, 22)]
pair_rows = [{"arrow": label, "source_rank": n, "target_rank": m,
              "source_character_exponent": n, "target_character_exponent": m,
              "source_character_finite_conductor_exponent": conductor_exponent(n),
              "target_character_finite_conductor_exponent": conductor_exponent(m),
              "target_global_Witt_index": 0,
              "M_minus_w_minus_n": m-n, "M_minus_2n": m-2*n}
             for label, n, m in pairs]
assert all(row["M_minus_w_minus_n"] > 0 for row in pair_rows)
assert 1 + 2 * (10 + 1) == 2 + 2 * 10 + 1

beta, alpha1, eta0, eta1 = map(F, [2, 3, 5, 7])
ratios = [(beta / alpha0) * alpha0 * alpha1 / (eta0 * eta1)
          for alpha0 in map(F, [11, 13])]
assert ratios == [F(6, 35), F(6, 35)]

out = {
    "arithmetic": "exact Gaussian integers and fractions; no numerical truncation",
    "Gaussian_splitting_character": {
        "field": "Q(i)", "lambda": list(lam), "lambda_cubed": list(lam3),
        "quotient_cardinality": len(reps), "unit_cardinality": len(unit_reps),
        "unit_lift_epsilon": [{"residue": list(z), "epsilon": list(epsilon(z))}
                             for z in unit_reps],
        "epsilon_multiplicative": True, "epsilon_commutes_with_conjugation": True,
        "conductor_exponents_for_powers_1_to_4": [3, 2, 3, 0],
        "minus_one_equal_one_mod_lambda_squared": True,
        "minus_one_not_equal_one_mod_lambda_cubed": True,
        "rational_unit_restriction": "epsilon(n)=1 for n=1 mod4, -1 for n=3 mod4",
        "primary_generator_at_13": [3, 2],
        "local_uniformizer_value_at_3_plus_2i": "(3-2i)/sqrt(13)",
        "idele_formula": "chi(x)=(x_inf/a)/abs(x_inf/a) * epsilon(x_lambda/a)^(-1)",
        "proof_of_global_idele_properties": "notes/seesaw-splitting-character.md"
    },
    "torus_source": {
        "N": 13, "pi_N": [3, 2], "i_mod_pi_N": 5,
        "source_level_index": 12, "class_cosets": cosets,
        "class_mass": str(class_mass), "source_norm_squared": str(norm_sq),
        "level_normalised_source_norm_squared": str(norm_sq / class_mass),
        "twelve_term_character_trace": [str(x) for x in trace],
        "difference_preimage_coefficient": "(2+zeta_3)/3",
        "source_dimension": 3, "ramified_source_dimension": 2
    },
    "two_lift_rank_and_character_data": pair_rows,
    "measure_change_example": {"beta": str(beta), "alpha_1": str(alpha1),
                               "eta_0": str(eta0), "eta_1": str(eta1),
                               "c_prime_over_c": str(ratios[0]),
                               "alpha_0_cancels": True},
    "scope": {"classical_splitting_character_constructed": True,
              "compatible_global_theta_kernels_constructed": False,
              "global_theta_integrals_evaluated": False, "c_ss_computed": False,
              "large_data_nonvanishing_proof": "notes/seesaw-nonvanishing.md"}
}
dest = Path(__file__).with_suffix('.output.json')
dest.write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(out, indent=2))
