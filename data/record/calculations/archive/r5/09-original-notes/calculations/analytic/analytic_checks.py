#!/usr/bin/env python3
"""Reproducible checks for the original-margin audit of Steps 1--5.

Run from the returned ZIP root: python3 calculations/analytic/analytic_checks.py
Dependencies: sympy and python-flint. Integer/rational assertions are exact;
Arb balls at 192 bits evaluate finite sums and logarithms. They do not bound
the infinite tail defining c_d and do not constitute a zero search.
"""
from fractions import Fraction as F
from math import comb, gcd, prod
from pathlib import Path
import json
from sympy import factorint, isprime, jacobi_symbol, Matrix, Rational, sqrt, I, simplify, symbols
from flint import arb, ctx

ctx.prec = 192
Q, d = 18480, 9239
assert Q == 2**4 * 3 * 5 * 7 * 11 and d == Q//2-1 and isprime(d)
assert gcd(Q,d) == 1 and d % 8 == 7
assert 8*2*4*6*10 == 3840

def ball(q):
    q=F(q)
    return arb(q.numerator)/q.denominator

def chi(n):
    if n % d == 0: return 0
    v=pow(n,(d-1)//2,d)
    assert v in (1,d-1)
    return 1 if v == 1 else -1

progression=[]
for k in range(1,15):
    n=k*Q+1
    factors={int(p):int(e) for p,e in factorint(n).items()}
    progression.append({'k':k,'n':n,'factorisation':factors,'chi_d':chi(n),
                        'von_Mangoldt_nonzero':len(factors)==1})
assert all(not r['von_Mangoldt_nonzero'] or r['chi_d']==1 for r in progression[:-1])
assert progression[-1]['n']==258721 and progression[-1]['chi_d']==-1 and isprime(258721)
assert [r['n'] for r in progression[:7] if isprime(r['n'])]==[18481,55441,92401,110881,129361]
assert all(not isprime(r['n']) for r in progression[7:13])

p=21121
assert isprime(p) and chi(p)==-1
assert [pow(p,h,Q) for h in (1,2,3)]==[2641,7921,1]
assert p%d==2643 and pow(p,4619,d)==9238
assert p**3==9422007154561 and 2*p**3==18844014309122
assert [h for h in range(1,13) if pow(p,h,Q)==1 and chi(p**h)==-1]==[3,9]
assert d*d==85359121 and (d*d)%Q==1
assert F(2)*(F(1,p**3)-F(1,2*p**3))==F(1,9422007154561)
assert F(1,d*d)-F(1,2*d*d)==F(1,170718242)
assert 166321==1+9*Q and 166321%d==19 and chi(166321)==-1
assert gcd(166321,Q*d)==1
assert next(k for k in range(1,10) if chi(1+k*Q)==-1)==9

ramified=[]
for J in range(4):
    for y in (d**(2*J),2*d**(2*J),d**(2*J+2)-1):
        powers=[]
        v=d*d
        while v<=y: powers.append(v);v*=d*d
        j=len(powers)
        direct=sum((F(1,v)-F(1,y) for v in powers),F(0))
        formula=F(1,d*d-1)*(1-F(1,d**(2*j)))-F(j,y)
        assert direct==formula
        tail=F(1,d*d-1)-direct
        assert tail==F(1,d**(2*j)*(d*d-1))+F(j,y)>0
        ramified.append({'y':y,'J':j,'coefficient_of_log_d':str(direct),'tail_coefficient':str(tail)})

# Finite progression enumeration includes every prime power in the definition.
# Each n=1 mod Q is factored exactly. Decimal entries enclose the finite sum,
# while the distinction between this sum and its limiting constant is explicit.
cutoffs=[10**6,10**7,10**8]
terms=[]
for n in range(Q+1,cutoffs[-1]+1,Q):
    fs=factorint(n)
    if len(fs)!=1: continue
    p,h=next(iter(fs.items()));p,h=int(p),int(h)
    w=1-chi(n)
    if w: terms.append((n,p,h,w))
finite=[]
for y in cutoffs:
    admitted=[row for row in terms if row[0]<=y]
    total=arb(0)
    for n,p,h,w in admitted:
        total += w*arb(p).log()*(arb(1)/n-arb(1)/y)
    centred=total-arb(y).log()/3840
    finite.append({'y':y,'nonzero_prime_power_terms':len(admitted),
                   'S_d':str(total),'S_d_minus_log_y_over_phi':str(centred)})
assert finite[-1]['nonzero_prime_power_terms']>0

# The finite-boundary Landau example and exact transform models.
landau=[]
for k in (8,16):
    mass=1-F(1,2**k)
    moment=ball(mass)-k*arb(2).log()
    landau.append({'k':k,'mass':str(mass),'negative_first_moment':str(moment)})
s=symbols('s')
G=2+3*(s-1); A=s/(4*(s-1))+G
assert simplify(A/(s*(s-1))-1/(4*(s-1)**2)-2/(s-1)-1/s)==0
assert F(1,13**2)-F(1,2*13**2)==F(1,338)
u=Rational(3,4);z=u+I/2
assert simplify(2/(4*u*(1-u)))==Rational(8,3)
assert simplify(2/(4*z*(1-z)))==(56+32*I)/65
beta,a,u=F(5,8),F(3,4),F(7,8)
def deficit(s): return 1/(s-beta)+2/(s-u)-(s-a)/((s-a)**2+1)
assert deficit(F(1))==F(940,51)
t=u+F(1,512)
assert (t-u)*deficit(t)==F(68981186,34361601)
assert F(1,4)-2*F(1,2)==-F(3,4)

# Mean-square split uses the square ODD PART, not n=m or nm a square.
def odd_part(n):
    while n%2==0:n//=2
    return n
pairs=[]
for n,m in ((1,2),(1,9),(2,8),(1,3)):
    op=odd_part(n*m)
    square=int(op**0.5)**2==op
    sums=[sum(int(jacobi_symbol(-v,op)) for v in range(1,b+1)) for b in (4,12)]
    pairs.append({'n':n,'m':m,'odd_part':op,'square_odd_part':square,'jacobi_sums_at_4_12':sums})
assert pairs[0]['square_odd_part'] and pairs[0]['jacobi_sums_at_4_12']==[4,12]
assert pairs[1]['square_odd_part'] and pairs[1]['jacobi_sums_at_4_12']==[3,8]
assert not pairs[3]['square_odd_part']

# Exact lemniscate derivative recurrence: D^(2r+1)x = y P_r(x),
# P_{r+1} applies k(k-1)x^(k-2)-(k+2)(k+3)x^(k+2) to each monomial.
P={0:1}
for _ in range(50):
    nxt={}
    for k,v in P.items():
        if k>=2:nxt[k-2]=nxt.get(k-2,0)+v*k*(k-1)
        nxt[k+2]=nxt.get(k+2,0)-v*(k+2)*(k+3)
    P={k:v for k,v in nxt.items() if v}
A101=P[0]
t=abs(A101);v3=0
while t%3==0:t//=3;v3+=1
assert v3==37
r1,r2=F(98,3),F(74,27)
assert r1+r2==F(956,27)
assert r1.__floor__()+r2.__floor__()==34 and (r1+r2).__floor__()==35
assert (r1+r2)-34==F(38,27) and (r1+r2)-35==F(11,27)
assert F(303,8).__floor__()==37
assert prod([11,13,17,19])==46189 and comb(20,10)==184756 and 4**10==1048576

# The two-vector mixed Gram example, with sigma(alpha)=i beta.
b=sqrt(sqrt(2)-1)
mapped=Matrix([[1-sqrt(2),I*b],[I*b,2]])
gram=Matrix([[b*b,-I*b],[I*b,2]])
assert simplify(mapped.det())==1-sqrt(2)
assert simplify(gram.det())==sqrt(2)-1
assert simplify(mapped.det()**2-gram.det()**2)==0

result={'precision_bits':ctx.prec,'all_assertions_passed':True,
 'progression_first_fourteen':progression,'prime_cube':{'p':21121,'p_cubed':21121**3},
 'first_nonzero_term':258721,'all_twists_witness':166321,'ramified_checks':ramified,
 'finite_prime_sums':finite,'landau_finite_boundary':landau,
 'real_obstruction':{'F_at_1':'940/51','scaled_at_7_8_plus_1_512':'68981186/34361601',
                     'scaled_decimal':str(ball(F(68981186,34361601)))},
 'square_odd_part_pairs':pairs,
 'ramp':{'v3_A101':v3,'A101':str(A101),'coefficient_of_log3_in_squared_ramp':'1912/27',
         'squared_ramp_value':str(ball(F(1912,27))*arb(3).log())},
 'binomial_logs':{str(n):str(arb(n).log()) for n in (46189,184756,1048576)},
 'mangoldt_over_n_through_10':str(sum((arb(int(next(iter(factorint(n))))).log()/n
                        for n in range(2,11) if len(factorint(n))==1),arb(0))),
 'scope':'Exact finite arithmetic and Arb-enclosed finite sums. No certified bound on c_9239, no L-function zero search, and no Lean compilation.'}
Path(__file__).with_suffix('.output.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
