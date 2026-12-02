#!/usr/bin/env python3
"""Fresh round-5 checks of constants, Fourier weights and elementary examples.

Requires python-flint==0.9.0. Run from this directory:
  python appendix_extra_checks.py > appendix_extra_checks.output.txt
The JSON output retains Arb enclosures, exact fractions and assertion scope.
"""
from fractions import Fraction
from math import factorial
from pathlib import Path
import hashlib
import json
import sys
from flint import arb, acb, ctx

ctx.prec = 512
HERE = Path(__file__).resolve().parent
sys.set_int_max_str_digits(0)

def ball(q):
    q = Fraction(q)
    return arb(q.numerator) / q.denominator

def real_cubic_root():
    a,b=Fraction(1),Fraction(2)
    for _ in range(600):
        m=(a+b)/2
        if m*m*m-m-1 < 0: a=m
        else: b=m
    assert a*a*a-a-1 < 0 < b*b*b-b-1
    return ball((a+b)/2) + arb(0,ball((b-a)/2))

def log_eta(a,b,N=60):
    y=arb(23).sqrt()/(2*a)
    tau=acb(-arb(b)/(2*a),y)
    q=(acb(0,2*arb.pi())*tau).exp()
    r=(-2*arb.pi()*y).exp()
    s=-arb.pi()*y/12
    power=q
    for _ in range(N):
        s+=(1-power).log().real
        power*=q
    error=r**(N+1)/((1-r)*(1-r**(N+1)))
    return s+arb(0,error),y,error

def chi23(a):
    r=pow(a,11,23)
    return -1 if r==22 else r

pi=arb.pi()
gamma=arb.const_euler()
eta=[log_eta(a,b) for a,b in [(1,1),(2,1),(2,-1)]]
K=[y.log()/2+2*le for le,y,_ in eta]
ld_eta=gamma-arb(2).log()-arb(23).log()/2-2*sum(K)/3
G=sum(chi23(a)*ball(Fraction(a,23)).lgamma() for a in range(1,23))
ld_gamma=gamma+(2*pi).log()-G/3
assert ld_eta.overlaps(ld_gamma)
printed_lo=arb('-0.42212094803844732551171339319208739103965402664089')
printed_hi=arb('-0.42212094803844732551171339319208739103965402664088')
assert printed_lo < ld_eta < printed_hi
assert printed_lo < ld_gamma < printed_hi
E=ball(Fraction(10,3))*arb(2).log()+2*arb(3).log()-2*pi.log()+ball(Fraction(7,6))*arb(23).log()
c1=ld_gamma-gamma-1
ld4=gamma+2*arb(2).log()+3*pi.log()-4*ball(Fraction(1,4)).lgamma()
R=ball(Fraction(1,4)).gamma()**2/(4*pi.sqrt())
assert (-2*R.log()).overlaps(ld4-gamma+2*(2/pi).log())

alpha=real_cubic_root()
imag=(3*alpha**2-4).sqrt()/2
roots=[acb(alpha),acb(-alpha/2,imag),acb(-alpha/2,-imag)]
def evaluate(coefficients,z):
    return sum(acb(int(v))*z**i for i,v in enumerate(coefficients))
A=[-1321920,-2315520,-1747440]
B=[1387435392,2434707072,1837866240]
disc=[-16*(4*evaluate(A,z)**3+27*evaluate(B,z)**2) for z in roots]
period_logs=[(2*pi).log()+2*eta[k][0]-abs(disc[k]).log()/12 for k in range(3)]
principal_E=gamma-ld_gamma-2*(period_logs[0]-arb(2).log())
eta_substitution_error=2*(sum(K)/3-K[0])
assert arb('8.5577') < principal_E < arb('8.5579')
tau5_norm=2**24*3**12*5**3*11*17*23
assert tau5_norm==4793518503493632000
S5=ball(Fraction(2,3))*arb(tau5_norm).log()-arb(120).log()

# Fourier analysis from the independently rerun exact A.4 derivatives.
source=HERE/'a3a4/a4_chain.json'
data=json.loads(source.read_text())
omega=acb(-ball(Fraction(1,2)),arb(3).sqrt()/2)
lambdas={}
for n,coeffs in data['tau'].items():
    values=[evaluate(coeffs,z) for z in roots]
    lambdas[int(n)]=[]
    for k in range(3):
        value=sum(values[r]*omega**(-k*r) for r in range(3))/2
        assert value.imag.contains(0)
        lambdas[int(n)].append(value.real)
