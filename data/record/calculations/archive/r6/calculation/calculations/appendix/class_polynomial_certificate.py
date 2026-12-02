#!/usr/bin/env python3
"""Independent outward-interval certificate for H_{-23}.

Analytic identities: DLMF 20.2.1--20.2.4 and 23.15.7; j=1728J.
Algebraic input: Sutherland, MIT 18.783 (2023), Lecture 20, Theorem 20.12:
the class polynomial has integer coefficients. Reduced forms are enumerated.
No unbounded sum is evaluated without the explicit geometric tail below.
"""
import json
from fractions import Fraction
from pathlib import Path
from math import gcd, isqrt
import mpmath
from mpmath import iv

iv.dps = 80
assert iv.prec == 269
N = 12

def endpoint(t):
    sign, mantissa, exponent, _ = t
    return Fraction((-1 if sign else 1)*mantissa) * (Fraction(2)**exponent)

def interval_record(x):
    lo, hi = map(endpoint, x._mpi_)
    return {"decimal_display": str(x), "lower_exact": str(lo), "upper_exact": str(hi)}

def rectangle(error):
    e = error.b
    return iv.mpc(iv.mpf([-e,e]), iv.mpf([-e,e]))

forms=[]
# A reduced form has |b| <= a <= c, so 23=4ac-b*b >= 3*a*a.
# Lemma 15.10 in Sutherland's 2023 Lecture 15 supplies the fundamental
# region; the proof of Theorem 17.10 identifies the multiplier order.
for a in range(1,isqrt(23//3)+1):
    for b in range(-a,a+1):
        if (b*b+23)%(4*a):
            continue
        c=(b*b+23)//(4*a)
        if gcd(gcd(a,b),c)!=1 or a>c or ((abs(b)==a or a==c) and b<0):
            continue
        forms.append((a,b,c))
assert forms == [(1,1,6),(2,-1,3),(2,1,3)]

records=[]
roots=[]
for a,b,c in forms:
    # Exact phase at these forms avoids interval sine/cosine reduction.
    r=iv.exp(-iv.pi*iv.sqrt(23)/(2*a))
    q=iv.mpc(0,-r) if a==1 else iv.mpc(r/iv.sqrt(2),-b*r/iv.sqrt(2))
    assert r.b < iv.mpf('0.024')
    U=sum((q**(n*(n+1)) for n in range(N+1)),iv.mpc(0))
    V=1+2*sum((q**(n*n) for n in range(1,N+1)),iv.mpc(0))
    W=1+2*sum(((-1)**n*q**(n*n) for n in range(1,N+1)),iv.mpc(0))
    T=sum(((-1)**n*(2*n+1)*q**(n*(n+1)) for n in range(N+1)),iv.mpc(0))
    # For n=N+1+m, n(n+1) >= (N+1)(N+2)+(2*N+4)*m.
    # The T coefficient is 2*N+3+2*m, so summing its linear weight
    # gives (2*N+3)/(1-s)+2*s/(1-s)^2.  For V,W, the corresponding
    # square exponent is >= (N+1)^2+(2*N+3)*m.
    s=r**(2*N+4)
    eU=r**((N+1)*(N+2))/(1-s)
    eV=2*r**((N+1)**2)/(1-r**(2*N+3))
    eT=r**((N+1)*(N+2))*((2*N+3)/(1-s)+2*s/(1-s)**2)
    U+=rectangle(eU);V+=rectangle(eV);W+=rectangle(eV);T+=rectangle(eT)
    # theta2=2 q^(1/4) U; theta3=V; theta4=W; theta1'=2 q^(1/4) T.
    # Taking eighth powers removes all choices of the fourth root.
    denominator=8*q*q*T**8
    dlo,dhi=map(endpoint,denominator.real._mpi_)
    ilo,ihi=map(endpoint,denominator.imag._mpi_)
    assert dlo>0 or dhi<0 or ilo>0 or ihi<0
    j=(256*q*q*U**8+V**8+W**8)**3/denominator
    roots.append(j)
    records.append({"form":[a,b,c],"j_real":interval_record(j.real),"j_imaginary":interval_record(j.imag),"tail_U":str(eU),"tail_V_and_W":str(eV),"tail_T":str(eT),"denominator_real":interval_record(denominator.real),"denominator_imaginary":interval_record(denominator.imag),"denominator_excludes_zero":True})

coefficients=[iv.mpc(1)]
for j in roots:
    nxt=[iv.mpc(0)]*(len(coefficients)+1)
    for k,z in enumerate(coefficients):
        nxt[k]+=z
        nxt[k+1]-=j*z
    coefficients=nxt
expected=[1,3491750,-5151296875,12771880859375]
checks=[]
for z,k in zip(coefficients,expected):
    lo,hi=map(endpoint,z.real._mpi_)
    ilo,ihi=map(endpoint,z.imag._mpi_)
    assert Fraction(k)-Fraction(1,4)<lo<=k<=hi<Fraction(k)+Fraction(1,4)
    assert ilo<=0<=ihi
    assert hi-lo<Fraction(1,10**60)
    checks.append({"integer":k,"real_difference":interval_record(z.real-k),"imaginary":interval_record(z.imag),"unique_integer_within_enclosure":True})

out={"status":"PASS", "mpmath_version":mpmath.__version__,"decimal_precision":iv.dps,"binary_precision":iv.prec,"theta_truncation_N":N,"reduced_forms":forms,"polynomial_descending":expected,"source_inputs":["DLMF 20.2.1--20.2.4 (theta series)","DLMF 23.15.7 and 23.17.5 (J and j=1728J)","Sutherland 18.783 (2023), Lecture 15, Lemma 15.10, pp. 6--7 (fundamental region)","Sutherland 18.783 (2023), Lecture 17, proof of Theorem 17.10, pp. 4--5 (multiplier order)","Sutherland 18.783 (2023), Lecture 20, Theorem 20.12, p. 6 (integrality)"],"method":"Outward interval arithmetic with explicit geometric series tail bounds; each integral coefficient lies in a unique integer interval. The general CM integrality theorem is an external mathematical input; the displayed coefficients are computed, not supplied by that theorem.","roots":records,"coefficient_checks":checks}
path=Path(__file__).with_suffix('.json')
path.write_text(json.dumps(out,indent=2)+'\n')
print('PASS: reduced forms', forms)
print('PASS: exhaustive reduced-form bound a <= sqrt(23/3) < 3; all three denominators exclude zero')
print('PASS: outward theta intervals, N=12, 80 decimal digits / 269 binary bits')
print('PASS: each real coefficient interval has width < 10^-60 and lies within its integer +/- 1/4')
print('PASS: each imaginary coefficient interval contains zero')
print('Certified polynomial (descending coefficients):',expected)
print('Full rational endpoints:',path.name)
