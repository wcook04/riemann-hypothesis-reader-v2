#!/usr/bin/env python3
"""Certified explicit prime bound with optimally normalised theta-tail weights.

Run: python3 density_certificate_206.py [--bits 300] [--out density_certificate_206.output.json]
Requires python-flint; all acceptance decisions use Arb interval comparisons.
The analytic proof is density-proof-206.md. Optimisation is excluded from this script.
"""
from fractions import Fraction as F
from math import gcd, factorial
from pathlib import Path
import argparse, csv, json, platform, hashlib
import flint
from flint import arb, arb_series, ctx

parser=argparse.ArgumentParser()
parser.add_argument('--bits',type=int,default=300)
parser.add_argument('--out',default='density_certificate_206.output.json')
args=parser.parse_args();ctx.prec=args.bits;ctx.cap=2
A=lambda x:arb(x.numerator)/x.denominator if isinstance(x,F) else arb(x)
Q=18480; PHI=3840; B=128
wq=F(1,4*B-2);r0q=F(B-1,8*B-6);kgq=F(4*B-2,4*B-3)
w,r0,kg=A(wq),A(r0q),A(kgq)

def prod(xs):
    v=arb(1)
    for x in xs:v*=x
    return v

def conductor_rows():
    ds=[d for d in range(1,Q+1) if Q%d==0]
    nc,nr={},{};rows=[]
    for d in ds:
        units=[k for k in range(d) if gcd(k,d)==1]
        nc[d]=len(units)-sum(nc[t] for t in ds if t<d and d%t==0)
        nr[d]=sum((k*k-1)%d==0 for k in units)-sum(nr[t] for t in ds if t<d and d%t==0)
        assert 0<=nr[d]<=nc[d] and (nc[d]+nr[d])%2==0
        rows.append(dict(conductor=d,primitive_characters=nc[d],real_primitive_characters=nr[d],orbits=(nc[d]+nr[d])//2))
    assert sum(row['primitive_characters'] for row in rows)==3840
    assert sum(row['real_primitive_characters'] for row in rows)==64
    assert sum(row['orbits'] for row in rows)==1952
    return rows
ROWS=conductor_rows()

def S(a):
    z=1+A(4)**a+2*A(8)**a
    form=((z+4*A(16)**a)*prod(1+(p-2)*A(p)**a for p in (3,5,7,11))+z*prod(1+A(p)**a for p in (3,5,7,11)))/2
    direct=sum((row['orbits']*A(row['conductor'])**a for row in ROWS),arb(0))
    assert form.overlaps(direct)
    return form

def W(a):return (a/(2*arb.pi()*A(1).exp()))**a

def square_pairs(a):
    t=A(2)**(-a)
    return (2*a).zeta()**3/(4*a).zeta()*(1+t)**2/(1+t*t)

def mean_constant(e):
    a1=A(F(1,2))+e;a2=A(F(3,2))+e
    assert a2+1<2*arb.pi()
    assert W(a1)>W(a1+1) and W(a2)>W(a2+1)
    zseries=arb_series([1+e,arb(1)],2).zeta()
    z, dz=zseries[0],zseries[1]
    assert z>0 and dz<0
    diag=W(a1)*square_pairs(a1)
    off=W(a2)*(z*z-2*z*dz)
    return diag+off,diag,off,z,dz

# Gamma_j(B) at B=128, using exact factorials for both parities.
g0=A(factorial(63))/(2*arb.pi()**64)
g1=A(factorial(128))/(2*A(4)**64*A(factorial(64))*arb.pi()**64)
assert g1>g0
D=3*g1*A(B).zeta()/(B-1)
cgamma=1/(8*arb.pi()*(arb.pi()/2).sinh())
# The exact rectangle minimum follows from the gamma product and digamma bound.
digamma_bound=1-arb.const_euler()+A(3).zeta()/4
assert digamma_bound<arb.pi().log()
assert cgamma>A(F(201,12500))
left=A(F(51,100))
logcdet=(1-w)*left.log()+w*D.log()
g=logcdet-cgamma.log()
assert g>0


# The actual witness uses the simple rational left coefficient 51/100.
# The impossibility envelope uses the more optimistic coefficient 1/2.
# This excludes any benefit in the first decimal exponent from replacing
# 51/100 by 501/1000, or by any coefficient arbitrarily close to 1/2.
g_ideal=(1-w)*A(F(1,2)).log()+w*D.log()-cgamma.log()
assert g>g_ideal>0

def all_mean_constants(e):
    ca,diag,off,z,dz=mean_constant(e)
    a1=A(F(1,2))+e;a2=A(F(3,2))+e
    t=A(2)**(-a1)
    pmu=(2*a1).zeta()/(4*a1).zeta()*(1+t)**2/(1+t*t)
    fs=arb_series([1+e,A(1)],2).zeta()/arb_series([2+2*e,A(2)],2).zeta()
    ff,df=fs[0],fs[1]
    assert ff>0 and df<0
    bdiag=W(a1)*pmu
    boff=W(a2)*(ff*ff-2*ff*df)
    cb=bdiag+boff
    assert ca>0 and cb>0
    return {'C_A':ca,'C_B':cb,'C_A_square_pairs':diag,'C_A_nonsquare_majorant':off,
            'C_B_square_pairs':bdiag,'C_B_nonsquare_majorant':boff,
            'squarefree_Dirichlet_series':ff,'squarefree_Dirichlet_series_derivative':df,
            'old_second_moment':4*ca/e**2,
            'squarefree_second_moment':(ca.sqrt()+cb.sqrt())**2/e**2,
            'optimal_tail_weight_ell':(cb/ca).sqrt().sqrt(),
            'weighted_second_moment':4*(ca*cb).sqrt()/e**2}

def c_lower(h):
    # Old C2=4*C_A/e^2 >= c(h)/e^5 for 0<e<=h<=1/10.
    t=A(2)**(-(A(F(1,2))+h));k2=(1+t)**2/(1+t*t)
    return W(A(F(1,2))+h)*k2/(2*A(2).zeta())+8*W(A(F(3,2))+h)*(1-A(2).zeta()*h*h)

Z=A(2).zeta()
ZD=-arb_series([A(2),A(1)],2).zeta()[1]
assert ZD>0

def squarefree_c_lower(h):
    # -F'(1+e) >= bracket/e^2 and F(1+e)>=1/(Z*e).
    bracket=1/Z-h*h-2*ZD*(h+h*h)
    assert bracket>0
    b=2*W(A(F(3,2))+h)*bracket/Z
    return ((c_lower(h)/4).sqrt()+b.sqrt())**2

def weighted_c_lower(h):
    # C2,opt = 4*sqrt(C_A*C_B)/e^2 >= 2*sqrt(c(h)*b(h))/e^5.
    bracket=1/Z-h*h-2*ZD*(h+h*h)
    assert bracket>0
    b=2*W(A(F(3,2))+h)*bracket/Z
    return 2*(c_lower(h)*b).sqrt()

def witness(mode,n,rq,eq):
    r,e=A(rq),A(eq);eta=r-e
    assert 0<eq<rq<r0q and eq<F(1,10)
    lam=(B-1)*w-2*r*(1-w)
    means=all_mean_constants(e)
    c2=means[mode+'_second_moment'];k=c2*S(1-eta)
    values=[]
    for exponent in (n-1,n):
        L=exponent*A(10).log()
        margins={
          'detector':lam*L/2-g,
          'supply':eta*L-(PHI*k*L).log()+(1-24/L).log(),
          'absorption':r*L-A(625).log(),
          'right_below_left':left.log()+r*L-D.log()+(B-1)*L/2,
          'BMOR_range':L-A(8*10**9).log()
        }
        passed=all(v>0 for v in margins.values())
        values.append(dict(decimal_exponent=exponent,log_X=str(L),
          margins={t:str(v) for t,v in margins.items()},all_conditions_certified=bool(passed)))
    assert not values[0]['all_conditions_certified'] and values[1]['all_conditions_certified']
    assert margins['detector']>A('0.01') and margins['supply']>A('0.01')
    return {'mode':mode,'first_passing_decimal_exponent':n,
      'parameters':{'right_boundary':B,'left_coefficient':'51/100','absorption_threshold':625,
         'w':str(wq),'r':str(rq),'e':str(eq),'eta':str(rq-eq),
         'lambda':str((B-1)*wq-2*rq*(1-wq))},
      'constants':{**{key:str(val) for key,val in means.items()},
         'C_second':str(c2),'S_1_minus_eta':str(S(1-eta)),'K':str(k)},
      'witness_comparisons':values}

path=Path(args.out)
path.parent.mkdir(parents=True,exist_ok=True)

def envelope(mode,n):
    # All admissible r are bounded by the optimistic detector limit.
    # For fixed e, the supply profile increases with L for L>=250,
    # because its derivative is >= r0-e-1/L >= r0-1/10-1/250>0.
    L=n*A(10).log()
    a0=1-r0+kg*g_ideal/L
    ca=weighted_c_lower(A(F(1,10))) if mode=='weighted' else (c_lower(A(F(1,10))) if mode=='old' else squarefree_c_lower(A(F(1,10))))
    assert ca>0
    early=r0*250-kg*g_ideal-5+5*(A(5)/24).log()-(PHI*ca*S(1-r0)*24).log()
    assert early<0
    monotonicity=r0-A(F(1,10))-A(1)/250
    assert monotonicity>0
    def tail_env(endpoint):
        e=A(endpoint)
        return r0*L-kg*g_ideal-e*L+5*e.log()-(PHI*ca*S(a0)*L).log()+(1-24/L).log()
    low=tail_env(F(1,200));high=tail_env(F(1,50))
    assert L*A(F(1,200))<5 and L*A(F(1,50))>5
    assert low<0 and high<0
    # Exact adjacent rational intervals cover the entire compact e range.
    # Each Arb operation encloses its value for EVERY e in that interval.
    # These are interval upper bounds, not point samples.
    interval_rows=[];maximum_upper=None;maximum_index=None
    for i in range(600):
        lower=F(200+i,40000);upper=F(201+i,40000)
        middle=(lower+upper)/2;radius=(upper-lower)/2
        eb=arb(A(middle),A(radius))
        assert eb>0 and eb<A(F(1,10))
        means=all_mean_constants(eb)
        c2=means[mode+'_second_moment']
        profile=r0*L-kg*g_ideal-eb*L-(PHI*c2*S(a0+eb)*L).log()+(1-24/L).log()
        assert profile<0,(mode,i,str(profile))
        upper_margin=profile.upper()
        if maximum_upper is None or upper_margin>maximum_upper:
            maximum_upper=upper_margin;maximum_index=i
        interval_rows.append({'index':i,'e_lower':str(lower),'e_upper':str(upper),
                              'supply_profile_enclosure':str(profile)})
    assert interval_rows[0]['e_lower']=='1/200' and interval_rows[-1]['e_upper']=='1/50'
    csvpath=path.with_name(path.stem+'.'+mode+'_envelope.csv')
    with csvpath.open('w',newline='') as fp:
        wr=csv.DictWriter(fp,fieldnames=interval_rows[0].keys());wr.writeheader();wr.writerows(interval_rows)
    import hashlib
    return {'last_impossible_decimal_exponent':n,
      'left_coefficient_used_for_impossibility':'1/2 (optimistic limiting coefficient)',
      'mean_coefficient_lower_bound':str(ca),
      'L_at_most_250_upper_margin':str(early),
      'positive_lower_bound_for_L_derivative':str(monotonicity),
      'e_at_most_1_over_200_upper_margin':str(low),
      'e_at_least_1_over_50_upper_margin':str(high),
      'compact_interval_count':600,'compact_range':['1/200','1/50'],
      'compact_interval_width':'1/40000','largest_interval_upper_margin':str(maximum_upper),
      'largest_interval_upper_margin_index':maximum_index,
      'complete_interval_ledger':csvpath.name,
      'interval_ledger_sha256':hashlib.sha256(csvpath.read_bytes()).hexdigest(),
      'family':'Fixed B=128, stated gamma and right-boundary estimates, optimal weighted mean constant 4*sqrt(C_A*C_B)/e^2, common 0<e<min(r,1/10), primitive-conductor orbit sum and BMOR prime-supply comparison. The exclusion permits any left coefficient at least 1/2 and ignores the absorption restriction, so it also excludes every positive rational absorption allowance. The mean is the exact minimum over all positive normalised tail weights ell and ell^(-1), so the exclusion also covers every such weight.',
      'scope':'Continuous e ranges are covered. No optimisation over B and no lower bound for the least good prime.'}


new=witness('weighted',206,F(2341,20000),F(1,100))
new['envelope']=envelope('weighted',205)
out={
 'schema':'rubinstein-r6-weighted-tail-prime-certificate/1',
 'precision_bits':ctx.prec,'python':platform.python_version(),'python_flint':flint.__version__,
 'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
 'Q':Q,'phi_Q':PHI,'characters':3840,'real_characters':64,'conjugation_orbits':1952,
 'common_constants':{'Gamma_0_B':str(g0),'Gamma_1_B':str(g1),'right_coefficient_D':str(D),
    'gamma_squared_minimum':str(cgamma),'detector_constant':str(logcdet.exp()),
    'log_detector_ratio':str(g),'optimistic_log_detector_ratio':str(g_ideal),
    'zeta_2':str(Z),'negative_zeta_prime_2':str(ZD)},
 'weighted_tail_certificate':new,
 'normalisation':{'detector':'J_ell=ell*A+ell^(-1)*B, so 2*A*B<=J_ell^2/2',
     'optimal_weight':'ell=(C_B(e)/C_A(e))^(1/4), fixed before T',
     'mean_constant':'C2_opt=4*sqrt(C_A(e)*C_B(e))/e^2',
     'minimality':'For every ell>0, (ell*sqrt(C_A)+ell^(-1)*sqrt(C_B))^2>=4*sqrt(C_A*C_B).'},
 'all_assertions_passed':True,
 'scope':'The analytic argument is in density-proof-206.md. The previous 207 and 209 certificates are unchanged comparisons. The independent actual-prime certificate at d=9239 is not used. No new Lean theorem is claimed.'
}
path.write_text(json.dumps(out,indent=2)+'\n')
with path.with_name('conductor_orbits_206.csv').open('w',newline='') as fp:
    wr=csv.DictWriter(fp,fieldnames=ROWS[0].keys());wr.writeheader();wr.writerows(ROWS)
print(json.dumps(out,indent=2))
print('All witness inequalities and the continuous-parameter weighted-tail envelope passed.')
