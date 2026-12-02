#!/usr/bin/env python3
"""Recheck Appendix A.3 and the period constants, using exact cubic arithmetic.

Run: python3 cm_period_checks.py
Requires python-flint for certified transcendental enclosures.
The cubic recurrence and all finite valuations use Python Fractions/integers.
"""
from fractions import Fraction as F
from math import factorial
import json
import flint
from flint import arb, acb, acb_series, dirichlet_char, ctx

ZERO = (F(0), F(0), F(0))
ONE = (F(1), F(0), F(0))
ALPHA = (F(0), F(1), F(0))


def add(x, y):
    return tuple(a+b for a,b in zip(x,y))


def scale(x, a):
    return tuple(a*b for b in x)


def mul(x, y):
    c = [F(0)]*5
    for i in range(3):
        for j in range(3):
            c[i+j] += x[i]*y[j]
    # alpha^3=alpha+1 and alpha^4=alpha^2+alpha.
    return c[0]+c[3], c[1]+c[3]+c[4], c[2]+c[4]


def power(x, n):
    r = ONE
    for _ in range(n):
        r = mul(r, x)
    return r


def norm(x):
    a,b,c=x
    matrix = [[a,c,b], [b,a+c,b+c], [c,b,a+c]]
    a,b,c = matrix[0]; d,e,f=matrix[1]; g,h,i=matrix[2]
    return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)


def integral(x):
    assert all(a.denominator == 1 for a in x), x
    return tuple(int(a) for a in x)


def vp(a,p):
    if a == 0:
        return float('inf')
    a = abs(a); v=0
    while a % p == 0:
        a //= p; v+=1
    return v


