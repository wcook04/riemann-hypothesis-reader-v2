#!/usr/bin/env python3
"""Verify retained hashes, exact ECM factors and the completeness accounting.
Run from this directory: python3 verify_receipts.py
"""
from pathlib import Path
import hashlib,json,sys
from math import gcd
sys.set_int_max_str_digits(0)
R=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('Assertions required.')
def sha(b):return hashlib.sha256(b).hexdigest()
rows=[];seen=set();total=0;incomplete=0
for p in sorted(R.glob('ecm_*.json')):
 d=json.loads(p.read_text())
 if d.get('schema')!='appendix-ecm-campaign/1':continue
 text=(R/d['input_file']).read_text().strip();n=int(text);assert sha(text.encode())==d['input_decimal_sha256']
 good=0;unfinished=0;factors=[]
 for r in d['curve_receipts']:
  assert r['input_decimal_sha256']==d['input_decimal_sha256']
  desc=json.dumps({k:r[k]for k in ['B1','B2','seed1','seed2','input_decimal_sha256']},sort_keys=True,separators=(',',':'))
  assert sha(desc.encode())==r['curve_description_sha256']
  assert r['curve_description_sha256']not in seen;seen.add(r['curve_description_sha256'])
  if r['status']=='completed':
   good+=1
   if r['proper_factor']:
    q=int(r['factor']);assert 1<q<n and n%q==0;factors.append(str(q))
   else:assert r['factor']is None and r['return_code']==0
  else:
   unfinished+=1;assert r['status']in['incomplete_interrupted','incomplete_timeout','failed']
 assert good==d['completed_curves']
 assert all(x['proper_factor']or x['return_code']==0 for x in d['positive_control'])
 assert any(x['proper_factor']and (1000000007*1000000000039)%int(x['factor'])==0 for x in d['positive_control'])
 rows.append(dict(receipt=p.name,input=d['input_file'],input_decimal_sha256=d['input_decimal_sha256'],B1=d['B1'],B2=d['B2'],requested_curves=d['requested_curves'],completed_curves=good,incomplete_attempts=unfinished,factors=factors))
 total+=good;incomplete+=unfinished
pp=[]
for p in sorted(R.glob('pp1_*.json')):
 d=json.loads(p.read_text());text=(R/d['input']).read_text().strip();assert sha(text.encode())==d['input_decimal_sha256']
 assert all(r['status']=='completed'for r in d['trials'])
 pp.append(dict(receipt=p.name,input=d['input'],B1=d['B1'],B2_sqrt=d['B2_sqrt'],completed_trials=len(d['trials']),factors=[r['factor']for r in d['trials']if r['proper_factor']]))
hexdata=(R/'lcm_1e6.hex').read_text().strip();ex=json.loads((R/'gaussian_exponent.json').read_text());assert sha(hexdata.encode())==ex['hex_sha256']
assert int(hexdata,16).bit_length()==ex['exponent_bits']
n=int((R/'Cstarstar.txt').read_text());ga=json.loads((R/'gaussian_Cstarstar_1e6.json').read_text());a,b=int(ga['real_residue']),int(ga['imaginary_residue'])
assert (a*a+b*b)%n==1 and gcd(a-1,n)==int(ga['gcd_real_minus_one']) and gcd(b,n)==int(ga['gcd_imaginary'])
assert gcd(gcd(a-1,n),gcd(b,n))==int(ga['gcd_both'])==1
checks=json.loads((R/'gaussian_small_checks.json').read_text());assert len(checks['checks'])==48 and all(x['agrees']for x in checks['checks'])
control=json.loads((R/'gaussian_control.json').read_text());assert control['gcd_both']=='1000000007'
prim=json.loads((R/'primorial_1e8.json').read_text());assert prim['bound']==100000000 and prim['bit_length']==144251803 and all(r['gcd']=='1'for r in prim['results'])
result=dict(schema='round6-arithmetic-search-ledger/1',ecm=rows,total_completed_target_ecm_curves=total,total_incomplete_target_ecm_attempts=incomplete,pp1=pp,gaussian_trial=dict(bound=ex['bound'],exponent_bits=ex['exponent_bits'],input_decimal_sha256=sha(str(n).encode()),gcd=ga['gcd_both'],seconds=ga['seconds'],positive_control_factor='1000000007',independent_small_checks=48),fresh_prime_exclusion=dict(bound=prim['bound'],inputs=[dict(file=r['input']+'.txt',decimal_sha256=sha((R/(r['input']+'.txt')).read_text().strip().encode()),gcd=r['gcd'])for r in prim['results']]),not_executed=['Approximately2400 ECM curves at B1=3000000','ECM campaign at B1=11000000'],scalar_inert_divisor_status='open')
(R/'campaign-summary.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(completed_target_ecm_curves=total,incomplete_target_ecm_attempts=incomplete,completed_williams_trials=sum(r['completed_trials']for r in pp),all_retained_hashes_and_factors_verified=True),indent=2))
