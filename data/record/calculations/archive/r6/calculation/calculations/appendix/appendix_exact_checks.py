#!/usr/bin/env python3
"""Independent feasible checks. No large 10^8/10^10 scan is rerun.
Integer recurrences/determinants/identities are exact; decimal displays are approximations.
"""
from fractions import Fraction
from itertools import permutations
from math import factorial,prod
from pathlib import Path
import hashlib,json,sys
import mpmath as mp
import sympy as sp
sys.set_int_max_str_digits(0)
mp.mp.dps=70
def vp(n,p):
 n=abs(n);assert n;e=0
 while n%p==0:e+=1;n//=p
 return e
def determinant(m):
 a=[r[:] for r in m];prev=1
 for k in range(len(a)-1):
  assert a[k][k]
  for i in range(k+1,len(a)):
   for j in range(k+1,len(a)):
    q,r=divmod(a[i][j]*a[k][k]-a[i][k]*a[k][j],prev)
    assert r==0;a[i][j]=q
   a[i][k]=0
  prev=a[k][k]
 return a[-1][-1]
def fmt(x):return mp.nstr(x,45)
# D^2(u^r)=r(r-1)u^(r-2)-r(r+1)u^(r+2), from u'^2=1-u^4, u''=-2u^3.
f={1:1};A={1:1}
for m in range(1,1001):
 g={}
 for r,c in f.items():
  if r>1:g[r-2]=g.get(r-2,0)+c*r*(r-1)
  g[r+2]=g.get(r+2,0)-c*r*(r+1)
 f=g;n=2*m+1
 if n%4==1:A[n]=f[1]
 else:assert f.get(1,0)==0
