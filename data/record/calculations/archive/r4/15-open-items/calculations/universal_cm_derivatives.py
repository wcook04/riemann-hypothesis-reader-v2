#!/usr/bin/env python3
"""Exact universal polynomials for (-2 wp / wp')^(n)(0), odd n <= 241.

Write q=z^2 and wp=z^-2 U(q), U=sum c_k q^k.  The equation
wp''=6wp^2-g2/2 gives c_0=1,c_1=0,c_2=g2/20,c_3=g3/28 and
c_k=6 sum_{1<=i<k} c_i*c_(k-i)/((2k+1)(2k-6)) for k>=4.
Then t/z=U/(U-qU'), giving Q_0=1 and
Q_k=c_k-sum_{1<=i<=k}(1-i)c_i Q_(k-i).
The derivative polynomial is (2k+1)! Q_k.  All arithmetic is exact.
"""
from pathlib import Path
import hashlib
import json
from math import factorial, gcd, isqrt
from fractions import Fraction


def add(a,b):
    d=a.copy()
    for ij,x in b.items():
        d[ij]=d.get(ij,Fraction(0))+x
        if not d[ij]:del d[ij]
    return d


def scale(a,c):
    return {ij:x*c for ij,x in a.items() if x*c}


def mul(a,b):
    d={}
    for (i,j),x in a.items():
        for (k,l),y in b.items():
            ij=(i+k,j+l);d[ij]=d.get(ij,Fraction(0))+x*y
    return {ij:x for ij,x in d.items() if x}


def reduced_forms(D):
    rows=[]
    for a in range(1,isqrt(abs(D)//3)+2):
        for b in range(-a,a+1):
            if (b*b-D)%(4*a):continue
            c=(b*b-D)//(4*a)
            if a>c or gcd(gcd(a,b),c)!=1:continue
            if (abs(b)==a or a==c) and b<0:continue
            assert b*b-4*a*c==D
            rows.append([a,b,c])
    return rows


def round_counts(total):
    # A decimal percentage rounded to one decimal is 96.6 iff
    # 96.55 <= 100*n/total < 96.65.  None of these cases is a tie.
    return [n for n in range(total+1) if 9655*total <= 10000*n < 9665*total]


def main():
    K=120
    cs=[{(0,0):Fraction(1)}, {}, {(1,0):Fraction(1,20)}, {(0,1):Fraction(1,28)}]
    for k in range(4,K+1):
        r={}
        for i in range(1,k):r=add(r,mul(cs[i],cs[k-i]))
        cs.append(scale(r,Fraction(6,(2*k+1)*(2*k-6))))
    qs=[{(0,0):Fraction(1)}]
    rows=[]
    for k in range(K+1):
        if k:
            q=cs[k].copy()
            for i in range(1,k+1):q=add(q,scale(mul(cs[i],qs[k-i]),i-1))
            qs.append(q)
        n=2*k+1
        deriv=scale(qs[k],factorial(n))
        assert all(c>0 for c in deriv.values())
        assert all(2*i+3*j==k for i,j in deriv)
        # Independent quotient identity coefficient, before multiplying by n!.
        reconstructed={}
        for i in range(k+1):reconstructed=add(reconstructed,scale(mul(cs[i],qs[k-i]),1-i))
        assert reconstructed==cs[k]
        # A nonzero weighted polynomial factors as g2^a0*g3^b0 times
        # a polynomial in g2^3/g3^2 of degree at most floor(k/6).
        degree=(max(i for i,j in deriv)-min(i for i,j in deriv))//3 if deriv else None
        assert degree is None or degree<=k//6
        rows.append(dict(n=n, terms=[dict(g2_power=i,g3_power=j,numerator=str(c.numerator),
                          denominator=str(c.denominator)) for (i,j),c in sorted(deriv.items())],
                         degree_in_g2_cubed_over_g3_squared=degree))
    assert rows[1]['terms']==[]
    assert all(r['terms'] for r in rows if r['n']!=3)
    assert qs[2]=={(1,0):Fraction(1,10)}
    assert qs[3]=={(0,1):Fraction(3,28)}
    forms=reduced_forms(-9239)
    assert len(forms)==139
    primes=[p for p in range(2,72) if all(p%q for q in range(2,isqrt(p)+1))]
    inert=[p for p in primes if p>2 and pow((-9239)%p,(p-1)//2,p)==p-1]
    assert inert==[19,23,29,31,41,47,59,61,67,71]
    populations={"all_odd_orders_including_zero":1210,
                 "all_nonzero_odd_orders":1200,
                 "only_p_le_n":sum((243-p)//2 for p in inert)}
    out=dict(derivatives=rows, class_forms=forms, class_number=len(forms), inert_primes=inert,
             universally_zero_odd_orders=[r['n'] for r in rows if not r['terms']],
             max_degree_in_j=max(r['degree_in_g2_cubed_over_g3_squared'] or 0 for r in rows),
             proved_zero_exclusion_upper_odd_order=12*len(forms)-1,
             zero_exclusion_argument="For CM discriminant -9239, j has degree 139. The recurrence has nonnegative rational coefficients and gives a nonzero polynomial for every odd order except 3. After monomial factors are removed, its degree in j is at most floor((n-1)/12). For odd n<=1667 this is <139, so no other derivative vanishes. All polynomials through n=241 are computed here, where the degree bound is 20.",
             percentage_populations={name:dict(total=total, equality_counts_rounding_to_96_6=round_counts(total))
                                      for name,total in populations.items()},
             scope="The polynomial list, reduced forms and rounding counts are exact. No d=9239 valuation census is claimed.")
    path=Path("universal_cm_derivatives.json")
    path.write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps({k:v for k,v in out.items() if k not in ['derivatives','class_forms']},indent=2))
    print("polynomials_sha256",hashlib.sha256(path.read_bytes()).hexdigest())
    print("first_derivatives",json.dumps(rows[:6]))


if __name__=="__main__":main()
