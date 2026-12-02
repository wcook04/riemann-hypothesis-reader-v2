#!/usr/bin/env python3
"""Turn the certified dense grid into an enclosure for every real cutoff.

Run: python3 continuous_remainder_bound.py

On [a,b], monotonicity of Psi gives
  Psi(a)-b/phi <= Psi(t)-t/phi <= Psi(b)-a/phi.
If K bounds both endpoint magnitudes, the exact integral formula gives
  |R(y)-R(a)| <= K(1/a-1/b),   a <= y <= b.
This statement uses no numerical interpolation assumption.
"""
import hashlib
import json
from pathlib import Path

from flint import arb,ctx

HERE=Path(__file__).resolve().parent
ctx.prec=256


def main():
    source=HERE/'dense_remainder.output.json'
    data=json.loads(source.read_text())
    rows=data['rows']
    assert data['d']==9239 and data['Q']==18480 and data['phi_Q']==3840
    assert rows[0]['y']==10**8 and rows[-1]['y']==10**13
    assert len(rows)==4504 and all(a['y']<b['y'] for a,b in zip(rows,rows[1:]))
    original=json.loads((HERE/'constant_input.json').read_text())
    fresh=json.loads((HERE/'constant_certificate/summary.json').read_text())
    assert fresh['complete'] and fresh['characters_checked']==3840
    assert original['c_ball']==fresh['c_ball']
    assert hashlib.sha256((HERE/'constant_input.json').read_bytes()).hexdigest()==data['constant_source_sha256']
    assert arb(data['c_ball']).contains(arb(fresh['c_ball']['real']))
    bound=arb(23)/200
    largest=arb(0)
    worst=None
    accepted=[]
    sign_changes=[]
    for a,b in zip(rows,rows[1:]):
        aa,bb=arb(a['y']),arb(b['y'])
        pa,pb=arb(a['Psi_d']),arb(b['Psi_d'])
        assert pb>=pa or pb.overlaps(pa)
        Ra=arb(a['R_ball'])
        K=max(abs(pa-bb/3840).upper(),abs(pb-aa/3840).upper())
        error=K*(1/aa-1/bb)
        upper=bb.sqrt()*(abs(Ra).upper()+error)
        assert upper < bound,(a['y'],b['y'],str(upper))
        if upper.upper()>largest:
            largest=upper.upper()
            worst=[a['y'],b['y']]
        positive=(Ra-error)>0
        negative=(Ra+error)<0
        accepted.append({'a':a['y'],'b':b['y'],'K':K.str(40,more=True),
                         'R_variation_bound':error.str(40,more=True),
                         'sqrt_y_abs_R_upper_bound':upper.str(40,more=True),
                         'whole_interval_sign':'+' if positive else '-' if negative else 'unresolved'})
        if a['certified_sign']!=b['certified_sign']:
            sign_changes.append({'a':a['y'],'b':b['y'],
                                 'left_sign':a['certified_sign'],'right_sign':b['certified_sign'],
                                 'conclusion':'At least one real zero of R lies in the open interval, by continuity.'})
    output={
        'schema':'rubinstein-continuous-finite-range-certificate/1',
        'd':9239,'Q':18480,'phi_Q':3840,
        'claim':'For every real y in [10^8,10^13], abs(sqrt(y)*R(y)) < 23/200.',
        'strict_rational_bound':'23/200',
        'largest_interval_envelope':largest.str(60,more=True),
        'worst_interval':worst,
        'certified_intervals':len(accepted),
        'whole_positive_intervals':sum(a['whole_interval_sign']=='+' for a in accepted),
        'whole_negative_intervals':sum(a['whole_interval_sign']=='-' for a in accepted),
        'intervals_without_certified_constant_sign':sum(a['whole_interval_sign']=='unresolved' for a in accepted),
        'sign_change_brackets':sign_changes,
        'constant_freshly_recomputed':True,
        'constant_matches_supplied_ball_exactly':True,
        'dense_grid_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'precision_bits':ctx.prec,
        'intervals':accepted,
        'scope':'A finite-range computation. It gives no bound for y>10^13 and no eventual threshold. The four disjoint sign-change brackets give at least four zeros, with no assertion of uniqueness.',
    }
    (HERE/'continuous_remainder_bound.output.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:v for k,v in output.items() if k!='intervals'},indent=2))


if __name__=='__main__':
    main()
