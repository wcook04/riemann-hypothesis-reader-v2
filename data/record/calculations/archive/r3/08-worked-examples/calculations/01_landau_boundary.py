#!/usr/bin/env python3
"""Step 1: a positive density can have a finite value at its abscissa.

All displayed masses are exact Fractions. The logarithmic moment is printed
with Decimal arithmetic; its formula proves divergence without numerics.
Run: python3 calculations/01_landau_boundary.py
"""
from decimal import Decimal, localcontext
from fractions import Fraction


def dec(x: Fraction) -> Decimal:
    return Decimal(x.numerator) / Decimal(x.denominator)


with localcontext() as ctx:
    ctx.prec = 50
    print("Density g(v) = (1+v)^(-2), abscissa = 0, F(0) = 1 exactly.")
    print("T=2^k-1: integral_0^T g = 1-2^(-k), tail = 2^(-k).")
    print("Derivative moment: -integral_0^T v*g(v) dv = 1-2^(-k)-k*log(2).")
    print("k | T | mass (exact) | missing mass (exact) | negative first moment")
    for k in (1, 4, 8, 16, 32):
        T = 2**k - 1
        mass, tail = Fraction(T, T + 1), Fraction(1, T + 1)
        assert mass + tail == 1
        moment = dec(mass) - Decimal(k) * Decimal(2).ln()
        assert moment < 0
        print(f"{k} | {T} | {mass} | {tail} | {moment:.15f}")
    print("Checked conclusion: the value tends to 1, while the first derivative tends to -infinity.")
    print("Analytic justification: for s>0, -F'(s)=integral v*g(v)*exp(-s*v) dv;")
    print("monotone convergence as s decreases to 0 gives +infinity.")
    print("The boundary is singular although its value is finite; no prime remainder is asserted.")

