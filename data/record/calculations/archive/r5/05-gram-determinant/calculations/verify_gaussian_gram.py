#!/usr/bin/env python3
"""Exact checks of the Q(i) Gram-determinant comparison in Step 8.

Run: python3 verify_gaussian_gram.py > verify_gaussian_gram.output.json
Only the Python standard library is required. All algebra, valuations,
degree weights and multiplicative ledgers use exact rational arithmetic.
This is a finite-dimensional model, not an automorphic theta-lift example.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from math import lcm
import json


@dataclass(frozen=True)
class QI:
    re: F = F(0)
    im: F = F(0)

    def __post_init__(self):
        object.__setattr__(self, "re", F(self.re))
        object.__setattr__(self, "im", F(self.im))

    @staticmethod
    def coerce(x):
        return x if isinstance(x, QI) else QI(x)

    def __add__(self, other):
        z = self.coerce(other)
        return QI(self.re + z.re, self.im + z.im)

    __radd__ = __add__

    def __neg__(self):
        return QI(-self.re, -self.im)

    def __sub__(self, other):
        return self + (-self.coerce(other))

    def __rsub__(self, other):
        return self.coerce(other) - self

    def __mul__(self, other):
        z = self.coerce(other)
        return QI(self.re*z.re-self.im*z.im, self.re*z.im+self.im*z.re)

    __rmul__ = __mul__

    def conjugate(self):
        return QI(self.re, -self.im)

    def norm(self):
        return self.re**2 + self.im**2

    def __truediv__(self, other):
        z = self.coerce(other)
        if z.norm() == 0:
            raise ZeroDivisionError
        w = self*z.conjugate()
        return QI(w.re/z.norm(), w.im/z.norm())

    def __rtruediv__(self, other):
        return self.coerce(other)/self

    def rational(self):
        assert self.im == 0
        return self.re

    def __str__(self):
        return str(self.re) if self.im == 0 else f"({self.re})+({self.im})i"


def matmul(A, B):
    return [[sum((A[i][k]*B[k][j] for k in range(len(B))), QI())
             for j in range(len(B[0]))] for i in range(len(A))]


def adjoint(A):
    return [[z.conjugate() for z in col] for col in zip(*A)]


def det2(A):
    return A[0][0]*A[1][1]-A[0][1]*A[1][0]


def gram(A):
    return matmul(adjoint(A), A)


def vp_integer(n, p):
    n = abs(int(n))
    if not n:
        raise ValueError("valuation of zero is handled separately")
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def vp_rational(x, p):
    x = F(x)
    return vp_integer(x.numerator, p)-vp_integer(x.denominator, p)


def local_v(z, prime):
    """Normalised valuation v(p)=1 on Q(i), None denotes v(0)=+infinity.

    Prime labels 2, 3, 7, 11 denote (1+i), (3), (7), (11);
    5+ and 5- denote (2+i), (2-i). Split primes have local degree 1;
    the ramified and inert primes here have local degree 2.
    """
    z = QI.coerce(z)
    if z == QI():
        return None
    den = lcm(z.re.denominator, z.im.denominator)
    a, b = int(z.re*den), int(z.im*den)
    p = 5 if prime in ("5+", "5-") else int(prime)
    den_v = vp_integer(den, p)
    if prime == "2":
        # Division by 1+i: (a+bi)/(1+i)=((a+b)+(b-a)i)/2.
        ord_ = 0
        while (a+b) % 2 == 0:
            a, b = (a+b)//2, (b-a)//2
            ord_ += 1
        return F(ord_, 2)-den_v
    if prime in ("5+", "5-"):
        # Divide by 2+i or 2-i, retaining exact Gaussian integers.
        sign = 1 if prime == "5+" else -1
        ord_ = 0
        while (2*a+sign*b) % 5 == 0 and (2*b-sign*a) % 5 == 0:
            a, b = (2*a+sign*b)//5, (2*b-sign*a)//5
            ord_ += 1
        return F(ord_)-den_v
    assert p % 4 == 3
    vals = [vp_integer(u, p) for u in (a, b) if u]
    return F(min(vals))-den_v


def integral(z, prime):
    val = local_v(z, prime)
    return val is None or val >= 0


def dump_matrix(A):
    return [[str(z) for z in row] for row in A]


i = QI(0, 1)
w = [[3*(1+i)/5, QI()], [QI(), QI(F(2, 7))]]
T = [
    [[QI(1), QI()], [QI(), QI(1)]],
    [[1/(1+i), QI()], [QI(), QI(F(1, 2))]],
    [[QI(F(1, 3)), QI()], [QI(), QI(1)]],
]
Tw = [matmul(t, w) for t in T]
Z = [det2(gram(t)).rational() for t in T]
G = [det2(gram(v)).rational() for v in Tw]
assert Z == [F(1), F(1, 8), F(1, 9)]
assert G == [F(72, 1225), F(9, 1225), F(8, 1225)]
assert all(G[j] == Z[j]*det2(gram(w)).rational() for j in range(3))
selected = gram(w)[0][0].rational()
auxiliary = gram(w)[1][1].rational()
assert selected == F(18, 25) and auxiliary == F(4, 49)
assert G[0] == selected*auxiliary

gamma = QI(7)
gamma_norm = gamma.norm()
ratio_multiplier = F(1, 72)
denominator_factor = 1/gamma_norm
assert gamma_norm == 49 and denominator_factor == F(1, 49)

places = [
    ("2", 2, 2, 1), ("3", 3, 2, 2),
    ("5+", 5, 1, 0), ("5-", 5, 1, 0),
    ("7", 7, 2, 0), ("11", 11, 2, 0),
]
rows = []
weighted_finite_product_squared = F(1)
for label, p, degree, chosen in places:
    U = QI(5 if p == 5 else 1)
    # At both places above 5, U=5 carries every permitted selected image.
    # At every other place, U=1 carries every such image.
    selected_integral_all = [all(integral(U*v[k][0], label) for k in range(2)) for v in Tw]
    auxiliary_integral_all = [all(integral(gamma*v[k][1], label) for k in range(2)) for v in Tw]
    assert all(selected_integral_all) and all(auxiliary_integral_all)
    assert local_v(U, label) == (1 if p == 5 else 0)
    first_factor = gamma_norm*G[chosen]
    ratio = Z[0]/Z[chosen]
    assert first_factor*denominator_factor*ratio == G[0]
    assert integral(U.conjugate()*U*first_factor, label)
    assert integral(ratio_multiplier*ratio, label)
    index_exponent = 2 if p == 5 else 0
    first_local_abs = F(p)**(-vp_rational(first_factor, p))
    denominator_local_abs = F(p)**(-vp_rational(denominator_factor, p))
    ratio_local_abs = F(p)**(-vp_rational(ratio, p))
    scalar_local_abs = F(p)**(-vp_rational(G[0], p))
    assert first_local_abs <= F(p)**index_exponent
    assert first_local_abs*denominator_local_abs*ratio_local_abs == scalar_local_abs
    weighted_finite_product_squared *= scalar_local_abs**degree
    rows.append({
        "place": label, "rational_prime": p, "local_degree": degree,
        "normalised_weight": str(F(degree, 2)), "chosen_map": chosen+1,
        "carrying_scalar": str(U), "carrying_valuation": str(local_v(U, label)),
        "all_selected_images_integral_after_carrying": selected_integral_all,
        "all_auxiliary_images_integral_after_gamma": auxiliary_integral_all,
        "first_factor_gamma_squared_G": str(first_factor),
        "denominator_factor": str(denominator_factor), "comparison_ratio": str(ratio),
        "first_factor_local_abs": str(first_local_abs),
        "denominator_factor_local_abs": str(denominator_local_abs),
        "comparison_ratio_local_abs": str(ratio_local_abs),
        "fixed_untwisted_G_local_abs": str(scalar_local_abs),
        "common_ratio_multiplier_times_ratio": str(ratio_multiplier*ratio),
    })

# The complete, unnormalised number-field product formula: two complex
# embeddings, finite absolute values with their integer local degrees.
assert G[0]**2 * weighted_finite_product_squared == 1
# Exponentiate the additive five-term ledger, so verification remains exact.
ledger = [selected, F(25), auxiliary, F(49), F(1, 72)]
ledger_product = F(1)
for factor in ledger:
    ledger_product *= factor
assert ledger_product == 1
combined_multiplier = F(49, 72)
assert combined_multiplier*G[0] == F(1, 25)

# No primes have been omitted: all coordinates of Tw have denominators
# supported on {5,7}; the scalar determinants and common multiplier have
# prime support in {2,3,5,7}. Numerators never obstruct local integrality.
for v in Tw:
    for row in v:
        for z in row:
            for u in (z.re, z.im):
                den = u.denominator
                for p in (5, 7):
                    while den % p == 0:
                        den //= p
                assert den == 1

result = {
    "status": "all exact checks passed",
    "scope": "finite-dimensional model over Q(i), outside automorphic admissibility",
    "basis_columns": dump_matrix(w),
    "maps": [dump_matrix(t) for t in T],
    "images": [dump_matrix(v) for v in Tw],
    "operator_gram_determinants_Z": [str(z) for z in Z],
    "completed_gram_determinants_G": [str(g) for g in G],
    "selected_gram_determinant": str(selected),
    "auxiliary_squared_length": str(auxiliary),
    "local_comparisons": rows,
    "all_remaining_finite_places": "all displayed nonzero scalar factors are units outside the primes 2,3,5,7",
    "number_field_product_formula": "(72/1225)^2 * (1/8)^2 * (1/9)^2 * 25 * 25 * 49^2 = 1",
    "normalised_product_formula": "(72/1225) * (1/8) * (1/9) * 25^(1/2) * 25^(1/2) * 49 = 1",
    "exponentiated_five_charge_ledger": [str(x) for x in ledger],
    "ledger_product": str(ledger_product),
    "combined_multiplier": str(combined_multiplier),
    "combined_multiplier_times_fixed_G": str(combined_multiplier*G[0]),
}
print(json.dumps(result, indent=2))
