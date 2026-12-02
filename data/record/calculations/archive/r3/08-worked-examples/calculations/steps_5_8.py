#!/usr/bin/env python3
"""Small computations exposing the mechanisms of Steps 5,6,7,8.

Run: python3 calculations/steps_5_8.py
The theta calculation is an exact valuation ledger conditional on the pinned
normal-form lemmas; it does not numerically construct a CM theta function.
"""
from fractions import Fraction as F
from math import comb, factorial, prod
import sympy as sp
import mpmath as mp
from arithmetic_core import bareiss, factorial_valuation, lemniscate_derivatives, ramp_coefficients, chi4
import rational_intervals as iv

mp.mp.dps=60


def run():
    print('STEP 5: Chebyshev at n=10')
    A=comb(20,10)
    D=prod([11,13,17,19])
    assert A==184756 and D==46189 and A==4*D and A<=4**10
    print('product(11,13,17,19)=',D,'binomial(20,10)=',A,'cofactor=',A//D,'4^10=',4**10)
    print('logD <= log binomial <= 10log4:',*[mp.nstr(mp.log(v),18) for v in (D,A,4**10)])

    print('\nSTEP 6: a local partner in Q(sqrt(-7),zeta8), p=3')
    # alpha=sqrt(-7)*zeta8. Store the scalar coefficient and zeta exponent;
    # for odd n, alpha^n=(-7)^((n-1)/2)*sqrt(-7)*zeta8^n.
    for h in (1,2,3):
        n=3**h
        coefficient=(-7)**((n-1)//2)
        frobenius=(-1)**h
        assert (coefficient-frobenius)%3==0
        partner=(-n)%8 if h%2 else n%8
        print('h=',h,'power=',n,'zeta exponent=',n%8,'Frobenius coefficient=',frobenius,
              'difference/3 coefficient=',(coefficient-frobenius)//3,'partner=',partner)
    print('At h=1: alpha^3-F_3(alpha)=-6sqrt(-7)zeta8^3=3*(-2sqrt(-7)zeta8^3).')

    print('\nSTEP 6: theta derivative at p+1 from the normal form')
    d=9239
    p=19
    assert sp.isprime(d) and sp.isprime(p) and d%18480==9239
    assert pow((-d)%p,(p-1)//2,p)==p-1
    n=p+1
    rho=F(1,p*p-1)
    cval=n*rho-1
    rescaled_coefficient_value=cval  # integral W_n cannot cancel c*unit, which has negative valuation
    coefficient_value=rescaled_coefficient_value-n*rho
    factorial_value=factorial_valuation(n,p)
    derivative_value=coefficient_value+factorial_value
    ellip_bound=n*p//(p*p-1)
    assert cval==F(-17,18) and coefficient_value==-1 and factorial_value==1
    assert derivative_value==0 and ellip_bound==1
    print('d=',d,'p=',p,'(-d/p)=-1; n=',n)
    print('rho=',rho,'v(c)=',cval,'v([z^20]theta)=',coefficient_value,
          'v(20!)=',factorial_value,'v(theta^(20)(0))=',derivative_value)
    print('The elliptic rate would give floor(20*19/(19^2-1))=',ellip_bound)
    print('Input facts: W integral, W(0)=1; Xi has no degree<20; its degree20 coefficient is a unit.')

    print('\nSTEP 6: choosing the cheaper end of one coupling')
    a=1900
    U=[[19,0,0],[-2,1,0],[-3,0,1]]
    ell=[1,2,3]
    assert bareiss(U)==19
    assert [sum(row[j]*ell[j] for j in range(3)) for row in U]==[19,0,0]
    print('Rows (19,0,0),(-2,1,0),(-3,0,1) satisfy x+2y+3z=0 mod19; determinant19.')
    for weight in (30,120):
        direct=F(a,p)
        cheaper=min(direct,weight)
        gain=direct-cheaper
        assert gain==max(F(0),direct-weight)
        print('a=',a,'p=',p,'partner weight=',weight,'direct cost=',direct,
              'partner cost=',weight,'remaining ramp=',gain)

    print('\nSTEP 7: Gaussian factorial, numerator and denominator')
    # A5=-12, so the Taylor monomial is -(1/10)z^5.
    coefficient=F(-12,factorial(5))
    norm_sq=coefficient**2*factorial(5)
    assert norm_sq==F(6,5)
    print('coefficient=',coefficient,'monomial squared norm=5!=120; total squared norm=',norm_sq)
    print('v3(144/120)=2*1-1=1; v5(144/120)=2*0-1=-1.')
    print('\nSTEP 7: three Schur rows (4,2,1), M/Omega=3, L=10')
    rows=(4,2,1)
    polynomial_factor=prod(factorial(l)*3**l for l in rows)
    loss=F(sum(rows),10)
    assert polynomial_factor==104976 and loss==F(7,10)
    exponent=(mp.log(polynomial_factor)+mp.mpf(loss.numerator)/loss.denominator)/2
    print('squared growth factor=',polynomial_factor,'*exp(',loss,')')
    print('norm exponent=',mp.nstr(exponent,20),'squared exponent=',mp.nstr(2*exponent,20))
    print('These are the row-charge factors in the general estimate, before its other prefactors.')

    print('\nSTEP 8: two algebraic vectors and determinant Cauchy-Schwarz')
    s=sp.sqrt(2)
    b=sp.sqrt(s-1)
    # v1=(sqrt(1+sqrt2),0), v2=(1,1).
    sigma_gram=sp.Matrix([[1-s,sp.I*b],[sp.I*b,2]])
    actual_gram=sp.Matrix([[s-1,-sp.I*b],[sp.I*b,2]])
    scalar=sp.simplify(sigma_gram.det())
    actual=sp.simplify(actual_gram.det())
    assert scalar==1-s and actual==s-1
    assert sp.simplify(scalar**2-actual**2)==0
    assert sp.simplify(prod(actual_gram.diagonal())-actual)==s-1
    print('sigma(H)=',scalar,'H_sigma=H_sigma^c=',actual)
    print('|sigma(H)|^2=',sp.expand(scalar**2),'H_sigma*H_sigma^c=',sp.expand(actual**2))
    print('Hadamard upper bound at sigma=',2*(s-1),'greater than H_sigma=',actual)

    print('\nAPPENDIX A.1: interval-certified counterexamples to the literal range')
    deriv=lemniscate_derivatives(1645)
    geom_unit=iv.sub(iv.log_int(2),iv.log_interval(iv.pi_interval()))
    for n in (101,201,501,1645):
        size=iv.sub(iv.scale(iv.log_int(abs(deriv[n])),2),iv.log_int(factorial(n)))
        ramp=iv.point(0)
        for q,c in ramp_coefficients(n,chi4).items():
            ramp=iv.add(ramp,iv.scale(iv.log_int(q),c))
        delta=iv.sub(iv.sub(size,ramp),iv.scale(geom_unit,2*n))
        # Avoid any numerical square root in the proof of violation.
        assert delta[0]>0 and delta[0]**2>F(17,100)**2*n
        print('n=',n,'delta=',iv.decimal_interval(delta,25),'lower endpoint^2 > (17/100)^2*n: True')
    print('\nCHECKS PASSED')


if __name__=='__main__':
    run()
