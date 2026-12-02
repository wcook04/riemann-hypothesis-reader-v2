#!/usr/bin/env python3
"""Rigorous simultaneous zero counts for twists of primitive conductor f.

Completed L-functions are sampled on |s-1|=17/16 by the theta
functional equation and a character DFT. A Cauchy coefficient bound on
|s-1|=6 controls both DFT aliasing and the discarded Taylor tail.
Every contour segment is interval-enclosed. See BATCH-THETA-CONTOUR.md.

Run: python3 batch_theta_contour.py --f 44 --output batch_theta_44.json
"""
import argparse
import base64
import hashlib
import json
import math
import time
import zlib
from pathlib import Path

import flint
from flint import acb,acb_poly,arb,ctx

from certify_constant import (D, Q, group_data,positive_dft,
                              primitive_root_numbers,ball_json,ball_read)


def encode(z):
    z=acb(z)
    return {'real':z.real.str(40,more=True),'imag':z.imag.str(40,more=True)}


def theta_circle(f,s,dims,lookup,primitives,roots,quadratic,cutoff):
    q=f*D
    c=arb.pi()/q
    N=math.ceil(math.sqrt(cutoff*q/math.pi))
    while not c*N*N>=cutoff:
        N+=1
    assert c*N*N>=1 and 2*c*N*N>=1
    parities={1-ch.parity() for ch in primitives}
    size=math.prod(dims)
    A={a:[acb(0) for _ in range(size)] for a in parities}
    B={a:[acb(0) for _ in range(size)] for a in parities}
    bA={a:(s+a)/2 for a in parities}
    bB={a:(1-s+a)/2 for a in parities}
    for a in parities:
        assert bA[a].real<2 and bB[a].real<2
    used=0
    for n in range(1,N+1):
        index=lookup.get(n%f if f>1 else 0)
        if index is None:
            continue
        weight=quadratic[n%D]
        if not weight:
            continue
        used+=1
        x=c*n*n
        logx=x.log()
        xc=acb(x)
        for a in parities:
            wa=weight*(n if a else 1)
            ia=xc.gamma_upper(bA[a])*(-bA[a]*logx).exp()
            ib=xc.gamma_upper(bB[a])*(-bB[a]*logx).exp()
            A[a][index]+=wa*ia
            B[a][index]+=wa*ib
    AA={a:positive_dft(A[a],dims) for a in parities}
    BB={a:positive_dft(B[a],dims) for a in parities}
    # For Re b <= 2 and x >= 1, |I_b(x)| <= 2 exp(-x).
    # Each half-tail is at most exp(-c N^2)/c.
    tail=(-c*N*N).exp()/c
    err=acb(arb(0,tail),arb(0,tail))
    by_number={ch.number():ch for ch in primitives}
    values={}
    for ch in primitives:
        a=1-ch.parity()
        conjugate=by_number[pow(ch.number(),-1,f) if f>1 else 1]
        eps=roots[ch.index()]
        if f>1:
            eps*=ch((-D)%f)
        values[ch.number()]=AA[a][ch.index()]+err+eps*(BB[a][conjugate.index()]+err)
    return values,{'N':N,'used_n':used,'c_N_squared':str(c*N*N),
                   'completed_half_tail':tail.str(50,more=True)}


def contour(polynomial,error):
    corners=[acb(arb(3)/4,-1),acb(arb(5)/4,-1),
             acb(arb(5)/4,1),acb(arb(3)/4,1)]
    accepted=[]
    phase=arb(0)
    failures=0
    minimum=None
    def inspect(a,b,edge,cell=0,depth=0):
        nonlocal phase,failures,minimum
        mid=(a+b)/2
        half=(b-a)/2
        box=acb(arb(mid.real,abs(half.real)),arb(mid.imag,abs(half.imag)))
        pa,pb=polynomial(a-1),polynomial(b-1)
        # Translate exactly before inserting the interval. This encloses
        # the same polynomial while retaining cancellation in its local
        # Taylor coefficients, rather than bounding each global monomial.
        shifted=polynomial(acb_poly([mid-1,1]))
        image=shifted(box-mid)
        relative=image/pa
        lower=abs(image).lower()
        if lower>error and relative.real>0:
            increment=(pb/pa).arg()
            phase+=increment
            accepted.append([edge,cell,depth])
            if minimum is None or lower<minimum:
                minimum=lower
        else:
            failures+=1
            if depth>=24:
                raise RuntimeError('Contour subdivision did not certify nonvanishing.')
            inspect(a,mid,edge,2*cell,depth+1)
            inspect(mid,b,edge,2*cell+1,depth+1)
    for k in range(4):
        inspect(corners[k],corners[(k+1)%4],k)
    winding=phase/(2*arb.pi())
    zero_count=winding.unique_fmpz()
    assert zero_count is not None
    return {'zero_count':int(zero_count),'winding':winding.str(60,more=True),
            'segments':accepted,'subdivisions':failures,
            'minimum_segment_modulus':minimum.str(50,more=True),
            'segment_encoding':'[edge,cell,depth] denotes t in [cell/2^depth,(cell+1)/2^depth] on the indicated counterclockwise rectangle edge'}


