#!/usr/bin/env python3
"""Step 3: exact local zero-order and real-axis-obstruction models.

Fractions certify all pole and residue arithmetic. Hypothetical zero orders
are a model of the residue formula, not claims about zeros of L-functions.
Run: python3 calculations/03_residue_models.py
"""
from decimal import Decimal, localcontext
from fractions import Fraction as F


def add(z, w):
    return z[0] + w[0], z[1] + w[1]


def mul(z, w):
    return z[0] * w[0] - z[1] * w[1], z[0] * w[1] + z[1] * w[0]


def inverse(z):
    norm = z[0] ** 2 + z[1] ** 2
    assert norm
    return z[0] / norm, -z[1] / norm


def cs(z):
    return f"({z[0]}) + ({z[1]})i"


print("MODEL 1. Character weights modulo 5 and hypothetical orders (1,0,1,0).")
orders = (1, 0, 1, 0)
identity_weights = ((F(1), F(0)),) * 4
class_two_weights = ((F(1), F(0)), (F(0), F(-1)), (F(-1), F(0)), (F(0), F(1)))


def weighted_order(weights):
    z = F(0), F(0)
    for n, w in zip(orders, weights):
        z = add(z, (n * w[0], n * w[1]))
    return z


assert weighted_order(identity_weights) == (F(2), F(0))
assert weighted_order(class_two_weights) == (F(0), F(0))
print("Class 1 weighted order:", cs(weighted_order(identity_weights)))
print("Class 2 weighted order:", cs(weighted_order(class_two_weights)))
u = F(3, 4)
res_real = F(sum(orders), 4) / (u * (1 - u))
assert res_real == F(8, 3)
z = F(3, 4), F(1, 2)
z_one_minus_z = mul(z, (1 - z[0], -z[1]))
res_complex = mul((F(sum(orders), 4), F(0)), inverse(z_one_minus_z))
assert res_complex == (F(56, 65), F(32, 65))
print(f"At real u=3/4, residue (twist orders zero) = {res_real}.")
print("At z=3/4+i/2, z(1-z) =", cs(z_one_minus_z))
print("At z=3/4+i/2, residue (twist orders zero) =", cs(res_complex))
print("Equal total orders 2 in the untwisted and twisted families give residue 0.")

print("\nMODEL 2. beta=5/8, a=3/4, u=7/8, t=1.")
beta, a, u = F(5, 8), F(3, 4), F(7, 8)
assert beta < a < u < 1
print("R_*(y)=y^(-1/4)*cos(log(y))-2*y^(-1/8).")
print("For y>=1, R_*(y)<=-y^(-1/8)<=0<=y^(-3/8).")
at_256_upper = F(1, 4) - 2 * F(1, 2)
assert at_256_upper == F(-3, 4)
print(f"At y=256, R_*(256)<={at_256_upper}, whereas the upper barrier is 1/8.")


def phi_star(s):
    return -2 / (s - u) + (s - a) / ((s - a) ** 2 + 1)


def deficit(s):
    return 1 / (s - beta) - phi_star(s)


assert phi_star(F(1)) == F(-268, 17)
assert deficit(F(1)) == F(940, 51)
print("Phi_*(1) =", phi_star(F(1)), "; F(1) =", deficit(F(1)))
print("Phi_* poles: 7/8 (residue -2), 3/4+i and 3/4-i (residue 1/2 each).")
print("k | s=7/8+1/k | (s-7/8)F(s), exact | decimal")
with localcontext() as ctx:
    ctx.prec = 45
    for k in (8, 32, 128, 512):
        s = u + F(1, k)
        scaled = (s - u) * deficit(s)
        assert scaled > 0
        value = Decimal(scaled.numerator) / Decimal(scaled.denominator)
        print(f"{k} | {s} | {scaled} | {value:.15f}")
print("Checked conclusion: the positive deficit has abscissa 7/8 and residue +2 there.")
print("Landau stops to the right of the nonreal poles at real part 3/4.")

print("\nMODEL 3. Cancellation at s=1 with phi(Q)=4, c=2, G(s)=2+3(s-1).")
for s in (F(9, 10), F(99, 100), F(101, 100), F(11, 10), F(2)):
    G = 2 + 3 * (s - 1)
    A = s / (4 * (s - 1)) + G
    full = A / (s * (s - 1)) - 1 / (4 * (s - 1) ** 2) - 2 / (s - 1)
    assert full == 1 / s
    print(f"s={s}: A/[s(s-1)] - 1/[4(s-1)^2] - 2/(s-1) = {full} = 1/s.")
print("The removable value is G'(1)-G(1)=3-2=1 exactly.")