mu=[sum(lambdas[n][k]**2/factorial(n) for n in [25,27]) for k in range(3)]
assert all(x>0 for x in mu)
weights=[[sum(lambdas[25+2*j+2*i][k]**2/factorial(25+2*j) for j in range(3))/6
          for k in range(3)] for i in range(3)]
assert all(x>0 for row in weights for x in row)
probabilities=[[x/sum(row) for x in row] for row in weights]
logs=[(x/mu[0]).log() for x in mu]
def excess_change(t):
    t=arb(t)
    return 3*sum(sum(p*(t*l).exp() for p,l in zip(row,logs)).log()
                 for row in probabilities)-3*t*sum(logs)

first_derivative=3*sum(sum(p*l for p,l in zip(row,logs)) for row in probabilities)-3*sum(logs)
assert first_derivative > 0
second_difference=excess_change(2)-2*excess_change(1)
assert arb('2.74e-44') < second_difference < arb('2.75e-44')
maximum=next(x for x in mu if all(x>=y or x.overlaps(y) for y in mu))
slope=3*sum((maximum/x).log() for x in mu)
gain=3*sum(x.log() for x in mu)
late=excess_change(10**21)
later=excess_change(2*10**21)
assert late < arb('0.05') < later
# Positive initial derivative and strict convexity prove monotonicity for t >= 0.
# The endpoint enclosures therefore bracket the first increase by 0.05.

# A small exact class-sum example at derivative order 1.
u=[Fraction(1),Fraction(0),Fraction(0)]
M=[[Fraction(1,2) for _ in range(3)] for _ in range(3)]
def apply(v): return [sum(M[i][j]*v[j] for j in range(3)) for i in range(3)]
v=apply(u);w=apply(v)
norm=lambda x:sum(t*t for t in x)/2
assert v==[Fraction(1,2)]*3 and w==[Fraction(3,4)]*3
assert norm(u)==Fraction(1,2) and norm(v)==Fraction(3,8) and norm(w)==Fraction(27,32)

# Independently check the exact denominator criterion through size 100.
H=Fraction(1)
denominators=[]
def is_prime(n): return n>=2 and all(n%d for d in range(2,int(n**0.5)+1))
for s in range(1,101):
    i=s-1
    H*=Fraction((factorial(4*i+2)*factorial(4*i+3))**2,factorial(4*i+5))
    expected=4*s+1 if is_prime(4*s+1) else 1
    assert H.denominator==expected
    denominators.append(H.denominator)

inert_increment=sum(e*arb(p).log() for p,e in [(5,36),(7,33),(11,18),(17,9),(19,9)])
out={
    'status':'PASS','arb_precision_bits':ctx.prec,
    'eta_factors_per_class':60,
    'log_derivative_23_eta_enclosure':str(ld_eta),
    'log_derivative_23_gamma_enclosure':str(ld_gamma),
    'eta_and_gamma_independently_inside_printed_interval':True,
    'eta_log_tail_bounds':[str(x[2]) for x in eta],
    'class_K_enclosures':[str(k) for k in K],
    'principal_only_log_derivative_shift':str(eta_substitution_error),
    'principal_only_slope':str(principal_E),
    'E':str(E),'c1':str(c1),'log_derivative_4':str(ld4),
    'tau5_norm':str(tau5_norm),'S5':str(S5),
    'spectral_source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
    'relative_log_eigenvalues':[str(x) for x in logs],
    'hadamard_excess_first_derivative_at_zero':str(first_derivative),
    'hadamard_excess_second_difference':str(second_difference),
    'hadamard_excess_asymptotic_slope':str(slope),
    'hadamard_excess_change_10_power_21':str(late),
    'hadamard_excess_change_2_times_10_power_21':str(later),
    'hadamard_absolute_change_below_005_through_10_power_21':True,
    'hadamard_increasing_for_nonnegative_time':True,
    'log_determinant_gain_per_lift':str(gain),
    'displayed_inert_primes_log_gain_per_lift':str(inert_increment),
    'small_class_sum_squared_norms':[str(norm(x)) for x in [u,v,w]],
    'small_class_sum_matrix_rank':1,
    'denominator_criterion_checked_sizes':[1,100],
    'denominators':denominators,
}
(HERE/'appendix_extra_checks.output.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