def hensel_root(p, digits):
    roots = [a for a in range(p) if (a*a*a-a-1)%p == 0]
    assert len(roots) == 1
    a, mod = roots[0], p
    inv = pow(3*a*a-1,-1,p)
    for _ in range(1,digits):
        a += mod*((-(a*a*a-a-1)//mod)*inv %p)
        mod *= p
    assert (a*a*a-a-1)%mod == 0
    return a,mod


def primes_upto(n):
    return [p for p in range(2,n+1) if all(p%j for j in range(2,int(p**0.5)+1))]


def chi23(n):
    n%=23
    if n==0:return 0
    return 1 if pow(n,11,23)==1 else -1


def astr(x):
    return str(x)


def main():
    ctx.prec=256
    A=tuple(map(F,(-1321920,-2315520,-1747440)))
    B=tuple(map(F,(1387435392,2434707072,1837866240)))
    delta=scale(add(scale(power(A,3),4),scale(power(B,2),27)),-16)
    assert norm(delta)==-2**72*3**36*23**3
    j=tuple(map(F,(-616750,-1084125,-820750)))
    classpoly=add(add(add(power(j,3),scale(power(j,2),3491750)),scale(j,-5151296875)),scale(ONE,12771880859375))
    assert classpoly == ZERO
    assert mul(j,add(scale(power(A,3),4),scale(power(B,2),27))) == scale(power(A,3),6912)
    shift=(F(3),F(3),F(3))
    a2=scale(shift,F(1,3))
    a4=add(scale(power(shift,2),F(1,27)),scale(A,F(1,81)))
    a6=scale(add(add(power(shift,3),mul(A,shift)),B),F(1,729))
    integral(a2);integral(a4);integral(a6)
    assert norm(scale(delta,F(1,3**12)))==-2**72*23**3

    # wp=z^-2+sum c_k*z^(2k), c_1=-A/5, c_2=-B/7.
    c={1:scale(A,F(-1,5)),2:scale(B,F(-1,7))}
    for k in range(3,60):
        conv=ZERO
        for i in range(1,k-1):
            conv=add(conv,mul(c[i],c[k-1-i]))
        c[k]=scale(conv,F(6,(2*k)*(2*k-1)-12))
    # t/z=(1+sum c_k*y^(k+1))/(1-sum k*c_k*y^(k+1)), y=z^2.
    numerator={0:ONE,**{k+1:v for k,v in c.items()}}
    denominator={k+1:scale(v,-k) for k,v in c.items()}
    ratio={0:ONE}
    for j0 in range(1,61):
        value=numerator.get(j0,ZERO)
        for h,d_h in denominator.items():
            if h<=j0:
                value=add(value,scale(mul(d_h,ratio[j0-h]),-1))
        ratio[j0]=value
    taus={2*k+1:integral(scale(value,factorial(2*k+1))) for k,value in ratio.items()}
    assert taus[3]==(0,0,0)
    nonzero={n:t for n,t in taus.items() if any(t)}
    assert len(nonzero)==60
    norms={n:int(norm(tuple(map(F,t)))) for n,t in nonzero.items()}
    assert taus[5] == integral(scale(A,-48))
    assert norms[5]==2**24*3**12*5**3*11*17*23

    inert=[5,7,11,17,19,37]
    ideal_vals={}; counts=[]
    for p in inert:
        digits=max(vp(N,p) for N in norms.values())+1
        root,mod=hensel_root(p,digits)
        vals={}
        for n,t in nonzero.items():
            value=(t[0]+t[1]*root+t[2]*root*root)%mod
            v1=vp(value,p)
            assert v1<digits
            vN=vp(norms[n],p)
            assert (vN-v1)%2==0
            v2=(vN-v1)//2
            bound=n*p//(p*p-1)
            assert v1>=bound and v2>=bound
            vals[n]=(v1,v2,bound)
        count=sum(min(v1,v2)==b for v1,v2,b in vals.values())
        counts.append(count); ideal_vals[p]=vals
    assert counts == [50,56,59,60,60,60]
    assert ideal_vals[11][97]==(8,9,8)
    assert all(a % 11**8 == 0 for a in taus[97])
    p11_reduced=[a//11**8 % 11 for a in taus[97]]
    assert p11_reduced == [1,3,6]
    assert (p11_reduced[0]+6*p11_reduced[1]+36*p11_reduced[2])%11 == 4
    split_checks={}
    for p in [13,29,31]:
        assert not any((a*a*a-a-1)%p==0 for a in range(p))
        vals=[min(vp(a,p) for a in t) for t in nonzero.values()]
        assert max(vals)<=1
        split_checks[p]={"cubic_irreducible_mod_p":True,"max_valuation":max(vals)}

    chi=dirichlet_char(23,22)
    assert all(chi(a)==chi23(a) for a in range(23))
    L=acb_series([1,1],prec=2).dirichlet_l(chi)
    ell=(L[1]/L[0]).real
    gamma_sum=sum(chi23(a)*(arb(a)/23).lgamma() for a in range(1,23))
    gamma_period=arb.pi()*(gamma_sum/3).exp()
    direct_period=2*arb.pi()**2*(arb.const_euler()-ell).exp()
    assert (gamma_period-direct_period).contains(0)
    assert abs(gamma_period-direct_period)<arb('1e-70')
    eta_sum=arb(0)
    for a,b in [(1,1),(2,1),(2,-1)]:
        y=arb(23).sqrt()/(2*a)
        tau=acb(-arb(b)/(2*a),y)
        eta=tau.modular_eta()
        eta_sum+=(y.sqrt()*abs(eta)**2).log()
    ell_eta=arb.const_euler()-arb(2).log()-arb(23).log()/2-2*eta_sum/3
    assert (ell-ell_eta).contains(0)
    assert abs(ell-ell_eta)<arb('1e-70')
    E=arb(10)/3*arb(2).log()+2*arb(3).log()-2*arb.pi().log()+arb(7)/6*arb(23).log()
    table=[]
    expected={25:['173.82','33.79','146.91','-6.87'],49:['377.43','95.15','287.94','-5.65'],
              73:['593.18','167.36','428.97','-3.15'],97:['816.91','248.34','570.00','-1.43'],
              121:['1046.62','339.48','711.04','-3.90']}
    for n in expected:
        S=2*arb(abs(norms[n])).log()/3-arb(factorial(n)).log()
        ramp=arb(0)
        for p in primes_upto(n):
            k=p
            while k<n:
                ramp+=arb(p).log()*(1-chi23(k))*(arb(n)/k-1)
                k*=p
        vals=[S,ramp,n*E,S-ramp-n*E]
        for value,rounded in zip(vals,expected[n]):
            assert value>arb(rounded)-arb('0.005') and value<arb(rounded)+arb('0.005')
        table.append({"n":n,"S":astr(S),"ramp":astr(ramp),"nE":astr(n*E),
                      "residual":astr(vals[-1]),"printed_rounding_confirmed":True})
    print(json.dumps({"flint_version":flint.__version__,"precision_bits":256,
          "cubic_class_polynomial_and_j_checked":True,"delta_coefficients":list(map(str,delta)),
          "norm_delta":str(norm(delta)),"minimal_at_three_coefficients":{"a2":list(map(str,a2)),
          "a4":list(map(str,a4)),"a6":list(map(str,a6))},
          "nonzero_derivatives_through_121":len(nonzero),"tau5_coefficients":taus[5],
          "norm_tau5":str(norms[5]),"inert_primes":inert,"attainment_counts":counts,
          "all_360_ideal_valuation_pairs":ideal_vals,
          "p11_n97_certificate":{"linear_root":6,"factorisation_mod_11":"(X-6)(X^2+6X+2)",
          "tau97_div_11power8_mod_11":p11_reduced,"evaluation_at_root_mod_11":4,
          "norm_valuation":vp(norms[97],11),"norm_quotient_mod_11":(norms[97]//11**26)%11,
          "degree_one_valuation":8,"degree_two_valuation":9},
          "split_prime_checks":split_checks,
          "Lprime_over_L_at_one":astr(ell),"Lprime_over_L_from_eta":astr(ell_eta),
          "eta_minus_L":astr(ell_eta-ell),"omega_CS_squared_gamma":astr(gamma_period),
          "omega_CS_squared_L":astr(direct_period),"period_difference":astr(gamma_period-direct_period),
          "formal_area_constant":astr(direct_period/arb(23).sqrt()),"E":astr(E),
          "A3_table":table,"all_checks_passed":True},indent=2))


if __name__=='__main__':
    main()