assert A[5]==-12 and A[17]==2**8*3**6*7**2*11*211
assert all(vp(a,2)==(n-1)//2 for n,a in A.items())
primes=list(sp.primerange(2,2002))
def ramp(n):
 r=mp.mpf(0)
 for p in primes:
  if p>=n:break
  if p==2:k,step,mult=2,2,1
  elif p%4==3:k,step,mult=p,p*p,2
  else:continue
  c=Fraction(0)
  while k<n:c+=mult*(Fraction(n,k)-1);k*=step
  r+=mp.mpf(c.numerator)/c.denominator*mp.log(p)
 return r
rows=[];exceptions=[]
for n in A:
 size=2*mp.log(abs(A[n]))-mp.log(factorial(n))
 R=ramp(n);geometric=2*n*mp.log(2/mp.pi);delta=size-R-geometric
 if abs(delta)>mp.mpf('0.17')*mp.sqrt(n):exceptions.append(n)
 if n in (5,101,201,501,1001,1645,1649,2001):
  rows.append(dict(n=n,size=fmt(size),ramp=fmt(R),geometric=fmt(geometric),delta=fmt(delta),ratio=fmt(abs(delta)/mp.sqrt(n))))
assert len(exceptions)==254 and max(exceptions)==1645
n=2001;a=abs(A[n]);q=2**1000
for p in primes:
 if p<n and p%4==3:
  e=n*p//(p*p-1);assert vp(a,p)==e;q*=p**e
C,rem=divmod(a,q);assert rem==0
assert len(str(a))==5203 and len(str(C))==2215
for p in (8101,491594075114633):assert vp(C,p)==1
Cstar=C//8101//491594075114633
assert Cstar%4==1 and len(str(Cstar))==2196 and pow(2,Cstar-1,Cstar)!=1
cofactor=dict(A2001_sha256=hashlib.sha256(str(a).encode()).hexdigest(),C2001_sha256=hashlib.sha256(str(C).encode()).hexdigest(),residual_digits=len(str(Cstar)),residual_mod4=Cstar%4,base2_fermat_compositeness=True,log_A_squared=fmt(2*mp.log(a)),log_P=fmt(2*mp.log(q)),log_C_squared=fmt(2*mp.log(C)),log_2001_factorial=fmt(mp.log(factorial(2001))))
grams=[]
for a in (5,101,501):
 X=[[A[a+4*i+4*j] for j in range(8)] for i in range(8)];d=determinant(X)
 H=Fraction(d*d,prod(factorial(a+4*j) for j in range(8)));ell=(a-1)//4
 det2=16*ell+3*8*7+2*sum((8-j)*vp(j,2) for j in range(1,8));assert vp(d,2)==det2
 h2=4*8*7+4*sum((8-j)*vp(j,2) for j in range(1,8))+sum((ell+j).bit_count() for j in range(8))
 assert vp(H.numerator,2)-vp(H.denominator,2)==h2
 if a==5:
  assert d==prod(factorial(4*i+2)*factorial(4*i+3) for i in range(8))
  fact={2:216,3:109,5:51,7:31,11:17,13:14,17:8,19:7,23:5,29:2,31:1}
  assert d==prod(p**e for p,e in fact.items())
 grams.append(dict(a=a,determinant_digits=len(str(abs(d))),determinant_sha256=hashlib.sha256(str(d).encode()).hexdigest(),v2_det=det2,v2_H=h2,log_H=fmt(mp.log(H.numerator)-mp.log(H.denominator))))
costs=[sum((5+4*i+4*sigma[i])*3//8 for i in range(8)) for sigma in permutations(range(8))]
assert min(costs)==92 and costs.count(92)==576
denominators=[]
for s in range(1,31):
 d=(-1)**s*prod(factorial(4*i+2)*factorial(4*i+3) for i in range(s))
 H=Fraction(d*d,prod(factorial(5+4*j) for j in range(s)))
 assert H.denominator==(4*s+1 if sp.isprime(4*s+1) else 1)
 if s<=8:denominators.append([s,H.denominator])
x=sp.symbols('x');f=x**3-x-1
def red(g):return sp.rem(g,f,x)
def norm(g):return int(sp.resultant(f,red(g),x))
j=-820750*x*x-1084125*x-616750
assert red(j**3+3491750*j*j-5151296875*j+12771880859375)==0
aa=-1747440*x*x-2315520*x-1321920;bb=1837866240*x*x+2434707072*x+1387435392
Delta=red(-16*(4*aa**3+27*bb**2));assert norm(Delta)==-(2**72)*(3**36)*(23**3)
r=1+x+x*x;a4=red((27*r*r+aa)/81);a6=red((27*r**3+3*aa*r+bb)/729)
assert a4==-16319-28585*x-21572*x*x
assert a6==1881044+3300911*x+2491728*x*x
Ntau5=norm(-48*aa);assert Ntau5==4793518503493632000==2**24*3**12*5**3*11*17*23
D,n,h,E,delta=map(Fraction,(100,99,100,1,20))
assert ((n-D)*h+(n+3*D)*E+2*delta)/n==Fraction(113,33)
assert ((n+3*D)*E+2*delta)/n==Fraction(439,99)
out=dict(status='PASS',scope='New exact checks through derivative 2001 and selected determinant/model identities. Decimal displays are approximations. No large 10^8 or 10^10 scan rerun.',versions=dict(python=sys.version,mpmath=mp.__version__,sympy=sp.__version__),A1_rows=rows,small_range_exception_count=len(exceptions),small_range_last_exception=max(exceptions),A2001=cofactor,A2_grams=grams,g3_minimum=min(costs),g3_minimizers=costs.count(92),first_shift_denominators_s1_to8=denominators,first_shift_denominator_cases_checked=30,A3=dict(class_polynomial_substitution=True,discriminant_norm=str(norm(Delta)),new_a4=str(a4),new_a6=str(a6),tau5_norm=str(Ntau5),S5=fmt(mp.mpf(2)/3*mp.log(Ntau5)-mp.log(120))),A5_toy=dict(D=100,n=99,h=100,E=1,delta=20,bound_retaining_residual='113/33',bound_dropping_residual='439/99',scope='Algebraic illustration; no claim of all analytic parameter hypotheses.'))
path=Path(__file__).with_suffix('.json');path.write_text(json.dumps(out,indent=2)+'\n')
print('PASS: 501 exact nonzero lemniscatic derivatives through 2001 and exact two-adic valuations')
print('PASS: A2001 quotient, known divisibilities, residual compositeness')
print('PASS: three 8x8 determinants, first-shift product, all three two-adic exponents')
print('PASS: g3=92, 576 minimising permutations; 30 first-shift denominator identities')
print('PASS: cubic j substitution, discriminant norm, integral model at 3, tau5 norm')
print('PASS: same-family algebraic toy with strictly negative baseline term')
print('Decimal displays and exact hashes:',path.name)
