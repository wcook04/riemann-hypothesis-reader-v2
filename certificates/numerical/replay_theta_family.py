#!/usr/bin/env python3
"""Independent 256-bit replay of exported theta/DFT contour certificates.

This does not import the generator and does not reevaluate theta sums.
It reconstructs Fourier coefficients from the exported circle-value balls,
unites them with the exported coefficient balls, recomputes the analytic
error, verifies exact dyadic boundary coverage, and repeats all interval
nonvanishing and winding tests.

Run one pilot:
  python3 replay_theta_family.py --file batch_theta_44_shifted.json
Run the complete family:
  python3 replay_theta_family.py --directory theta_family
"""
import argparse
import base64
from collections import Counter
from fractions import Fraction
import hashlib
import json
import math
import re
import time
from pathlib import Path
import zlib

import flint
from flint import acb,acb_poly,arb,ctx,dirichlet_char,fmpz

Q,D=18480,9239
HERE=Path(__file__).resolve().parent


def read_complex(v):
    return acb(arb(v['real']),arb(v['imag']))


def primitive_representatives(f):
    numbers=[1] if f==1 else [n for n in range(1,f) if math.gcd(n,f)==1]
    characters={n:dirichlet_char(f,n) for n in numbers
                if dirichlet_char(f,n).conductor()==f}
    reps={n for n in characters if n<=(pow(n,-1,f) if f>1 else 1)}
    return characters,reps


