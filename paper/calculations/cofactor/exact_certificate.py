#!/usr/bin/env python3
"""Replay the new R501 inert factor and all input arithmetic using Python integers.
Run: python3 exact_certificate.py --output exact_certificate.json
The log bounds use 192-bit fixed-point interval arithmetic and an explicit tail.
"""
import argparse,hashlib,json,sys,time
from pathlib import Path
from math import gcd,isqrt,prod
from functools import lru_cache
sys.set_int_max_str_digits(0)
if not __debug__:raise RuntimeError('Assertions required; do not use -O.')
ROOT=Path(__file__).resolve().parent

def digest(n):return hashlib.sha256(str(n).encode()).hexdigest()
def primes(n):
 s=bytearray(b'\1')*(n+1);s[:2]=b'\0\0'
 for p in range(2,isqrt(n)+1):
  if s[p]:s[p*p::p]=b'\0'*((n-p*p)//p+1)
 return [p for p in range(2,n+1)if s[p]]
def vp(n,p):
 n=abs(n);e=0;assert n
 while n%p==0:n//=p;e+=1
 return e

def path_mu(k):
 row=[1];ans=[1]
 for t in range(1,2*k+1):
  nxt=[0]*(len(row)+1)
  for h,v in enumerate(row):
   nxt[h+1]+=v
   if h:nxt[h-1]+=4*h*h*(4*h*h-1)*v
  row=nxt
  if t%2==0:ans.append(row[0])
 return ans

def ode_mu(k):
 row=[1];ans=[1]
 for _ in range(k):
  nxt=[]
  for j in range(len(row)+1):
   a=(4*j+1)*(4*j+2)*(4*j+3)*(4*j+4)
   b=(4*j+1)*((4*j+2)**2*(4*j+3)+(4*j)**2*(4*j-1))
   c=(4*j+1)*(4*j)*(4*j-1)*(4*j-2)
   nxt.append((a*row[j+1]if j+1<len(row)else 0)+(b*row[j]if j<len(row)else 0)+(c*row[j-1]if j else 0))
  row=nxt;ans.append(row[0])
 return ans

def det(a):
 a=[r[:]for r in a];n=len(a);old=1;sign=1
 for k in range(n-1):
  j=next((j for j in range(k,n)if a[j][k]),None)
  if j is None:return 0
  if j!=k:a[j],a[k]=a[k],a[j];sign=-sign
  pivot=a[k][k]
  for i in range(k+1,n):
   for j in range(k+1,n):
    a[i][j],r=divmod(a[i][j]*pivot-a[i][k]*a[k][j],old);assert r==0
   a[i][k]=0
  old=pivot
 return sign*a[-1][-1]

def trial_prime(n):
 assert n>=2
 assert all(n%d for d in range(2,isqrt(n)+1))
 return dict(n=str(n),method='trial_division_by_all_integers',bound_inclusive=isqrt(n))

def verify_prime_file(f):
 c=json.loads(f.read_text());done=set()
 def prove(n):
  if n in done:return
  row=c['nodes'][str(n)]
  if row['method']=='trial_division':
   assert row['bound']==isqrt(n);trial_prime(n)
  else:
   assert row['method']=='complete_lucas';fs=row['n_minus_one_factors'];b=row['base']
   assert prod(q**e for q,e in fs)==n-1 and pow(b,n-1,n)==1
   for q,e in fs:
    assert q<n and e>=1;prove(q);assert gcd(pow(b,(n-1)//q,n)-1,n)==1
  done.add(n)
 for n in c['roots']:prove(n)
 return dict(roots=c['roots'],nodes=len(done),certificate_sha256=hashlib.sha256(f.read_bytes()).hexdigest())

BITS=192;S=1<<BITS;TERMS=100
assert 3*S<4*(2*TERMS+1)*9**TERMS

def ceildiv(a,b):return -(-a//b)
def add(a,b):return a[0]+b[0],a[1]+b[1]
def times(a,k):return(k*a[0],k*a[1])if k>=0 else(k*a[1],k*a[0])
def mul(a,b):
 assert a[0]>=0 and b[0]>=0
 return a[0]*b[0]//S,ceildiv(a[1]*b[1],S)
def logunit(n,d):
 assert d<=n<=2*d
 t=(S*(n-d)//(n+d),ceildiv(S*(n-d),n+d));t2=mul(t,t);v=t;out=(0,0)
 for k in range(TERMS):
  out=add(out,(2*v[0]//(2*k+1),ceildiv(2*v[1],2*k+1)));v=mul(v,t2)
 return out[0],out[1]+1
@lru_cache(None)
def log(n):
 assert n>=1
 if n==1:return(0,0)
 if n==2:return logunit(2,1)
 e=n.bit_length()-1;return add(logunit(n,1<<e),times(log(2),e))
def divide(a,b):
 assert a[0]>=0 and b[0]>0
 return a[0]*S//b[1],ceildiv(a[1]*S,b[0])
def dec(a,places=20):
 m=10**places
 def text(v):
  sign='-'if v<0 else'';s=str(abs(v)).rjust(places+1,'0');return sign+s[:-places]+'.'+s[-places:]
 return[text(a[0]*m//S),text(ceildiv(a[1]*m,S))]

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',default='exact_certificate.json');ar=ap.parse_args();start=time.monotonic()
 mu=ode_mu(500);other=path_mu(500);assert mu==other
 print('two recurrences agree at all 501 admissible orders through 2001',flush=True)
 out=dict(schema='round6-appendix-arithmetic/1',recurrence_agreement={'admissible_orders':501,'largest_order':2001},prime_certificates={'prior':verify_prime_file(ROOT/'inputs/prime_certificates.json'),'new':verify_prime_file(ROOT/'new_prime_certificates.json')},cases=[])
 ps=primes(3000);D={};fac={}
 for a in[5,101,501]:
  ell=(a-1)//4;d=det([[(-1)**(ell+i+j)*mu[ell+i+j]for j in range(8)]for i in range(8)]);D[a]=d
  q=d;f={}
  for p in ps:
   e=0
   while q%p==0:q//=p;e+=1
   if e:f[p]=e
  fac[a]=f
  prior=ROOT/f'inputs/A2_Q{a}.txt'
  assert q==int(prior.read_text())
  known=[]
  if a==101:known=[12253,15503691064220753,12554781093092723]
  if a==501:known=[4091]
  r=q//prod(known);assert r*prod(known)==q
  if a!=5:assert r==int((ROOT/f'R{a}.txt').read_text())
  out['cases'].append(dict(a=a,determinant_sha256=digest(d),determinant_digits=len(str(d)),known_small_factors={str(p):e for p,e in f.items()},Q_sha256=digest(q),Q_digits=len(str(q)),known_larger_factors=known,R_sha256=digest(r),R_digits=len(str(r)),R_mod4=r%4))
 A=mu[500];forced=2**1000;assert vp(A,2)==1000
 inert=[]
 for p in primes(2001):
  if p%4==3:
   e=2001*p//(p*p-1);assert vp(A,p)==e;forced*=p**e;inert.append((p,e))
 assert len(inert)==155 and A%forced==0
 C=A//forced;cs=C//(8101*491594075114633);assert C==cs*8101*491594075114633
 assert cs==int((ROOT/'Cstarstar.txt').read_text()) and cs%4==1
 fermat=pow(2,cs-1,cs);assert fermat!=1
 out['Cstarstar']=dict(input_sha256=digest(cs),digits=len(str(cs)),mod4=cs%4,composite_witness_base=2,fermat_residue_sha256=digest(fermat),A2001_sha256=digest(A),forced_inert_count=len(inert))
 newp=362018359;r501=int((ROOT/'R501.txt').read_text());assert vp(r501,newp)==1
 rest=r501//newp;assert rest%4==3 and rest==int((ROOT/'R501_after_inert9.txt').read_text())
 out['new_factor']=dict(primality=trial_prime(newp),mod4=newp%4,exponent_in_R501=1,exponent_in_full_determinant=vp(D[501],newp),quotient_sha256=digest(rest),quotient_digits=len(str(rest)),quotient_mod4=rest%4,another_inert_factor_forced=True)
 split=2075572333;assert vp(rest,split)==1;last=rest//split
 assert last==int((ROOT/'R501_after_inert9_split10.txt').read_text()) and last%4==3
 out['R501_additional_split_factor']=dict(primality=trial_prime(split),exponent=1,mod4=split%4,remaining_sha256=digest(last),remaining_digits=len(str(last)),remaining_mod4=last%4)
 split2=759486826966031641;assert vp(last,split2)==1;final501=last//split2
 assert final501==int((ROOT/'R501_after_three_new_factors.txt').read_text()) and final501%4==3
 out['R501_second_split_factor']=dict(prime=str(split2),prime_certificate='new_prime_certificates.json',exponent=1,mod4=split2%4,remaining_sha256=digest(final501),remaining_digits=len(str(final501)),remaining_mod4=final501%4)
 # The least inert prime above each inherited trial-division bound.
 lower_primes={100000000:100000007,10000000000:10000000019}
 lr=[]
 for bound,p in lower_primes.items():
  discarded=[]
  for n in range(bound+1,p):
   if n%4==3:
    div=next(d for d in range(2,isqrt(n)+1)if n%d==0);discarded.append([n,div])
  lr.append(dict(bound=bound,least_inert_prime=p,primality=trial_prime(p),earlier_inert_candidates_and_divisors=discarded))
 out['least_inert_primes']=lr
 logdet=log(D[501]);kin=(0,0)
 for p,e in fac[501].items():
  if p%4==3:kin=add(kin,times(log(p),e))
 kin=add(kin,log(4091));oldshare=times(divide(kin,logdet),100)
 newshare=times(divide(add(kin,log(newp)),logdet),100)
 forcedshare=times(divide(add(add(kin,log(newp)),log(100000007)),logdet),100)
 # Since the remaining quotient is 3 mod 4, one additional inert prime
 # above 1e8 is forced, even before it is explicitly isolated.
 out['R501_inert_shares']=dict(old_known_percentage=dec(oldshare),new_explicitly_known_percentage=dec(newshare),new_factor_squared_log_contribution=dec(times(log(newp),2)),forced_total_percentage_lower_bound=dec(forcedshare),basis='Remaining quotient is 3 mod 4; its every prime divisor exceeds 1e8. The latter exclusion is independently replayed in primorial_1e8.json.',log_det_squared=dec(times(logdet,2)))
 # An even positive number of inert prime factors in R101 gives a gap.
 l101=log(D[101]);k101=(0,0)
 for p,e in fac[101].items():
  if p%4==3:k101=add(k101,times(log(p),e))
 k101=add(k101,log(12554781093092723))
 p101=786277963901964499363;r101=int((ROOT/'R101.txt').read_text());assert vp(r101,p101)==1
 s101=r101//p101;assert s101==int((ROOT/'R101_after_inert21.txt').read_text()) and s101%4==3
 out['R101_new_factor']=dict(prime=str(p101),prime_certificate='new_prime_certificates.json',mod4=3,exponent_in_R101=1,exponent_in_full_determinant=vp(D[101],p101),remaining_sha256=digest(s101),remaining_digits=len(str(s101)),remaining_mod4=s101%4,another_distinct_inert_factor_forced=True)
 k101new=add(k101,log(p101))
 out['R101_inert_shares']=dict(old_known_percentage=dec(times(divide(k101,l101),100)),new_explicitly_known_percentage=dec(times(divide(k101new,l101),100)),new_factor_squared_log_contribution=dec(times(log(p101),2)),forced_total_percentage_lower_bound=dec(times(divide(add(k101new,log(100000007)),l101),100)),basis='The prime factor has exponent one; the remaining quotient is 3 mod 4 and each of its prime divisors exceeds 1e8.',log_det_squared=dec(times(l101,2)))
 p0=(0,0)
 for p,e in inert:p0=add(p0,times(log(p),e))
 out['Cstarstar_share_dichotomy']=dict(known_percentage=dec(times(divide(p0,log(A)),100)),if_additional_inert_then_at_least=dec(times(divide(add(p0,times(log(10000000019),2)),log(A)),100)),basis='Uses the inherited exhaustive no-prime-factor certificate through 1e10; this script rechecks only the least inert prime above that bound.')
 out['log_certificate']=dict(bits=BITS,terms=TERMS,tail_upper_bound_fixed_point_units=1)
 out['elapsed_seconds']=time.monotonic()-start;Path(ar.output).write_text(json.dumps(out,indent=2)+'\n')
 print(json.dumps({k:v for k,v in out.items()if k in['new_factor','R501_inert_shares','R101_inert_shares','R101_new_factor','R501_additional_split_factor','R501_second_split_factor','Cstarstar_share_dichotomy','least_inert_primes','elapsed_seconds']},indent=2),flush=True)
if __name__=='__main__':main()
