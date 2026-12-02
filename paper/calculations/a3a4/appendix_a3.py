#!/usr/bin/env python3
"""Recompute every Appendix A.3 table entry and local valuation assertion.

Run: python3 calculations/appendix_a3.py
Exact field arithmetic and Hensel lifting; rational enclosures of all logs in
the five printed rows. The log-Gamma computation also encloses c1 directly.
"""
from fractions import Fraction as F
from math import factorial
from pathlib import Path
import csv
import json
import mpmath as mp
from arithmetic_core import (A23,B23,ONE,ZERO,add,sub,scale,mul,powq,inverse,norm,
                             cm_derivatives,chi23,ramp_coefficients,vp)
import rational_intervals as iv

HERE=Path(__file__).resolve().parent
mp.mp.dps=90


def f_poly(r):
    return r*r*r-r-1


def hensel_root(p,root,exponent):
    r=root
    modulus=p
    inv=pow(3*r*r-1,-1,p)
    for k in range(1,exponent):
        assert f_poly(r)%modulus==0
        correction=(-(f_poly(r)//modulus)*inv)%p
        r+=correction*modulus
        modulus*=p
    assert f_poly(r)%modulus==0
    return r,modulus


def local_valuations(x,p):
    """Return (residue_degree, valuation, root_mod_p_or_None) at all primes.

    Disc(alpha^3-alpha-1)=-23 is squarefree, hence Z[alpha]=O_F.
    For p!=23 all factors are unramified. Linear factors lift by Hensel;
    the norm then recovers the unique degree-2 or degree-3 factor valuation.
    """
    assert p!=23 and x!=ZERO
    assert all(c.denominator==1 for c in x)
    n=norm(x)
    assert n.denominator==1
    total=vp(n.numerator,p)
    roots=[r for r in range(p) if f_poly(r)%p==0]
    rows=[]
    for root in roots:
        r,modulus=hensel_root(p,root,total+1)
        a,b,c=(int(z) for z in x)
        value=(a+b*r+c*r*r)%modulus
        assert value!=0
        rows.append((1,vp(value,p),root))
    if len(roots)==1:
        rem=total-rows[0][1]
        assert rem>=0 and rem%2==0
        rows.append((2,rem//2,None))
    elif len(roots)==0:
        assert total%3==0
        rows=[(3,total//3,None)]
    else:
        assert len(roots)==3 and sum(v for f,v,r in rows)==total
    assert sum(f*v for f,v,r in rows)==total
    return rows


def print_interval(label,value):
    print(label,iv.decimal_interval(value))


def run():
    reduced=[]
    for a in range(1,4):
        for b in range(-a,a+1):
            if (b*b+23)%(4*a):
                continue
            c=(b*b+23)//(4*a)
            if a>c or ((abs(b)==a or a==c) and b<0):
                continue
            reduced.append((a,b,c))
    assert reduced==[(1,1,6),(2,-1,3),(2,1,3)]
    derivatives=cm_derivatives(121)
    assert derivatives[3]==ZERO and all(derivatives[n]!=ZERO for n in range(1,122,2) if n!=3)
    assert all(c.denominator==1 for x in derivatives.values() for c in x)
    delta=scale(add(scale(powq(A23,3),4),scale(powq(B23,2),27)),-16)
    nd=norm(delta)
    expected_nd=-2**72*3**36*23**3
    assert nd==expected_nd
    j=mul(scale(powq(A23,3),6912),inverse(add(scale(powq(A23,3),4),scale(powq(B23,2),27))))
    assert j==tuple(map(F,(-616750,-1084125,-820750)))
    hilbert=add(add(powq(j,3),scale(powq(j,2),3491750)),add(scale(j,-5151296875),scale(ONE,12771880859375)))
    assert hilbert==ZERO
    tau5=scale(A23,-48)
    assert tau5==derivatives[5]
    assert norm(tau5)==2**24*3**12*5**3*11*17*23
    print('CUBIC FIELD: alpha^3=alpha+1, discriminant -23, integral basis (1,alpha,alpha^2).')
    print('Reduced positive forms of discriminant -23:',reduced,'; class number 3.')
    print('All odd derivatives through 121 are integral; only tau3 vanishes.')
    print('j=(-616750,-1084125,-820750); exact substitution in Hilbert class polynomial is zero.')
    print('N Delta = -2^72*3^36*23^3 =',int(nd))
    print('tau5 = -48 A =',tuple(int(c) for c in tau5))
    print('N tau5 = 2^24*3^12*5^3*11*17*23 =',int(norm(tau5)))
    # Remove the apparent bad prime 3 by a concrete change of model.
    r=(F(1),F(1),F(1))
    a2=r
    a4=scale(add(mul(r,r),scale(A23,F(1,27))),F(1,3))
    a6=scale(add(add(powq(r,3),scale(mul(A23,r),F(1,9))),scale(B23,F(1,27))),F(1,27))
    assert all(c.denominator==1 for coeff in (a2,a4,a6) for c in coeff)
    cubic_disc=add(add(mul(powq(a2,2),powq(a4,2)),scale(powq(a4,3),-4)),
                   add(add(scale(mul(powq(a2,3),a6),-4),scale(powq(a6,2),-27)),
                       scale(mul(mul(a2,a4),a6),18)))
    new_delta=scale(cubic_disc,16)
    assert new_delta==scale(delta,F(1,3**12))
    assert norm(new_delta)==-2**72*23**3
    print('Integral model at 3: x=9X+3(1+alpha+alpha^2), y=27Y.')
    print('Y^2=X^3+a2 X^2+a4 X+a6; a2,a4,a6=',*[tuple(int(c) for c in coeff) for coeff in (a2,a4,a6)])
    print('New discriminant=Delta/3^12; norm=-2^72*23^3, so good reduction outside 2,23.')
    roots=mp.polyroots([1,0,-1,-1],maxsteps=100)
    vals=[sum(mp.mpf(c.numerator)/c.denominator*r**i for i,c in enumerate(tau5)) for r in roots]
    print('alpha embeddings:',*[mp.nstr(z,18) for z in roots])
    print('tau5 embeddings:',*[mp.nstr(z,18) for z in vals])

    print('\nLOCAL VALUATIONS: 60 nonzero odd derivatives 1<=n<=121')
    records=[]
    for p,wanted in zip([5,7,11,17,19,37],[50,56,59,60,60,60]):
        count=0
        maxima=0
        for n,x in derivatives.items():
            if x==ZERO:
                continue
            local=local_valuations(x,p)
            bound=n*p//(p*p-1)
            assert len(local)==2 and sorted(f for f,v,r in local)==[1,2]
            actual=min(v for f,v,r in local)
            assert actual>=bound,(p,n,local,bound)
            count+=actual==bound
            maxima=max(maxima,actual-bound)
            for f,v,r in local:
                records.append((p,n,f,r if r is not None else '',v,bound,v-bound))
        print('p=',p,'minimum equals bound in',count,'of 60; largest minimum excess=',maxima)
        assert count==wanted
    local97=local_valuations(derivatives[97],11)
    print('p=11, n=97: (residue degree,valuation,root modulo 11)=',local97)
    assert local97==[(1,8,6),(2,9,None)]
    assert vp(norm(derivatives[97]),11)==26
    print('Ordered local certificate: degree 1 has valuation 8, degree 2 has valuation 9; norm valuation 26.')
    lifted11,mod11=hensel_root(11,6,9)
    tau97=derivatives[97]
    remainder11=sum(int(c)*pow(lifted11,i,mod11) for i,c in enumerate(tau97))%mod11
    assert f_poly(lifted11)%mod11==0 and remainder11%11**8==0 and remainder11%11**9!=0
    unit11=(remainder11//11**8)%11
    certificate11={'polynomial':'X^3-X-1','p':11,'root_mod_p':6,'lift_modulus':str(mod11),
      'root_mod_p9':str(lifted11),'tau97_coefficients':[str(int(c)) for c in tau97],
      'tau97_remainder_mod_p9':str(remainder11),'unit_after_division_by_p8':unit11,
      'norm_valuation':26,'local_valuations_by_residue_degree':{'1':8,'2':9}}
    (HERE/'a3_ordered_valuation_11.json').write_text(json.dumps(certificate11,indent=2)+'\n')
    print('Hensel certificate at 11: root modulo 11^9 =',lifted11,'; tau97(root)/11^8 =',unit11,'modulo 11.')

    for p in [13,29,31]:
        entries=[(n,f,v,r) for n,x in derivatives.items() if x!=ZERO for f,v,r in local_valuations(x,p)]
        m=max(v for n,f,v,r in entries)
        print('split p=',p,'maximum exponent=',m,'nonzero examples=',[(n,v) for n,f,v,r in entries if v][:12])
        assert m<=1
        for n,f,v,r in entries:
            records.append((p,n,f,r if r is not None else '',v,'',''))
    with (HERE/'a3_local_valuations.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['p','n','residue_degree','root_mod_p','valuation','inert_bound','excess'])
        w.writerows(records)

    print('\nRATIONAL INTERVAL CERTIFICATES')
    # Simplify the paper's y_c and discriminant terms before interval evaluation.
    E=iv.add(iv.add(iv.scale(iv.log_int(2),F(10,3)),iv.scale(iv.log_int(3),2)),
             iv.add(iv.scale(iv.log_interval(iv.pi_interval()),-2),iv.scale(iv.log_int(23),F(7,6))))
    print_interval('E=',E)
    assert iv.proves_rounding(E,'5.8763')
    gamma_sum=iv.point(0)
    for a in range(1,23):
        gamma_sum=iv.add(gamma_sum,iv.scale(iv.log_gamma(F(a,23)),chi23(a)))
    # L(0,chi23)=3. Functional equation and Lerch give c1=log(2pi)-1-G/3.
    c1=iv.sub(iv.sub(iv.log_2pi(),iv.point(1)),iv.scale(gamma_sum,F(1,3)))
    assert iv.proves_rounding(c1,'-1.99934')
    print_interval('c1=Lprime/L(1,chi23)-gamma-1=',c1)
    # This Euler-constant-free identity is enough to certify the printed c1.
    print('All interval endpoints computed as exact Fractions; display is outward rounded.')
    expected={
        25:['173.82','33.79','146.91','-6.87'],
        49:['377.43','95.15','287.94','-5.65'],
        73:['593.18','167.36','428.97','-3.15'],
        97:['816.91','248.34','570.00','-1.43'],
        121:['1046.62','339.48','711.04','-3.90'],
    }
    json_rows=[]
    for n,printed in expected.items():
        nt=abs(norm(derivatives[n]))
        assert nt.denominator==1
        size=iv.sub(iv.scale(iv.log_int(nt.numerator),F(2,3)),iv.log_int(factorial(n)))
        ramp=iv.point(0)
        for p,c in ramp_coefficients(n,chi23).items():
            ramp=iv.add(ramp,iv.scale(iv.log_int(p),c))
        linear=iv.scale(E,n)
        residual=iv.sub(iv.sub(size,ramp),linear)
        row=[]
        print('n=',n)
        for label,v,s in zip(['S','ramp','nE','residual'],[size,ramp,linear,residual],printed):
            assert iv.proves_rounding(v,s),(n,label,s)
            assert v[1]-v[0]<F(1,10**35)
            print_interval('  '+label+'=',v)
            row.append(iv.decimal_interval(v,40))
        json_rows.append({'n':n,'S_interval':row[0],'ramp_interval':row[1],'nE_interval':row[2],'residual_interval':row[3]})
    (HERE/'a3_certified_intervals.json').write_text(json.dumps({'E':iv.decimal_interval(E,40),'c1':iv.decimal_interval(c1,40),'rows':json_rows},indent=2)+'\n')
    print('All 20 printed table entries certified, plus E and c1; internal rational interval widths below 10^-35.')
    print('The JSON retains 40 outward-rounded decimal places; stdout displays 30 decimal places.')
    print('All arithmetic assertions and finite-prime counts verified; ordered p=11,n=97 valuations corrected to (8,9).')
    print('\nCHECKS PASSED')


if __name__=='__main__':
    run()
