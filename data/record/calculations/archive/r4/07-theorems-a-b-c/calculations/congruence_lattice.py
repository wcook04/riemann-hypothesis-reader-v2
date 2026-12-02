#!/usr/bin/env python3
"""Exact lattice calculations supporting Section 14's projection discussion.

Run from the return folder:
    python3 calculations/congruence_lattice.py

The general denominator-ideal argument is proved in notes/congruence-lattice.md.
This script verifies polynomial identities symbolically, then checks the Smith
normal forms and scalar denominators in explicit integral lattices. It does not
compute an automorphic congruence module or run a Lean proof.
"""
from __future__ import annotations

import json
from functools import reduce
from math import lcm

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form


def scalar_denominator(matrix: sp.Matrix) -> int:
    return reduce(lcm, (int(sp.denom(x)) for x in matrix), 1)


def diagonal_factors(matrix: sp.Matrix) -> list[int]:
    normal = smith_normal_form(matrix, domain=sp.ZZ)
    return [abs(int(normal[j, j])) for j in range(min(normal.shape))]


def main() -> None:
    r = sp.symbols("r", real=True)
    s = 1 + r**2
    v, w = sp.Matrix([1, r]), sp.Matrix([-r, 1])
    basis = sp.Matrix.hstack(v, w)
    operator = v * v.T
    projection = operator / s
    identities = {
        "orthogonality": sp.expand((v.T * w)[0]) == 0,
        "basis_determinant": sp.expand(basis.det() - s) == 0,
        "projection_idempotent": (projection**2 - projection).applyfunc(sp.simplify) == sp.zeros(2),
        "projection_symmetric": projection == projection.T,
        "first_eigenvalue": (operator * v - s * v).applyfunc(sp.expand) == sp.zeros(2, 1),
        "second_eigenvalue": operator * w == sp.zeros(2, 1),
        "basis_inverse": (basis.inv() - basis.T / s).applyfunc(sp.simplify) == sp.zeros(2),
    }
    assert all(identities.values())

    examples = []
    for rv in (1, 2, 3, 4, 5, 7, 10, 12, 20):
        sv = 1 + rv**2
        b = basis.subs(r, rv)
        e = projection.subs(r, rv)
        invariant_factors = diagonal_factors(b)
        denominator = scalar_denominator(e)
        assert invariant_factors == [1, sv]
        assert denominator == sv
        # The quotient map is (x,y) |-> y-r*x mod s. Its kernel
        # contains both lattice generators, and it is surjective on (0,1).
        quotient_row = sp.Matrix([[-rv, 1]])
        assert quotient_row * b == sp.Matrix([[0, sv]])
        # Multiplication by the scalar denominator clears both projections.
        assert all(sp.denom(x) == 1 for x in sv * e)
        assert all(sp.denom(x) == 1 for x in sv * (sp.eye(2) - e))
        examples.append({
            "r": rv,
            "s": sv,
            "smith_invariants": invariant_factors,
            "lattice_index": abs(int(b.det())),
            "least_scalar_denominator": denominator,
            "prime_factors": {str(p): int(k) for p, k in sp.factorint(sv).items()},
        })

    # Two copies show why total module length can exceed the necessary
    # scalar denominator exponent. At 5 the module has length two, but
    # multiplication by 5 already kills it.
    b5 = basis.subs(r, 2)
    e5 = projection.subs(r, 2)
    b25 = sp.diag(b5, b5)
    e25 = sp.diag(e5, e5)
    assert diagonal_factors(b25) == [1, 1, 5, 5]
    assert b25.det() == 25
    assert scalar_denominator(e25) == 5

    # A local carrying scalar need not work in the conjugate slot of a
    # Hermitian pairing. In Q(i), 5 = pi*bar(pi) has two distinct primes.
    pi = 2 + sp.I
    pi_bar = 2 - sp.I
    y = 1 / pi
    u = pi / pi_bar**3
    other = sp.Integer(1)
    carried = sp.simplify(u * y)
    self_gram = sp.simplify(sp.conjugate(carried) * carried)
    mixed_gram = sp.simplify(sp.conjugate(other * y) * carried)
    assert sp.simplify(carried - pi_bar**-3) == 0
    assert self_gram == sp.Rational(1, 125)
    assert sp.simplify(mixed_gram - pi_bar**-4) == 0
    assert sp.simplify(mixed_gram - sp.conjugate(other) * u * sp.conjugate(y) * y) == 0

    output = {
        "scope": "Exact symbolic identities and explicit lattice models; no automorphic or Lean computation.",
        "symbolic_identities": identities,
        "quotient_map": "(x,y) -> y-r*x modulo 1+r^2",
        "examples": examples,
        "noncyclic_example": {
            "dimension": 4,
            "smith_invariants": diagonal_factors(b25),
            "lattice_index": int(b25.det()),
            "quotient": "(Z/5Z)^2",
            "local_length_at_5": 2,
            "least_scalar_denominator": scalar_denominator(e25),
            "denominator_valuation_at_5": 1,
        },
        "conjugate_place_example": {
            "field": "Q(i)",
            "pi": "2+i",
            "pi_bar": "2-i",
            "v_pi_y": -1,
            "u": "pi / pi_bar^3",
            "v_pi_u": 1,
            "v_pi_carried_y": 0,
            "self_gram": str(self_gram),
            "v_pi_self_gram": -3,
            "conjugate_place_carrying_scalar": 1,
            "mixed_gram": str(mixed_gram),
            "mixed_gram_factorisation": "pi_bar^(-4)",
            "v_pi_mixed_gram": 0,
            "interpretation": "The two slots require carrying scalars at the two conjugate places. Integrality at one place alone does not make a self-Gram integral.",
        },
        "conclusion": "The denominator ideal is the annihilator of the congruence quotient. Over a DVR the largest invariant-factor exponent controls scalar denominators; their sum is the module length and is an upper bound.",
    }
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