def replay(path):
    start=time.monotonic()
    data=json.loads(path.read_text())
    assert data['schema']=='rubinstein-batched-theta-contour/1'
    assert data['source_sha256']==hashlib.sha256((HERE/'batch_theta_contour.py').read_bytes()).hexdigest()
    assert data['character_transform_source_sha256']==hashlib.sha256((HERE/'certify_constant.py').read_bytes()).hexdigest()
    assert data['Q']==Q and data['d']==D
    f=data['inducing_conductor']
    q=f*D
    assert Q%f==0 and math.gcd(f,D)==1
    assert data['primitive_twist_conductor']==q
    assert data['samples']==48 and data['circle_radius']=='17/16'
    assert data['outer_cauchy_radius']==6 and data['gaussian_cutoff']==40
    assert data['rectangle']=={'real':['3/4','5/4'],'imag':[-1,1]}
    characters,expected=primitive_representatives(f)
    observed={v['inducing_conrey_number'] for v in data['results']}
    assert len(observed)==len(data['results']) and observed==expected
    assert len(characters)==data['primitive_characters']
    assert len(expected)==data['conjugacy_orbits']

    r=arb(17)/16
    outer=arb(6)
    rho=arb(17).sqrt()/4
    majorant=14*(arb(q)/arb.pi())**4
    u,t=r/outer,rho/outer
    analytic_error=majorant*(u**48/(1-u**48)+t**48)/(1-t)
    assert analytic_error.overlaps(arb(data['uniform_approximation_error']))
    assert len(data['sample_metadata'])==25
    for j,m in enumerate(data['sample_metadata']):
        assert m['sample_index']==j
        expected_sample=1+r*(acb(0,arb(2*j)/48)*arb.pi()).exp()
        assert read_complex(m['s']).contains(expected_sample)
        truncation_index=m['N']
        assert isinstance(truncation_index,int) and truncation_index>0
        assert arb.pi()/q*truncation_index**2>=40
        assert 2*arb.pi()/q*truncation_index**2>=1

    vertices=[acb(arb(3)/4,-1),acb(arb(5)/4,-1),
              acb(arb(5)/4,1),acb(arb(3)/4,1)]
    orbit_receipts=[]
    for item in data['results']:
        number=item['inducing_conrey_number']
        conjugate=pow(number,-1,f) if f>1 else 1
        ch=characters[number]
        assert item['f']==f and item['primitive_twist_conductor']==q
        assert item['conjugate_inducing_conrey_number']==conjugate
        assert item['twist_parity']==1-ch.parity()
        assert item['order_of_inducing_character']==ch.order()
        assert len(item['circle_values'])==len(item['coefficients'])==48
        values=[read_complex(v) for v in item['circle_values']]
        transform=acb.dft(values)
        recomputed=[transform[k]/(48*r**k) for k in range(48)]
        stored=[read_complex(v) for v in item['coefficients']]
        assert all(a.overlaps(b) for a,b in zip(stored,recomputed))
        # The union retains both independently constructed enclosures.
        polynomial=acb_poly([a.union(b) for a,b in zip(stored,recomputed)])
        raw=zlib.decompress(base64.b64decode(item['segments_zlib_base64'],validate=True))
        assert hashlib.sha256(raw).hexdigest()==item['segments_uncompressed_sha256']
        segments=json.loads(raw)
        assert len(segments)==item['segment_count']
        phase=arb(0)
        covered=[Fraction(0) for _ in range(4)]
        previous_edge=0
        minimum=None
        for edge,cell,depth in segments:
            assert all(isinstance(n,int) for n in (edge,cell,depth))
            assert 0<=edge<4 and 0<=depth<=24 and 0<=cell<2**depth
            assert edge in (previous_edge,previous_edge+1)
            if edge!=previous_edge:
                assert covered[previous_edge]==1
                previous_edge=edge
            a_t,b_t=Fraction(cell,2**depth),Fraction(cell+1,2**depth)
            assert a_t==covered[edge]
            covered[edge]=b_t
            direction=vertices[(edge+1)%4]-vertices[edge]
            a=vertices[edge]+direction*arb(cell)/(2**depth)
            b=vertices[edge]+direction*arb(cell+1)/(2**depth)
            midpoint=(a+b)/2
            half=(b-a)/2
            local_box=acb(arb(0,abs(half.real)),arb(0,abs(half.imag)))
            shifted=polynomial(acb_poly([midpoint-1,1]))
            image=shifted(local_box)
            pa,pb=polynomial(a-1),polynomial(b-1)
            lower=abs(image).lower()
            assert lower>analytic_error,(f,number,edge,cell,depth,'modulus')
            assert (image/pa).real>0,(f,number,edge,cell,depth,'half-plane')
            phase+=(pb/pa).arg()
            if minimum is None or lower<minimum:
                minimum=lower
        assert covered==[1,1,1,1] and previous_edge==3
        winding=phase/(2*arb.pi())
        integer=winding.unique_fmpz()
        assert integer is not None and int(integer)==item['zero_count']==0
        orbit_receipts.append({'f':f,'inducing_conrey_number':number,
                               'conjugate_inducing_conrey_number':conjugate,
                               'characters':1 if number==conjugate else 2,
                               'zero_count':0,'segments_rechecked':len(segments),
                               'winding_enclosure':winding.str(55,more=True),
                               'minimum_modulus_bound':minimum.str(55,more=True),
                               'margin_over_analytic_error':(minimum/analytic_error).str(40,more=True)})
    assert sum(x['characters'] for x in orbit_receipts)==len(characters)
    return {'f':f,'primitive_twist_conductor':q,'characters':len(characters),
            'orbits':len(expected),'source_certificate_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'segments_rechecked':sum(x['segments_rechecked'] for x in orbit_receipts),
            'uniform_analytic_error':analytic_error.str(55,more=True),
            'all_passed':True,'elapsed_seconds':time.monotonic()-start,
            'orbit_receipts':orbit_receipts}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--file',type=Path)
    group.add_argument('--directory',type=Path)
    parser.add_argument('--output',type=Path,default=Path('replay_theta_family.output.json'))
    args=parser.parse_args()
    ctx.prec=256
    started=time.monotonic()
    assert fmpz(D).is_prime() and D%Q==9239
    assert all(pow(p,(D-1)//2,D)==1 for p in (2,3,5,7,11))
    if args.file:
        files=[args.file]
    else:
        files=sorted(p for p in args.directory.glob('conductor_*.json')
                     if re.fullmatch(r'conductor_\d{5}\.json',p.name))
        assert {int(p.stem.split('_')[1]) for p in files}=={f for f in range(1,Q+1) if Q%f==0 and f%4!=2}
    receipts=[]
    for file in files:
        row=replay(file)
        receipts.append(row)
        print(json.dumps({k:v for k,v in row.items() if k!='orbit_receipts'}),flush=True)
    full=args.directory is not None
    counts={r['f']:r['characters'] for r in receipts}
    if full:
        # A second enumeration at modulus Q checks the inducing-conductor counts.
        at_modulus_Q=Counter(dirichlet_char(Q,n).conductor() for n in range(1,Q) if math.gcd(n,Q)==1)
        assert dict(at_modulus_Q)==counts
        assert sum(counts.values())==3840
        assert sum(r['orbits'] for r in receipts)==1952
    result={
        'schema':'rubinstein-theta-family-independent-replay/1',
        'full_family':full,'Q':Q,'d':D,'beta':'3/4','H':1,
        'primitive_conductors':len(receipts),
        'characters':sum(r['characters'] for r in receipts),
        'orbits':sum(r['orbits'] for r in receipts),
        'segments_rechecked':sum(r['segments_rechecked'] for r in receipts),
        'all_zero_counts_zero':True,'exact_dyadic_partitions_checked':True,
        'circle_DFT_recomputed':True,'exported_coefficients_reloaded':True,
        'primitive_coverage_independently_enumerated':True,
        'precision_bits':ctx.prec,'python_flint':flint.__version__,'FLINT':flint.__FLINT_VERSION__,
        'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'elapsed_seconds':time.monotonic()-started,'conductors':receipts,
        'scope':'Replay uses exported interval enclosures of circle values. Their relation to the completed L-functions is established by the separately executed generator and the analytic theta-tail proof. This replay independently checks the DFT, analytic approximation error, every contour segment, exact boundary coverage, winding number and character enumeration.',
    }
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='conductors'},indent=2),flush=True)


if __name__=='__main__':
    main()
