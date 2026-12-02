#!/usr/bin/env python3
"""Bounded native FLINT ECM with durable per-curve receipts and a positive control.

Example: python3 ecm_campaign.py R101.txt --b1 3000000 --b2 300000000 \
  --curves 1 --seed 202612016001 --curve-timeout 1200 --output ecm_R101_high.json
Each numerical input is the stripped base-10 string. No failed curve excludes factors.
A timeout is recorded as incomplete and never counted among completed curves.
"""
import argparse,ctypes as C,hashlib,json,platform,subprocess,sys,time
from pathlib import Path
import flint
sys.set_int_max_str_digits(0)

def native_curve(data,b1,b2,seed1,seed2):
    libpath=next((Path(flint.__file__).parent.parent/'python_flint.libs').glob('libflint*.so*'))
    lib=C.CDLL(str(libpath));P=C.POINTER(C.c_long);Z=C.c_long*1
    for name in ['fmpz_init','fmpz_clear']:getattr(lib,name).argtypes=[P]
    lib.fmpz_set_str.argtypes=[P,C.c_char_p,C.c_int];lib.fmpz_set_str.restype=C.c_int
    lib.fmpz_get_str.argtypes=[C.c_void_p,C.c_int,P];lib.fmpz_get_str.restype=C.c_void_p
    lib.flint_free.argtypes=[C.c_void_p]
    lib.flint_rand_alloc.restype=C.c_void_p
    for name in ['flint_rand_free','flint_randinit','flint_randclear']:getattr(lib,name).argtypes=[C.c_void_p]
    lib.flint_randseed.argtypes=[C.c_void_p,C.c_ulong,C.c_ulong]
    lib.fmpz_factor_ecm.argtypes=[P,C.c_ulong,C.c_ulong,C.c_ulong,C.c_void_p,P]
    lib.fmpz_factor_ecm.restype=C.c_int
    n=Z();f=Z();lib.fmpz_init(n);lib.fmpz_init(f)
    assert lib.fmpz_set_str(n,data.encode(),10)==0
    state=lib.flint_rand_alloc();lib.flint_randinit(state);lib.flint_randseed(state,seed1,seed2)
    start=time.monotonic();rc=lib.fmpz_factor_ecm(f,1,b1,b2,state,n);elapsed=time.monotonic()-start
    fac=None
    if rc:
        raw=lib.fmpz_get_str(None,10,f);fac=C.string_at(raw).decode();lib.flint_free(raw)
    lib.flint_randclear(state);lib.flint_rand_free(state);lib.fmpz_clear(f);lib.fmpz_clear(n)
    proper=fac is not None and 1<int(fac)<int(data) and int(data)%int(fac)==0
    return dict(return_code=rc,factor=fac,proper_factor=proper,native_elapsed_seconds=elapsed)

def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--curves',type=int,default=1)
    p.add_argument('--b1',type=int,default=50000);p.add_argument('--b2',type=int,default=5000000)
    p.add_argument('--seed',type=int,default=202612016001);p.add_argument('--seed2',type=int,default=139)
    p.add_argument('--curve-timeout',type=float,default=1800);p.add_argument('--output',default='ecm.json')
    p.add_argument('--worker',action='store_true');a=p.parse_args()
    data=Path(a.input).read_text().strip();assert data.isdigit() and int(data)>3 and int(data)%2
    assert 0<a.b1<a.b2
    if a.worker:
        print(json.dumps(native_curve(data,a.b1,a.b2,a.seed,a.seed2)),flush=True);return
    libpath=next((Path(flint.__file__).parent.parent/'python_flint.libs').glob('libflint*.so*'))
    result=dict(schema='appendix-ecm-campaign/1',python=platform.python_version(),python_flint=flint.__version__,
        libflint_sha256=hashlib.sha256(libpath.read_bytes()).hexdigest(),input_file=Path(a.input).name,
        input_decimal_sha256=hashlib.sha256(data.encode()).hexdigest(),input_digits=len(data),requested_curves=a.curves,
        B1=a.b1,B2=a.b2,curve_timeout_seconds=a.curve_timeout,positive_control=[],curve_receipts=[],
        completed_curves=0,scope='An unsuccessful completed curve excludes no factor size; a timeout is incomplete.')
    out=Path(a.output)
    def save():out.write_text(json.dumps(result,indent=2)+'\n')
    control=str(1000000007*1000000000039)
    for i in range(20):
        r=native_curve(control,2000,20000,20261201000+i,137)
        r.update(seed1=20261201000+i,seed2=137,B1=2000,B2=20000,input_decimal_sha256=hashlib.sha256(control.encode()).hexdigest())
        result['positive_control'].append(r)
        if r['proper_factor']:break
    assert any(r['proper_factor'] for r in result['positive_control'])
    save();print(json.dumps({'positive_control':'passed','input':Path(a.input).name}),flush=True)
    for i in range(a.curves):
        row=dict(curve=i+1,B1=a.b1,B2=a.b2,seed1=a.seed+i,seed2=a.seed2,
            input_decimal_sha256=result['input_decimal_sha256'],status='started')
        desc=json.dumps({k:v for k,v in row.items() if k not in ['curve','status']},sort_keys=True,separators=(',',':'))
        row['curve_description_sha256']=hashlib.sha256(desc.encode()).hexdigest()
        result['curve_receipts'].append(row);save();start=time.monotonic()
        cmd=[sys.executable,__file__,a.input,'--worker','--b1',str(a.b1),'--b2',str(a.b2),'--seed',str(a.seed+i),'--seed2',str(a.seed2)]
        try:
            c=subprocess.run(cmd,capture_output=True,text=True,timeout=a.curve_timeout)
            row.update(elapsed_seconds=time.monotonic()-start,exit_code=c.returncode)
            if c.returncode==0:
                row.update(json.loads(c.stdout));row['status']='completed';result['completed_curves']+=1
            else:row.update(status='failed',stderr=c.stderr[-4000:],stdout=c.stdout[-4000:])
        except subprocess.TimeoutExpired:
            row.update(status='incomplete_timeout',elapsed_seconds=time.monotonic()-start)
        save();print(json.dumps(row),flush=True)
        if row.get('proper_factor') or row['status']!='completed':break
    result['finished']=True;save()
if __name__=='__main__':main()
