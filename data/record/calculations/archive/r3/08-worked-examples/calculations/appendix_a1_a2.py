#!/usr/bin/env python3
"""Recompute Appendix A.1 and A.2, and the Section 6 valuation statistics.

Run: python3 calculations/appendix_a1_a2.py
All derivatives, factorizations, quotient checks and determinant bounds are exact.
Only displayed logarithms are evaluated numerically (mpmath, 90 decimal digits).
The large 10^8 scan is a separate optional programme; its literal claim already
fails at the exact n=1,5,101,... examples printed here.
"""
import csv
import hashlib
import json
import sys
from fractions import Fraction
from math import factorial, prod
from pathlib import Path
import mpmath as mp
from arithmetic_core import (lemniscate_derivatives, primes_up_to, vp,
                             factorial_valuation, bareiss, min_assignment,
                             chi4, ramp_coefficients)

if hasattr(sys, 'set_int_max_str_digits'):
    sys.set_int_max_str_digits(0)
mp.mp.dps = 90
HERE = Path(__file__).resolve().parent


def logq(x):
    if isinstance(x, Fraction):
        return mp.log(abs(x.numerator))-mp.log(x.denominator)
    return mp.log(abs(x))


def ramp(n):
    return mp.fsum(mp.mpf(c.numerator)/c.denominator*mp.log(p)
                   for p,c in ramp_coefficients(n,chi4).items())


def fmt(x, places=12):
    return f'{float(x):.{places}f}'


def check_rounded(value, displayed):
    assert abs(value-mp.mpf(displayed)) < mp.mpf('0.5')*10**(-len(displayed.split('.')[-1]))


