#!/usr/bin/env python3
"""Exact small examples and numerical logarithms used in the analytic reader return.

Run: python3 calculations/analytic_reader_checks.py
Dependency: sympy (only for symbolic determinants and rational transforms).
The logarithms are Decimal evaluations, not interval-certified enclosures.
"""
from collections import defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction
import json
import math
import sys
import sympy as s

sys.set_int_max_str_digits(100_000)

def primes_below(n):
    flags=bytearray(b"\x01")*n
    flags[:2]=b"\x00\x00"
    for p in range(2,math.isqrt(n-1)+1):
        if flags[p]:
            start=p*p
            flags[start:n:p]=b"\x00"*(((n-1-start)//p)+1)
    return [p for p in range(2,n) if flags[p]]

def derivatives(wanted):
    poly={1:1}
    result={}
    for m in range((max(wanted)-1)//2+1):
        n=2*m+1
        if n in wanted:
            result[n]=poly.get(1,0)
        if n==max(wanted):
            break
        new=defaultdict(int)
        for r,c in poly.items():
            if r>=2:
                new[r-2]+=r*(r-1)*c
            new[r+2]-=r*(r+1)*c
        poly={r:c for r,c in new.items() if c}
    return result

def main():
    out={}
    z=s.symbols("s")
    signed=z/(z*z+1)
    positive=1/z+signed
    poles=[s.Integer(0),s.I,-s.I]
    residues={str(p):str(s.residue(positive,z,p)) for p in poles}
    assert residues=={"0":"1","I":"1/2","-I":"1/2"}
    out["landau_boundary"]={
        "signed_cosine_transform":str(signed),
        "nonnegative_one_plus_cosine_transform":str(positive),
        "nonnegative_transform_residues":residues,
        "interpretation":"Both have abscissa 0. Positivity forces the real singularity and permits nonreal boundary poles."
    }
    root2=s.sqrt(2)
    alpha=s.sqrt(1+root2)
    beta=s.sqrt(root2-1)
    V=s.Matrix([[alpha,1],[0,1]])
    Vs=s.Matrix([[s.I*beta,1],[0,1]])
    Vsc=s.Matrix([[-s.I*beta,1],[0,1]])
    G=V.conjugate().T*V
    Gs=Vs.conjugate().T*Vs
    Gsc=Vsc.conjugate().T*Vsc
    mixed=Vsc.conjugate().T*Vs
    H=s.simplify(G.det())
    Hs=s.simplify(Gs.det())
    Hsc=s.simplify(Gsc.det())
    Hmixed=s.simplify(mixed.det())
    assert s.simplify(H-(1+root2))==0
    assert s.simplify(Hs-(root2-1))==0
    assert s.simplify(Hmixed-(1-root2))==0
    gap=s.simplify(Hs*Hsc-Hmixed*s.conjugate(Hmixed))
    assert gap==0
    out["mixed_gram"]={
        "H":str(H),"H_sigma":str(Hs),"H_sigma_c":str(Hsc),
        "sigma_H_from_mixed_gram":str(Hmixed),
        "mixed_gram_matrix":str(s.simplify(mixed)),
        "cauchy_schwarz_gap":str(gap)
    }
    x,eps=s.symbols("x epsilon", positive=True)
    ratio=s.simplify(x**eps/x**(eps/6))
    assert s.simplify(ratio-x**(5*eps/6))==0
    out["scale_comparison"]={
        "log_b_over_log_x1_asymptotic":str(ratio),
        "log_x1_over_log_x_asymptotic":str(x**(eps/6)/s.log(x)),
        "interpretation":"For every fixed epsilon>0 both ratios tend to infinity; the floor changes log x1 by o(1)."
    }
    A=derivatives({1,5,9,13,17,101,201,501,1001,2001})
    assert [A[n] for n in [1,5,9,13]]==[1,-12,3024,-4390848]
    factor17=2**8*3**6*7**2*11*211
    assert A[17]==factor17
    n=2001
    inert=[p for p in primes_below(n) if p%4==3]
    assert len(inert)==155
    forced=2**1000
    valuation_mismatches=[]
    for p in inert:
        e=n*p//(p*p-1)
        t=abs(A[n])
        actual=0
        while t%p==0:
            actual+=1
            t//=p
        if actual!=e:
            valuation_mismatches.append([p,e,actual])
        forced*=p**e
    assert not valuation_mismatches
    C,rem=divmod(A[n],forced)
    assert rem==0
    assert len(str(A[n]))==5203
    assert len(str(C))==2215
    assert C%8101==0
    out["lemniscate"]={
        "A17":str(A[17]),
        "A17_factorisation":"2^8 * 3^6 * 7^2 * 11 * 211",
        "inert_prime_above_derivative_order":211,
        "A2001_digits":len(str(A[n])),
        "tested_inert_primes_below_2001":len(inert),
        "valuation_mismatches":valuation_mismatches,
        "forced_part_division_remainder":rem,
        "C2001_digits":len(str(C)),
        "C2001_mod4":C%4,
        "known_split_factor_8101":C%8101==0,
        "scope":"No factorisation of the remaining cofactor or trial division up to 10^7 is performed."
    }
    with localcontext() as ctx:
        ctx.prec=70
        logs={
            "log_A2001_squared":2*Decimal(A[n]).ln(),
            "log_forced_P2001":2*Decimal(forced).ln(),
            "log_C2001_squared":2*Decimal(C).ln(),
            "log_2001_factorial":Decimal(math.factorial(2001)).ln()
        }
        out["lemniscate"]["logarithms_30_decimal_places"]={k:f"{v:.30f}" for k,v in logs.items()}
        assert abs(logs["log_A2001_squared"]-logs["log_forced_P2001"]-logs["log_C2001_squared"])<Decimal("1e-60")
    out["checks"]="All exact assertions passed."
    print(json.dumps(out,indent=2))

if __name__=="__main__":
    main()
