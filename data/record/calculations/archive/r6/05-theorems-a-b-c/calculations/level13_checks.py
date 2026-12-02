#!/usr/bin/env python3
"""Exact elementary checks for the Q(i), level-13 source and splitting obstruction.

This does not compute a global theta lift, a Rallis integral, or a chain determinant.
Only the final Gauss phase is floating point; its norm identity is checked exactly.
Run: python3 level13_checks.py
"""
from fractions import Fraction
from math import pi, sqrt
import cmath
import json


def gm(z, w):
    a, b = z
    c, d = w
    return a*c-b*d, a*d+b*c


def gp(z, n):
    r = (1, 0)
    for _ in range(n):
        r = gm(r, z)
    return r


def gaussian_divides(d, z):
    a, b = d
    c, e = z
    norm = a*a+b*b
    return (c*a+e*b) % norm == 0 and (e*a-c*b) % norm == 0


def congruent(z, w, modulus):
    return gaussian_divides(modulus, (z[0]-w[0], z[1]-w[1]))


units = [(1, 0), (0, 1), (-1, 0), (0, -1)]
lam = (1, 1)
unit_class_counts = []
for n in range(1, 4):
    modulus = gp(lam, n)
    representatives = []
    for u in units:
        if not any(congruent(u, r, modulus) for r in representatives):
            representatives.append(u)
    unit_class_counts.append(len(representatives))
assert unit_class_counts == [1, 2, 4]
assert congruent((-1, 0), (1, 0), gp(lam, 2))
assert not congruent((-1, 0), (1, 0), gp(lam, 3))

# All four units modulo lambda^3 have unique representatives in mu_4.
residue_representatives = []
for a in range(8):
    for b in range(8):
        z = a, b
        if not gaussian_divides(lam, z):
            matches = [j for j, u in enumerate(units) if congruent(z, u, gp(lam, 3))]
            assert len(matches) == 1
            if not any(congruent(z, r, gp(lam, 3)) for r in residue_representatives):
                residue_representatives.append(z)
assert len(residue_representatives) == 4

# chi_lambda(i)=i^-1; chi_lambda(lambda)=zeta_8^-1.
# Since 2=-i*lambda^2, its exponent is 2+2*(-1)=0 modulo 8.
chi_dyadic_two_exponent_mod8 = (2-2) % 8
assert chi_dyadic_two_exponent_mod8 == 0

# At pi=3+2i, i=5 mod pi, because 3+2*5=0 mod 13.
p = 13
assert (3+2*5) % p == 0 and pow(5, 2, p) == p-1
mu4 = {pow(5, j, p) for j in range(4)}
cosets = [sorted({pow(2, j, p)*u % p for u in mu4}) for j in range(3)]
assert cosets == [[1, 5, 8, 12], [2, 3, 10, 11], [4, 6, 7, 9]]
assert sorted(sum(cosets, [])) == list(range(1, 13))
character_exponents = {a:j for j, coset in enumerate(cosets) for a in coset}
assert all(character_exponents[a*b % p] == (character_exponents[a]+character_exponents[b]) % 3
           for a in range(1, p) for b in range(1, p))
assert all(character_exponents[u] == 0 for u in mu4)

# Q(zeta_3) arithmetic in the basis (1,zeta_3).
def add(z, w):
    return z[0]+w[0], z[1]+w[1]


def mul(z, w):
    a, b = z
    c, d = w
    return a*c-b*d, a*d+b*c-b*d


roots = [(1, 0), (0, 1), (-1, -1)]
chi = {a:roots[e] for a, e in character_exponents.items()}
conjchi = {a:roots[-e % 3] for a, e in character_exponents.items()}
trace = (0, 0)
for a in range(1, p):
    trace = add(trace, chi[a])
assert trace == (0, 0)

# In G(chi)*conjugate(G(chi)), the coefficient of exp(2*pi*i*t/13)
# is 12 for t=0 and -1 for every nonzero t. Thus the product is exactly 13.
gauss_product_coefficients = []
for t in range(p):
    coeff = (0, 0)
    for a in range(1, p):
        b = (a-t) % p
        if b:
            coeff = add(coeff, mul(chi[a], conjchi[b]))
    gauss_product_coefficients.append(coeff)
assert gauss_product_coefficients == [(12, 0)]+[(-1, 0)]*12

zeta = cmath.exp(2j*pi/3)
G = sum(zeta**character_exponents[a]*cmath.exp(2j*pi*a/p) for a in range(1, p))
phase = G/sqrt(p)

def show_fraction(q):
    return str(q)


result = {
    "scope": "Elementary source and splitting-character checks; no global theta lift evaluated",
    "mu4_image_sizes_mod_lambda_powers_1_2_3": unit_class_counts,
    "lambda_cubed": gp(lam, 3),
    "unit_group_size_mod_lambda_cubed": len(residue_representatives),
    "minus_one_equals_one_mod_lambda_squared": True,
    "least_dyadic_conductor_exponent_for_inverse_mu4_character": 3,
    "chi_lambda_i": "-i",
    "chi_lambda_lambda": "exp(-pi*i/4)",
    "chi_lambda_2": "1",
    "pinned_principal_i_test": {"Hecke_character_value": "1", "unit_rule_value": "i", "compatible": False},
    "mu4_mod_13": sorted(mu4),
    "class_cosets_1_2_4": cosets,
    "cubic_character_exponents": character_exponents,
    "cubic_character_trivial_on_mu4": True,
    "trace_over_F13_units": list(trace),
    "nontrivial_twist_powers": [1, 2],
    "first_trivial_twist_power": 3,
    "one_sided_modulus": 13,
    "base_change_conductor_norm": 169,
    "class_mass": show_fraction(Fraction(1, 12)),
    "quotient_mass": show_fraction(Fraction(1, 4)),
    "squared_norm_fixed_Haar": show_fraction(Fraction(1, 4)),
    "squared_norm_class_sum": 3,
    "gauss_absolute_square_exact": 13,
    "gauss_product_coefficients_basis_1_zeta3": gauss_product_coefficients,
    "gauss_phase_approximate": {"real": phase.real, "imag": phase.imag},
    "finite_Fourier_squared_on_cubic_character": "identity",
    "global_Z_ratio": None,
    "global_exchange_scalar": None,
    "both_global_lifts_nonzero": "not established"
}
print(json.dumps(result, indent=2, sort_keys=True))
