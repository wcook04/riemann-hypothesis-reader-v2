#!/usr/bin/env python3
"""Reproduce the algebra and the explicit examples in revised Section 3.

Command: python3 calculations/criterion_calculations.py
Dependencies: Python 3, sympy, mpmath.
These calculations support the exposition; they do not compile the Lean proof.
"""
import json

import mpmath as mp
import sympy as sp


def main():
    s, n, v, z = sp.symbols("s n v z")
    phi, c, g = sp.symbols("phi c g", nonzero=True)
    kernel = sp.simplify(n ** (-s) * (1 / (s - 1) - 1 / s))
    kernel_difference = sp.factor(kernel - n ** (-s) / (s * (s - 1)))
    A = s / (phi * (s - 1)) + g
    normalisation_difference = sp.factor(
        A / (s * (s - 1)) - 1 / (phi * (s - 1) ** 2)
        - c / (s - 1) - (g / s - c) / (s - 1)
    )
    a, u, t = sp.symbols("a u t", real=True)
    phi_star = -2 / (s - u) + 1 / (2 * (s - a - sp.I * t)) + 1 / (2 * (s - a + sp.I * t))
    residues = {
        "real_pole_u": str(sp.limit((s - u) * phi_star, s, u)),
        "nonreal_pole_a_plus_it": str(sp.limit((s - a - sp.I * t) * phi_star, s, a + sp.I * t)),
        "nonreal_pole_a_minus_it": str(sp.limit((s - a + sp.I * t) * phi_star, s, a - sp.I * t)),
    }
    beta, Y = sp.symbols("beta Y", real=True, positive=True)
    cutoff_value = sp.limit((Y ** (beta - s) - 1) / (s - beta), s, beta)

    mp.mp.dps = 60
    beta_n, a_n, u_n, t_n = map(mp.mpf, ("0.6", "0.7", "0.8", "1.3"))
    s_n = mp.mpc("2.3", "0.4")
    integrand = lambda w: (
        mp.exp((a_n - s_n) * w) * mp.cos(t_n * w)
        - 2 * mp.exp((u_n - s_n) * w)
    )
    numerical_integral = mp.quad(integrand, [0, 1, 4, 12, mp.inf])
    rational_value = -2 / (s_n - u_n) + 1 / (2 * (s_n - a_n - 1j * t_n)) + 1 / (2 * (s_n - a_n + 1j * t_n))

    q, d, residue, crt_integer = 18480, 9239, 19, 166321
    report = {
        "mellin_smoothing_kernel": str(kernel),
        "kernel_identity_difference": str(kernel_difference),
        "normalisation_identity_difference": str(normalisation_difference),
        "cutoff_correction_value_at_beta": str(cutoff_value),
        "model_residues": residues,
        "model_quadrature_parameters": {"beta": str(beta_n), "a": str(a_n), "u": str(u_n), "t": str(t_n), "s": str(s_n)},
        "model_quadrature": mp.nstr(numerical_integral, 45),
        "model_rational_transform": mp.nstr(rational_value, 45),
        "quadrature_absolute_difference": mp.nstr(abs(numerical_integral - rational_value), 8),
        "finite_boundary_value_example_integral": str(sp.integrate(1 / (1 + v) ** 2, (v, 0, sp.oo))),
        "nonprincipal_twist_example": {
            "Q": q, "d": d, "n": crt_integer,
            "n_mod_Q": crt_integer % q,
            "n_mod_d": crt_integer % d,
            "nineteen_to_4619_mod_d": pow(residue, (d - 1) // 2, d),
            "d_is_prime": bool(sp.isprime(d)),
        },
        "verification_scope": "Exact symbolic identities and integer congruences; numerical quadrature is a consistency check, not an interval-certified bound or a Lean replay.",
    }
    assert kernel_difference == 0 and normalisation_difference == 0
    assert cutoff_value == -sp.log(Y)
    assert residues == {"real_pole_u": "-2", "nonreal_pole_a_plus_it": "1/2", "nonreal_pole_a_minus_it": "1/2"}
    assert abs(numerical_integral - rational_value) < mp.mpf("1e-50")
    assert crt_integer % q == 1 and crt_integer % d == residue and pow(residue, (d - 1) // 2, d) == d - 1
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