def run(args):
    started=time.monotonic()
    ctx.prec=args.precision
    f=args.f
    q=f*D
    assert Q%f==0 and args.samples%2==0
    dims,by_index,lookup,primitives=group_data(f)
    roots=primitive_root_numbers(f,dims,by_index,primitives)
    quadratic=[0]+[1 if pow(n,(D-1)//2,D)==1 else -1 for n in range(1,D)]
    r=arb(17)/16
    outer=arb(6)
    rho=arb(17).sqrt()/4
    assert rho<r<outer
    N=args.samples
    u,t=r/outer,rho/outer
    # On |s-1|<=6, both theta half-integrals have Re(b)<=4.
    # I_b(x)<=Gamma(4)/x^4=6/x^4 and n^a<=n give
    # |Lambda|<=12(q/pi)^4 zeta(7)<14(q/pi)^4.
    majorant=14*(arb(q)/arb.pi())**4
    alias=majorant*(u**N/(1-u**N))/(1-t)
    truncation=majorant*t**N/(1-t)
    error=alias+truncation
    values={ch.number():[None]*N for ch in primitives}
    meta=[]
    for j in range(N//2+1):
        root=(acb(0,arb(2*j)/N)*arb.pi()).exp()
        s=1+r*root
        vals,receipt=theta_circle(f,s,dims,lookup,primitives,roots,quadratic,args.cutoff)
        for ch in primitives:
            number=ch.number()
            values[number][j]=vals[number]
            if j not in (0,N//2):
                bar_number=pow(number,-1,f) if f>1 else 1
                values[bar_number][N-j]=vals[number].conjugate()
        meta.append({'sample_index':j,'s':encode(s),**receipt})
        print(f'f={f} sample={j+1}/{N//2+1} elapsed={time.monotonic()-started:.2f}',flush=True)
    representatives=[ch for ch in primitives if ch.number()<=(pow(ch.number(),-1,f) if f>1 else 1)]
    results=[]
    ledger_path=Path(__file__).resolve().parent/'constant_certificate'/f'conductor_{f:05}.json'
    ledger=json.loads(ledger_path.read_text())
    ledger_rows={row['conrey_number']:row for row in ledger['rows']}
    for ch in representatives:
        number=ch.number()
        assert all(v is not None for v in values[number])
        transform=acb.dft(values[number])
        coeffs=[transform[k]/(N*r**k) for k in range(N)]
        polynomial=acb_poly(coeffs)
        # Independent centring computation supplies a check at s=1.
        parity=1-ch.parity()
        L1=ball_read(ledger_rows[number]['twisted_L_at_1'])
        lambda1=L1*(arb(q)/arb.pi())**(arb(1+parity)/2)*arb((1+parity)/2).gamma()
        difference=abs(polynomial(0)-lambda1)
        assert (polynomial(0)+acb(arb(0,error),arb(0,error))).overlaps(lambda1)
        result=contour(polynomial,error)
        result.update({'f':f,'primitive_twist_conductor':q,
                       'inducing_conrey_number':number,
                       'conjugate_inducing_conrey_number':pow(number,-1,f) if f>1 else 1,
                       'twist_parity':parity,'order_of_inducing_character':ch.order(),
                       'coefficients':[encode(z) for z in coeffs],
                       'circle_values':[encode(z) for z in values[number]],
                       'independent_value_at_one_difference_bound':difference.str(50,more=True),
                       'independent_value_at_one_overlap_with_error':True})
        result['segment_count']=len(result['segments'])
        raw=json.dumps(result.pop('segments'),separators=(',',':')).encode()
        result['segments_zlib_base64']=base64.b64encode(zlib.compress(raw,9)).decode('ascii')
        result['segments_uncompressed_sha256']=hashlib.sha256(raw).hexdigest()
        results.append(result)
        print(f'f={f} character={number} zeros={result["zero_count"]} segments={result["segment_count"]} elapsed={time.monotonic()-started:.2f}',flush=True)
    out={
        'schema':'rubinstein-batched-theta-contour/1',
        'Q':Q,'d':D,'inducing_conductor':f,'primitive_twist_conductor':q,
        'primitive_characters':len(primitives),'conjugacy_orbits':len(representatives),
        'precision_bits':ctx.prec,'samples':N,'circle_radius':'17/16','outer_cauchy_radius':6,
        'rectangle':{'real':['3/4','5/4'],'imag':[-1,1]},
        'completed_L_majorant':majorant.str(60,more=True),
        'alias_error':alias.str(60,more=True),'taylor_tail':truncation.str(60,more=True),
        'uniform_approximation_error':error.str(60,more=True),
        'gaussian_cutoff':args.cutoff,'sample_metadata':meta,'results':results,
        'all_zero_counts_zero':all(x['zero_count']==0 for x in results),
        'certified_characters':sum(1 if x['inducing_conrey_number']==x['conjugate_inducing_conrey_number'] else 2 for x in results if x['zero_count']==0),
        'elapsed_seconds':time.monotonic()-started,
        'python_flint':flint.__version__,'FLINT':flint.__FLINT_VERSION__,
        'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'character_transform_source_sha256':hashlib.sha256((Path(__file__).resolve().parent/'certify_constant.py').read_bytes()).hexdigest(),
        'scope':'The primitive characters of this one inducing conductor only. Extra Euler factors are nonzero in Re(s)>0. All-family nonvanishing requires all inducing conductors.',
    }
    args.output.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k not in ('results','sample_metadata')},indent=2),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--f',type=int,default=44)
    parser.add_argument('--samples',type=int,default=48)
    parser.add_argument('--precision',type=int,default=96)
    parser.add_argument('--cutoff',type=int,default=40)
    parser.add_argument('--output',type=Path,required=True)
    run(parser.parse_args())
