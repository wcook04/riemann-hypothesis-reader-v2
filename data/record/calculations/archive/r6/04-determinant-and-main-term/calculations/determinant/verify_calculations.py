"""Exact determinant/constant checks; numerical Barnes sanity check is labelled separately."""
from fractions import Fraction as F
from math import factorial
import json
from pathlib import Path
import sympy as s
import mpmath as mp
mp.mp.dps=80
results={}
# Compression example, image not invariant, twist-dependent Gram and compression.
rows=[]
for eta in [F(1),F(2),F(3),F(1,2)]:
 t=s.Rational(eta.numerator,eta.denominator)
 u=s.Matrix([[t],[0]])
 U=s.Matrix([[3,1],[1,2]])/t
 rho=t
 Z=(u.conjugate().T*u).det()
 Delta=U[0,0]
 total=s.simplify(Z*Delta)
 assert total==3*rho
 assert U[1,0]!=0
 rows.append(dict(eta=str(eta),Z=str(Z),Delta=str(Delta),product=str(total),rho=str(rho),C='3'))
results['noninvariant_compression_example']=rows
# Both exact rational finite absorptions.
old=F(1)+(F(41)+F(1,2)+F(1,1000))/F(999,1000)
new=F(1)+(F(1)+F(1,1000)+F(32)+F(16,40))/F(999,1000)
assert old==F(42500,999) and old<43
assert new==F(34400,999) and new<35
early=F(1)+(F(1)+F(1,1000)+F(16)+F(8,40))/F(999,1000)
assert early==F(18200,999) and early<19
assert 32*early==F(582400,999) and 32*early<608
completion=F(1)+(F(1)+F(1,1000)+F(8)+F(16,10**6)+F(32,40))/F(999,1000)
assert completion==F(1350002,124875) and completion<11
assert 32*completion==F(43200064,124875) and 32*completion<352
assert F(3,40**4)<F(1,1000)
assert 1+40+F(40**2,2)>500
assert 1-F(1,2*500)>=F(999,1000)
assert 1-F(20,64**4)>=F(999,1000)
assert F(2,40**4)<=F(1,1000)
results['exact_constant_checks']={'original_budget':str(old),'improved_budget':str(new),'earlier_stopping_budget':str(early),'earlier_stopping_integer_cutoff':str(32*early),'completion_cost_budget':str(completion),'completion_cost_integer_cutoff':str(32*completion),'rank_share_at_64':str(1-F(20,64**4)),'completion_ratio_at_L40':str(F(2,40**4)),'old_limit':42,'stronger_rank_limit':34,'earlier_stopping_limit':18,'completion_cost_limit':10}
# Polynomial certificate for the stopping logarithm, valid for b>=5.
b=s.symbols('b',real=True)
assert s.expand((b**4-19*b**2+19)-((b**2-25)*(b**2+6)+169))==0
results['early_stop_ratio_certificate']={'identity':'b^4-19b^2+19=(b^2-25)(b^2+6)+169','range':'b>=5','consequence':'(b^4-19)/(2b^2-19)<=b^2','ramification_bound':'1+2log b<=2b-1<=b^2 for b>=1'}
# Exact algebra behind the completion-cost stopping proof.
u,b,D=s.symbols('u b D',positive=True)
tau=1/(4*u*u*b)
assert s.simplify(2*tau*(2*u*u*b*b+b)-(b+1/(2*u*u)))==0
assert s.simplify((19/b**4)/(tau/2))==152*u*u/b**3
assert s.simplify((8/b**7)/tau)==32*u*u/b**6
results['completion_cost_stopping_certificate']={'threshold':'tau=1/(4u^2b)','baseline_ratio':'(19/b^4)/(tau/2)=152u^2/b^3<=1 for u^2<=b,b>=500','ramification_ratio':'(8/b^7)/tau=32u^2/b^6<=1 for u^2<=b,b>=500','completion_identity':'2tau(2u^2b^2+b)=b+1/(2u^2)<=3b/2','rank_bound':'1-1/(2u^2b)>=999/1000 for u>=1,b>=500','log_budget':'8(1+log(8u^2b))/L<=8+16/10^6+32/L','completion_to_error_at_L40':str(F(3,40**4))}
# Exact all-place model from the section.
assert F(72,1225)*F(1,8)*F(1,9)*25*49==1
assert F(18,25)*25*F(4,49)*49*F(1,72)==1
results['rational_product_formula_model']={'G1':'72/1225','finite_product':'1225/72','all_factors_product':'1','logarithmic_accounting_exponential':'1'}
# Symbolic Barnes cancellation; no floating assertion constitutes a proof.
u,f,lr,lc,z,eps=s.symbols('u f lr lc z eps',real=True)
BG=(u*u/2-s.Rational(1,12))*s.log(u)-s.Rational(3,4)*u*u+u*lc/2+z+eps
B=f*((u*u-1)*lr/2+BG-(u*(u+1)/2-1)*lc)
expected=f*u*u/2*(lr+s.log(u)-lc)-3*f*u*u/4-f*s.log(u)/12+f*(z+lc-lr/2)+f*eps
assert s.expand(B-expected)==0
results['barnes_symbolic_cancellation']='exact zero after subtraction'
rows=[]
for n in [1,2,5,10,100]:
 actual=mp.fsum(mp.loggamma(j+1) for j in range(1,n))
 lead=(mp.mpf(n)**2/2-mp.mpf(1)/12)*mp.log(n)-mp.mpf(3)*n*n/4+mp.mpf(n)/2*mp.log(2*mp.pi)+mp.diff(mp.zeta,-1)
 remainder=actual-lead
 rows.append({'rank':n,'remainder':mp.nstr(remainder,35),'rank_squared_times_remainder':mp.nstr(remainder*n*n,35)})
results['barnes_numerical_sanity_only']=rows
# Elementary factorial bound used by finite squeeze, exact integer form.
for r in range(1,61):
 prod=1
 for j in range(1,r):prod*=factorial(j)
 assert prod*prod<=r**(r*r)
results['factorial_bound_spot_checks']={'ranks':'1..60','identity':'(prod(j!, j=1..r-1))^2 <= r^(r^2)','status':'exact finite checks; general proof is j!<=r^j'}
print(json.dumps(results,indent=2))
