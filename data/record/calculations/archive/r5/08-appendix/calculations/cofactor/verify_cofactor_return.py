#!/usr/bin/env python3
"""Audit exact witnesses and campaign bookkeeping in the current cofactor return.

This does not rerun unsuccessful ECM curves. It verifies input identities,
completed-curve counts, seeds, exact positive controls and any returned factor.
The native computation's no-factor results remain computational receipts.
"""
from hashlib import sha256
import json
from math import gcd
from pathlib import Path
import ecm_campaign as campaign

root=Path(__file__).resolve().parent
ntext=(root/'C2001_residual_after_split15.txt').read_text().strip()
n=int(ntext)
digest=sha256(ntext.encode()).hexdigest()
assert digest==campaign.EXPECTED_INPUT_SHA256
assert len(ntext)==2196 and n%4==1
assert pow(2,n-1,n)!=1

# Both decisive routes work without a square-free assumption.
assert campaign.verify_decisive_certificate(9,{'kind':'inert_divisor','divisor':'3'})['inert_prime_divides']
assert campaign.verify_decisive_certificate(21,{'kind':'inert_divisor','divisor':'3'})['inert_prime_divides']
assert campaign.verify_decisive_certificate(65,{'kind':'sqrt_minus_one','root':'8'})['inert_prime_divides'] is False
assert campaign.verify_decisive_certificate(25,{'kind':'sqrt_minus_one','root':'7'})['inert_prime_divides'] is False
assert not any((x*x+1)%9==0 for x in range(9))
for bad_n,bad_cert in [(9,{'kind':'sqrt_minus_one','root':'3'}),
                       (65,{'kind':'inert_divisor','divisor':'3'})]:
    try:campaign.verify_decisive_certificate(bad_n,bad_cert)
    except AssertionError:pass
    else:raise AssertionError('Invalid certificate accepted')

controls_n=1000000007*1000000000039
out={'input_verified':True,'certificate_routes_verified':True,'moderate_bound_runs':[],
     'requested_bound_runs':[],'total_completed_moderate_bound_curves':0,
     'total_completed_requested_bound_curves':0,'factors':[]}
seen=set()
for file in sorted(root.glob('fresh_ecm_*.json')):
    j=json.loads(file.read_text())
    assert j['input_decimal_sha256']==digest
    assert len(j['curve_receipts'])==j['completed_curves']
    assert any(r['factor'] and controls_n%int(r['factor'])==0 for r in j['positive_control'])
    for r in j['curve_receipts']:
        key=(r['B1'],r['B2'],r['seed1'],r['seed2'])
        assert key not in seen;seen.add(key)
        assert (r['return_code']==0)==(r['factor'] is None)
        if r['factor']:
            d=int(r['factor']);assert 1<d<n and n%d==0
            out['factors'].append({'factor':str(d),'mod4':d%4})
    out['moderate_bound_runs'].append({'file':file.name,'completed':j['completed_curves']})
    out['total_completed_moderate_bound_curves']+=j['completed_curves']
for file in sorted(root.glob('ecm40_*.json')):
    j=json.loads(file.read_text())
    assert j['identity']['input_sha256']==digest
    assert int(j['positive_control']['factor'])==1000000007
    finished=[r for r in j['attempts'] if r.get('completed')]
    assert len({r['curve_index'] for r in finished})==len(finished)
    assert len(finished)==j['completed_curves']
    for r in j['attempts']:
        assert r['seed1']==j['identity']['seed1_start']+r['curve_index']
        assert r['seed2']==j['identity']['seed2']
        if r['completed']:
            assert r['status']=='completed' and r['process_exit_code']==0
            row=json.loads(r['stdout'])
            assert row['completed'] and row['factor']==r['factor']
            if r['factor']:
                d=int(r['factor']);assert 1<d<n and n%d==0
                out['factors'].append({'factor':str(d),'mod4':d%4})
        else:
            assert r['status'] in ['running','time_limit_incomplete','process_error','transport_interrupted_incomplete']
    out['requested_bound_runs'].append({'file':file.name,'completed':len(finished),
         'requested':j['requested_curves'],'statuses':[r['status'] for r in j['attempts']]})
    out['total_completed_requested_bound_curves']+=len(finished)
structured=json.loads((root/'structured_factor_search.json').read_text())
assert structured['input_sha256']==digest
assert all(1<int(r['factor'])<1000033*100000000000031 and (1000033*100000000000031)%int(r['factor'])==0 for r in structured['positive_controls'])
out['completed_arithmetic_group_searches']=[]
for row in structured['runs']:
    assert row['completed_to_B1']
    assert row['gcd_receipts'][-1]['last_prime']<=row['B1']
    assert row['status']!='no_factor_found' or all(r['gcd']=='1' for r in row['gcd_receipts'])
    out['completed_arithmetic_group_searches'].append({k:row[k] for k in ['method','B1','stage','completed_to_B1','status','factor','elapsed_seconds']})
out['unfinished_arithmetic_group_searches']=structured.get('unfinished_attempts',[])
control=json.loads((root/'verify_structured_controls.output.json').read_text())
assert control['prime_mod4']==3 and int(control['input'])%int(control['factor'])==0
assert control['factor']==str(control['inert_prime'])
out['gaussian_p_plus_one_inert_positive_control_verified']=True
out['scope']='Exact input and witness validation plus receipt audit. No failure is promoted to a splitting theorem.'
(root/'verify_cofactor_return.output.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
