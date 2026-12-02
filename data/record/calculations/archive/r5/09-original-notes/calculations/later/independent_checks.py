#!/usr/bin/env python3
"""Independent finite checks for Steps 9--15.

Command from packet root:
 python3 audit/later/calculations/independent_checks.py

Fractions, integer identities, and assertions are exact. Decimal evaluations use
mpmath at 80 digits and are explicitly diagnostics, not certified intervals.
This script does not instantiate admissible global data or compile Lean.
"""
from fractions import Fraction as F
from math import gcd, factorial
from itertools import permutations
import json
import mpmath as mp
import sympy as sp

mp.mp.dps = 80
out = {"scope": __doc__.strip(), "precision_digits": 80}

def dec(x):
    if isinstance(x, F): return mp.mpf(x.numerator)/x.denominator
    return mp.mpf(x)

def chi(n,d):
    if n%d == 0: return 0
    return 1 if pow(n%d,(d-1)//2,d)==1 else -1

def logs(coeff):
    return sum(dec(c)*mp.log(p) for p,c in coeff.items())

def prime_power(n):
    fs=sp.factorint(n)
    return int(next(iter(fs))) if len(fs)==1 else None

def twoscale(Q,q,d,a,x,x1,A,B):
    units=[t for t in range(q) if gcd(t,q)==1]
    assert A==[t for t in units if t%Q==1]
    assert all(t%Q==Q-1 for t in B)
    direct={};identity={};term={};count=0
    for n in range(2,x1+1):
        p=prime_power(n)
        if not p: continue
        weight=1-chi(n,d)
        if not weight: continue
        assert gcd(n,q)==1
        lhs=sum(max(F(a,n)-F(a,x if (-n*t)%q in B else x1),0) for t in A)
        rhs=len(A)*max(F(a,n)-F(a,x1),0)
        if n%Q==1: rhs+=len(B)*(max(F(a,n)-F(a,x),0)-max(F(a,n)-F(a,x1),0))
        assert lhs==rhs
        direct[p]=direct.get(p,F(0))+weight*lhs
        identity[p]=identity.get(p,F(0))+weight*rhs
        if lhs: count+=1;term[n]=F(weight)*lhs/a
    assert direct==identity
    # The logarithmic centring is exact over the prime-logarithm basis.
    main_coeff={}
    def add_log_int(z,c):
        for p,v in sp.factorint(z).items(): main_coeff[int(p)]=main_coeff.get(int(p),F(0))+c*v
    add_log_int(x1,F(a*len(A)))
    add_log_int(x,F(a*len(B),int(sp.totient(Q))))
    add_log_int(x1,-F(a*len(B),int(sp.totient(Q))))
    rem=direct.copy()
    for p,c in main_coeff.items():rem[p]=rem.get(p,F(0))-c
    return {"parameters":{"Q":Q,"q":q,"d":d,"a":a,"x":x,"x1":x1,"A":A,"B":sorted(B)},
            "count":count,"direct":direct,"remainder_log_coeff":rem,"term":term,
            "c1_coefficient":-a*len(A)}

S=sum(chi(r,23)*mp.loggamma(mp.mpf(r)/23) for r in range(1,23))
L0=-F(sum(r*chi(r,23) for r in range(1,23)),23)
assert L0==3
ld=mp.euler+mp.log(2*mp.pi)-S/dec(L0)
c1=ld-mp.euler-1
assert abs(c1-mp.mpf('-1.9993366129399802'))<mp.mpf('1e-15')
out['centering_d23']={"L0":str(L0),"log_derivative":str(ld),"c1":str(c1)}

r=twoscale(8,32,7,1600,8,20,[1,9,17,25],{7,23})
expected={2:F(-13600),3:F(10880,3),5:F(-3680),7:F(4160,7),13:F(4480,13),17:F(960,17),19:F(640,19)}
assert {p:c for p,c in r['remainder_log_coeff'].items() if c}==expected
assert r['c1_coefficient']==-6400
out['true_weighted_Q8']=r
r=twoscale(3,12,23,720000,100,600,[1,7],{5})
assert r['count']==59 and r['term'][23]==F(577,6900) and r['term'][529]==F(71,317400)
direct=logs(r['direct'])/720000
main=2*(mp.log(600)+c1)+mp.log(mp.mpf(100)/600)/2
assert abs(direct-mp.mpf('7.847711623219458'))<mp.mpf('1e-14')
assert abs(main-mp.mpf('7.899306349938305'))<mp.mpf('1e-14')
r.update(direct_over_a=str(direct),main_over_a=str(main),remainder_over_a=str(direct-main))
out['true_weighted_Q3']=r
r=twoscale(48,144,23,86400000,600,1000,[1,49,97],{47})
assert r['count']==91 and r['term'][23]==F(2931,23000) and r['term'][529]==F(3181,1587000)
assert r['term'][23]+r['term'][529]==F(10271,79350)
out['true_weighted_Q48']=r

out['cutoff_differences']={
 'R7_5_minus_R7':str(2*mp.log(7)/105-mp.log(mp.mpf(15)/14)/2),
 'R10_5_minus_R10':str(2*mp.log(7)/210-mp.log(mp.mpf(21)/20)/2),
 'R10_5_minus_R11':str(2*mp.log(7)*(1/mp.mpf(11)-1/mp.mpf('10.5'))-mp.log(mp.mpf('10.5')/11)/2)}
assert mp.mpf(out['cutoff_differences']['R7_5_minus_R7'])>0
assert mp.mpf(out['cutoff_differences']['R10_5_minus_R10'])<0
phi=int(sp.totient(18480));C=64*phi+3
assert (phi,C,2*C+12,2*C+26)==(3840,245763,491538,491552)
out['scale_coefficients']={"phi":phi,"integer":C,"original_floor":2*C+12,"formal_floor":2*C+26,"adapted_ceiling":str(F(C)+F(1,phi)),"original_exponent_power_two":4800-4*60000,"formal_exponent_power_two":-4800*25,"final_power":str(-F(1,2)+F(7,200))}
assert F(1)+F(63)/F(63,64)==65
out['sharper_constants']={"rank_retaining":65,"two_Db":str(F(42500,999)),"two_Db_decimal":str(dec(F(42500,999)))}

# An algebraic real-variable comparison ledger, not integer divisibility data.
Fforced=F(9,10); log_delta=F(19,20); remainder=-F(1,10); eps=F(1,1000)
assert Fforced>=1+remainder and log_delta<=1+eps
assert log_delta-Fforced==F(1,20)>eps
out['signed_cofactor_model']={"unforced":str(log_delta-Fforced),"allowance_ratio":str((log_delta-Fforced)/eps)}
assert 100*(10**12-22+5)==10**14-1700
assert 100*(10**12-15)==10**14-1500
assert -1000+399*5+200==1195
out['cancellation_models']={"full_rank_remainder_upper":str(F(2200,1000)),"n99_retained":str(F(1195,99)),"n99_dropped":str(F(2195,99)),"coarse_original":39,"coarse_formal":44}

# Weighted finite adjoints.
K=sp.Matrix([[2,1],[-1,3],[4,-2]]);mu=sp.diag(sp.Rational(1,2),sp.Rational(1,3));nu=sp.diag(sp.Rational(1,2),sp.Rational(1,4),sp.Rational(1,6))
f=sp.Matrix([3,-2]);h=sp.Matrix([1,2,-1]);theta=K*mu*f;adj=K.T*nu*h
assert theta==sp.Matrix([sp.Rational(7,3),sp.Rational(-7,2),sp.Rational(22,3)])
assert adj==sp.Matrix([sp.Rational(-1,6),sp.Rational(7,3)])
assert (theta.T*nu*h)[0]==(f.T*mu*adj)[0]==-sp.Rational(65,36)
out['weighted_exchange']={"theta":list(theta),"adjoint":list(adj),"pairing":'-65/36'}

# Weighted sphere avoidance, a concrete six-point subset.
digits=list(permutations([0,1,2]));encode=lambda v:sum(a*18**j for j,a in enumerate(v))
encoded=[encode(v) for v in digits]
assert len(set(encoded))==6
for a in range(1,6):
 for b in range(1,7-a):
  for u in encoded:
   for v in encoded:
    for w in encoded:
     if (a+b)*u==a*v+b*w:assert u==v==w
out['weighted_sphere']={"base":18,"sphere_norm":5,"labels":encoded,"weights_sum_max":6}

# Floor normalisation and actual values at N.
val=[F(13,6),-F(11,4),F(5)];floor=[v.numerator//v.denominator for v in val]
assert floor==[2,-3,5]
assert [v-k for v,k in zip(val,floor)]==[F(1,6),F(1,4),0]
normalizer=F(169,153125);u=F(5**6*7**3,13)
assert normalizer*u==455
out['floor_normalisation']={"local_floor":floor,"rational_factor":str(F(5**3,3**2*11**5)),"second_factor":str(normalizer),"scaled_scalar":str(normalizer*u),"log_squared_factor":str(2*mp.log(dec(normalizer)))}

def LL(p):
 M=2**p-1;s=4
 for _ in range(p-2):s=(s*s-2)%M
 return s==0
assert LL(127) and LL(521)
b=2**32;lam=122*mp.log(2);G0=330*mp.log(2);N0=2**122
rows=[]
for p in [127,521]:
 N=2**p-1;delta=mp.log(N)-lam;bracket=2*(16+330)*mp.log(2)-mp.log(N)
 logratio=4*(mp.log(N**3-1)-mp.log(N0**3-1))
 rows.append({"exponent":p,"delta":str(delta),"bracket":str(bracket),"log_F_ratio":str(logratio)})
upper=lam+mp.sqrt(mp.log(b))
assert abs(upper-mp.mpf('89.273596'))<mp.mpf('0.000001')
out['level_window']={"lower":str(lam),"upper":str(upper),"examples":rows,"moment_allowance":str(4*3*mp.log(b)/4)}

U=sp.Matrix([[19,0],[8,1]]);v=sp.Matrix([2,3]);assert U.det()==19 and U*v==sp.Matrix([38,19])
assert chi(19,9239)==-1 and F(241,19)-7==F(108,19)
out['local_block_19']={"determinant":19,"image":[38,19],"ramp":'108/19'}

# The refined b^-4 estimate; finite probes accompany a separate monotonicity proof.
rows=[]
for b in [4,7,10,100,1000]:
 Cb=mp.mpf('2.5')*(1+mp.log(mp.mpf(b)**4/144));deficit=mp.mpf(144)/b**4+Cb/b**8
 if b>=7: assert deficit<mp.mpf(4)/b**2
 rows.append({"b":b,"eta":str(mp.mpf(9)/b**4),"C_b":str(Cb),"deficit":str(deficit),"printed_deficit":str(mp.mpf(4)/b**2)})
out['rank_tradeoff']=rows
out['greedy_remainders']={str(n):str((mp.mpf(249)/250)**n) for n in [100,250,500,977]}
assert int(mp.ceil(250*mp.log(50)))==979
assert 4*(2*10**2*1000**2+1000)==800004000<=10**9
out['completion_cost']={"four_vectors":800004000,"allowance":10**9}

B=sp.Matrix([[1,1],[0,2]]);T1=sp.diag(2,3);Tx=sp.diag(5,7)
G1=(T1*B).T*(T1*B);Gx=(Tx*B).T*(Tx*B)
assert ((B.T*B).det(),G1.det(),Gx.det())==(4,144,4900)
assert F(int(G1.det()),int(Gx.det()))==F(36,1225)
vv=sp.Matrix([1,2]);ww=sp.Matrix([-2,1]);T=vv*vv.T;P=T/5
assert P*P==P and T*ww==sp.zeros(2,1) and T*vv==5*vv
assert sp.Matrix.hstack(vv,ww).det()==5
out['determinant_transport']={"Gram1":G1.tolist(),"Gram_xi":Gx.tolist(),"ratio":'36/1225',"lattice_projection":P.tolist(),"congruence_exponent":1,"direct_sum_length":2}

# One-sided conductor versus the full anticyclotomic conductor.
assert 3**2+2**2==13
out['one_sided_conductor']={"chosen_prime_norm":13,"conjugate_pair_norm":169,"e2_one_sided_factor":13,"e2_wrong_squared_norm_factor":169}

Q=73920;factors=sp.factorint(Q);phiQ=int(sp.totient(Q));assert F(phiQ,Q)==F(16,77)
chi4=lambda n:0 if n%2==0 else (1 if n%4==1 else -1)
e1=F(1);e2=F(1)
for p in [3,5,7,11]:e1*=1-F(chi4(p),p);e2*=1-F(chi4(p),p*p)
assert e1==F(512,385) and e2==F(19520,17787)
v1=dec(e1)*mp.pi/4;v2=dec(e2)*mp.catalan
assert mp.mpf('1.005208770349643')<v2<mp.mpf('1.005208770364285')
assert sp.isprime(110879) and 110879%73920==36959
out['induction']={"factorisation":factors,"residue":str(F(phiQ,Q)),"Euler_s1":str(e1),"Euler_s2":str(e2),"L1":str(v1),"L2":str(v2),"first_prime_in_class":110879,"base_class_factorisation":sp.factorint(36959),"inherited_interval_contains_numeric_value":True}

def encode(obj):
 if isinstance(obj,(F,sp.Basic)): return str(obj)
 raise TypeError(type(obj))
print(json.dumps(out,default=encode,indent=2,sort_keys=True))
