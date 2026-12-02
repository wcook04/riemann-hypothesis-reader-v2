"""Exact finite checks for three explanations in the literature audit.

These are illustrations of adjoints, characteristic polynomials and orbit mass.
They make no numerical or formal claim about the global automorphic proof.
"""

from fractions import Fraction


def pairing(x, y):
    """Hermitian pairing conjugate-linear in its first entry."""
    return x.conjugate() * y


kernel = 1j
f = h = 1 + 0j
lhs = pairing(kernel * f, h)
same_kernel_rhs = pairing(f, kernel * h)
adjoint_rhs = pairing(f, kernel.conjugate() * h)
assert lhs != same_kernel_rhs
assert lhs == adjoint_rhs
print("Adjoint convention: kernel=i, f=h=1")
print(f"  <Tf,h>={lhs}; <f,Th>={same_kernel_rhs}; <f,T*h>={adjoint_rhs}")

print("Equal traces do not determine a determinant:")
for entries in [(1, 3), (2, 2)]:
    tr = sum(entries)
    tr_square = sum(x * x for x in entries)
    det = entries[0] * entries[1]
    recovered = Fraction(tr * tr - tr_square, 2)
    assert recovered == det
    print(f"  diag{entries}: trace={tr}, trace(A^2)={tr_square}, determinant={det}")

print("Mass under level refinement: a group of order 2 acts on three points")
print("  Orbits have sizes 1 and 2, with stabiliser orders 2 and 1.")
coarse_mass = Fraction(1, 2)
refined_mass = Fraction(1, 2) + 1
index = 3
assert refined_mass == index * coarse_mass
print(f"  Coarse class count=1, mass={coarse_mass}; refined class count=2, mass={refined_mass}.")
print(f"  Refined mass = index({index}) * coarse mass; class counts do not obey this rule.")