def run():
    derivatives=lemniscate_derivatives(6001)
    assert [derivatives[n] for n in (1,5,9,13)] == [1,-12,3024,-4390848]
    primes=primes_up_to(10000)
    print('ARITHMETIC: exact integer derivatives through n=6001; nonzero indices n=1 mod 4.')
    print('Initial A_n:', ', '.join(str(derivatives[n]) for n in (1,5,9,13)))
    varpi=mp.gamma(mp.mpf(1)/4)**2/(2*mp.sqrt(2*mp.pi))
    radius=varpi/mp.sqrt(2)
    logderivative=mp.euler+2*mp.log(2)+3*mp.log(mp.pi)-4*mp.loggamma(mp.mpf(1)/4)
    assert abs(-2*mp.log(radius)-(logderivative-mp.euler+2*mp.log(2/mp.pi)))<mp.mpf('1e-80')
    print('varpi=',mp.nstr(varpi,30),'R=',mp.nstr(radius,30))
    print('Lprime/L(1,chi4)=',mp.nstr(logderivative,30),'period identity checked to 80 decimal places.')

    print('\nAPPENDIX A.1: five printed rows')
    print('n size ramp geometric residual residual/sqrt(n)')
    expected={
        101:('245.18','333.26','-91.22','3.14'),
        201:('621.88','798.85','-181.54','4.57'),
        501:('2000.46','2446.69','-452.49','6.26'),
        1001:('4684.57','5584.78','-904.07','3.86'),
        2001:('10744.89','12547.71','-1807.23','4.41'),
    }
    for n, printed in expected.items():
        size=2*logq(derivatives[n])-mp.loggamma(n+1)
        rampn=ramp(n)
        geometric=2*n*mp.log(2/mp.pi)
        residual=size-rampn-geometric
        vals=[size,rampn,geometric,residual]
        for v,s in zip(vals,printed):
            check_rounded(v,s)
        print(n,*[fmt(v) for v in vals],fmt(abs(residual)/mp.sqrt(n)))
    print('All 20 displayed entries round as printed.')

    a=abs(derivatives[2001])
    inert=[p for p in primes if p<2001 and p%4==3]
    forced=2**1000
    assert vp(a,2)==1000 and len(inert)==155
    for p in inert:
        e=2001*p//(p*p-1)
        assert a%p**e==0 and (a//p**e)%p!=0
        forced*=p**e
    assert a%forced==0
    cofactor=a//forced
    assert all(a%p for p in primes if p<6000 and p%4==1)
    assert a%8101==0
    vals=[2*logq(a),2*logq(forced),2*logq(cofactor),mp.loggamma(2002)]
    for v,s in zip(vals,['23959.01','13762.88','10196.13','13214.13']):
        check_rounded(v,s)
    inert_twice=mp.fsum(2*(2001*p//(p*p-1))*mp.log(p) for p in inert)
    print('\nA_2001 digits:',len(str(a)))
    print('All 155 inert primes below 2001 attain the bound; v_2=1000.')
    print('log(A^2), log(forced^2), log(C^2), log(2001!):',*[fmt(v) for v in vals])
    print('Twice inert contribution:',fmt(inert_twice),'twice 2 contribution:',fmt(2000*mp.log(2)))
    print('Inert-prime share of log|A_2001|:',fmt(inert_twice/(2*logq(a))*100,6)+'%')
    print('C_2001 digits:',len(str(cofactor)),'C_2001 mod 4:',cofactor%4)
    print('No split prime <6000 divides A_2001; 8101 divides it.')
    print('C_2001 SHA256(decimal):',hashlib.sha256(str(cofactor).encode()).hexdigest())
    assert abs(derivatives[17])==2**8*3**6*7**2*11*211
    print('A_17 = 2^8 * 3^6 * 7^2 * 11 * 211; 211>17 and 211 mod 4=3.')

    print('\nSECTION 6: all pairs inert p <= a <= 6001, a=1 mod 4')
    total=0
    exceptions=[]
    for n in range(1,6002,4):
        v=abs(derivatives[n])
        for p in primes:
            if p>n:
                break
            if p%4!=3:
                continue
            e=n*p//(p*p-1)
            q,r=divmod(v,p**e)
            assert r==0,(n,p,e)
            total+=1
            if q%p==0:
                extra=vp(q,p)
                exceptions.append((n,p,e,e+extra,extra))
    print('Pairs:',total,'bound attained:',total-len(exceptions),'strict cases:',len(exceptions))
    print('Attainment percentage:',fmt(mp.mpf(total-len(exceptions))*100/total,9))
    print('First 20 strict cases (a,p,forced,actual,excess):',exceptions[:20])
    print('Maximum valuation excess:',max(row[-1] for row in exceptions))
    with (HERE/'a1_valuation_exceptions.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['a','p','forced_exponent','actual_exponent','excess']);w.writerows(exceptions)

    print('\nSECTION 6: split-prime congruence statistics, p<2000')
    split=[p for p in primes if p<2000 and p%4==1]
    pairs=[(p,n) for p in split for n in range(5,p,4) if derivatives[n]%p==0]
    expectation=sum(mp.mpf((p-1)//4-1)/p for p in split)
    print('Split primes:',len(split),'exceptional pairs:',len(pairs),'1/p heuristic:',fmt(expectation,6))
    print('All exceptional (p,r) pairs:',pairs)
    assert len(split)==147 and len(pairs)==35
    assert min(p for p,n in pairs)==157
    assert [n for p,n in pairs if p==157]==[101]
    assert all((derivatives[n]%157==0)==(n%156==101) for n in range(1,6002,4))
    print('For p=157 all nonzero indices through 6001 agree with a=101 mod 156.')

    print('\nAPPENDIX A.1: literal 0.17 sqrt(n) claim')
    violations=[]
    for n in range(1,6002,4):
        delta=2*logq(derivatives[n])-mp.loggamma(n+1)-ramp(n)-2*n*mp.log(2/mp.pi)
        if abs(delta)>mp.mpf('0.17')*mp.sqrt(n):
            violations.append((n,delta,abs(delta)/mp.sqrt(n)))
    print('Exact-derivative check n<=6001: violations:',len(violations))
    print('Last violation in this range:',violations[-1][0],fmt(violations[-1][1]),fmt(violations[-1][2]))
    print('Largest normalised residual:',max((float(r),n) for n,d,r in violations))
    print('This rejects the unqualified printed range; no asymptotic inference is used.')
    with (HERE/'a1_residual_counterexamples.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['n','residual','absolute_residual_over_sqrt_n'])
        w.writerows((n,mp.nstr(d,30),mp.nstr(r,30)) for n,d,r in violations)

    print('\nAPPENDIX A.2: exact determinants and full budget')
    printed={
        5:['782.0','1070.7','1115.3','483.8','521.1','299.4','294.8','0.0','333.3'],
        101:['3229.2','3715.7','6703.8','3255.8','3304.7','831.8','330.2','2237.2','3474.6'],
        501:['17684.2','18396.8','39323.1','20223.1','20266.6','3049.8','330.2','15676.5','21638.9'],
    }
    for a in (5,101,501):
        degrees=[a+4*j for j in range(8)]
        x=[[derivatives[a+4*i+4*j] for j in range(8)] for i in range(8)]
        det=bareiss(x)
        assert det
        denominator=prod(factorial(n) for n in degrees)
        gram=Fraction(det*det,denominator)
        norms=[sum(Fraction(x[i][j]**2,factorial(degrees[j])) for j in range(8)) for i in range(8)]
        fac={}
        rest=abs(det)
        for p in primes:
            if p>=3000:
                break
            e=vp(rest,p)
            if e:
                fac[p]=e
                rest//=p**e
        guaranteed={}
        for p in primes:
            if p>a+56:
                break
            if p%4!=3:
                continue
            cost=[[(a+4*i+4*j)*p//(p*p-1) for j in range(8)] for i in range(8)]
            g,perm=min_assignment(cost)
            if g:
                guaranteed[p]=g
                assert vp(det,p)>=g
        logfact=mp.fsum(mp.loggamma(n+1) for n in degrees)
        vals=[logq(gram),mp.fsum(logq(v) for v in norms),2*logq(det),
              mp.fsum(2*g*mp.log(p) for p,g in guaranteed.items()),
              mp.fsum(2*e*mp.log(p) for p,e in fac.items() if p%4==3),
              2*fac[2]*mp.log(2),
              mp.fsum(2*e*mp.log(p) for p,e in fac.items() if p%4==1),
              2*logq(rest),logfact]
        for v,s in zip(vals,printed[a]):
            check_rounded(v,s)
        assert logq(gram)<=mp.fsum(logq(v) for v in norms)
        print('a=',a,'logH/Hadamard/logdet2/guaranteed/inert_actual/2/split/rest/factorials:')
        print(' '.join(fmt(v,9) for v in vals))
        print('inert share of logdet2 (%):',fmt(vals[4]/vals[2]*100,6))
        print('Remaining cofactor after primes<3000: digits=',len(str(rest)))
        if a==5:
            expectedfac={2:216,3:109,5:51,7:31,11:17,13:14,17:8,19:7,23:5,29:2,31:1}
            assert fac==expectedfac and rest==1 and gram.denominator==1
            actual_h={p:2*e-sum(factorial_valuation(n,p) for n in degrees) for p,e in fac.items()}
            assert actual_h=={2:301,3:155,5:72,7:44,11:24,13:20,17:11,19:10,23:7,29:2,31:1}
            print('detX factorisation:',fac)
            print('H factorisation:',actual_h)
            print('guaranteed g_p:',guaranteed)
            diagonal=[vp(derivatives[a+8*j],3) for j in range(8)]
            min_actual,_=min_assignment([[vp(v,3) for v in row] for row in x])
            print('3-adic diagonal entry valuations:',diagonal,'minimum actual term:',min_actual)
            assert sum(diagonal)==min_actual==guaranteed[3]==92
            print('3-adic cancellation gain in detX:',fac[3]-min_actual)
            # Independently evaluate the rational Gram determinant by exact elimination.
            from sympy import Matrix, Rational
            gm=Matrix([[sum(Rational(x[i][j]*x[k][j],factorial(degrees[j])) for j in range(8))
                        for k in range(8)] for i in range(8)])
            assert gm.det()==gram.numerator
            print('Independent rational Gram determinant agrees exactly.')
    print('All 27 A.2 budget entries and both a=5 printed factorizations verified.')
    print('\nCHECKS PASSED')


if __name__=='__main__':
    run()
