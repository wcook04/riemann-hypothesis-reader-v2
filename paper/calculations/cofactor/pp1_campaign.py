#!/usr/bin/env python3
"""Williams p+1/p-1 smoothness trials, with explicit Lucas parameters.
Usage: python3 pp1_campaign.py INPUT --output FILE --b1 50000 --b2-sqrt 2236
The official FLINT API uses the square root of the stage-two bound.
"""
import argparse,ctypes as C,hashlib,json,subprocess,sys,time
from pathlib import Path
import flint
sys.set_int_max_str_digits(0)
def run(data,b1,b2s,c):
 path=next((Path(flint.__file__).parent.parent/'python_flint.libs').glob('libflint*.so*'));lib=C.CDLL(str(path));P=C.POINTER(C.c_long);Z=C.c_long*1
 lib.fmpz_init.argtypes=[P];lib.fmpz_clear.argtypes=[P];lib.fmpz_set_str.argtypes=[P,C.c_char_p,C.c_int]
 lib.fmpz_get_str.argtypes=[C.c_void_p,C.c_int,P];lib.fmpz_get_str.restype=C.c_void_p;lib.flint_free.argtypes=[C.c_void_p]
 lib.fmpz_factor_pp1.argtypes=[P,P,C.c_ulong,C.c_ulong,C.c_ulong];lib.fmpz_factor_pp1.restype=C.c_int
 n=Z();f=Z();lib.fmpz_init(n);lib.fmpz_init(f);assert lib.fmpz_set_str(n,data.encode(),10)==0
 t=time.monotonic();rc=lib.fmpz_factor_pp1(f,n,b1,b2s,c);elapsed=time.monotonic()-t;fac=None
 if rc:
  st=lib.fmpz_get_str(None,10,f);fac=C.string_at(st).decode();lib.flint_free(st)
 lib.fmpz_clear(f);lib.fmpz_clear(n)
 return dict(return_code=rc,factor=fac,proper_factor=fac is not None and 1<int(fac)<int(data)and int(data)%int(fac)==0,native_seconds=elapsed)
def main():
 p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--output',default='pp1.json');p.add_argument('--b1',type=int,default=50000);p.add_argument('--b2-sqrt',type=int,default=2236);p.add_argument('--c',type=int,default=3);p.add_argument('--worker',action='store_true');p.add_argument('--timeout',type=float,default=240);a=p.parse_args()
 data=Path(a.input).read_text().strip()
 if a.worker:print(json.dumps(run(data,a.b1,a.b2_sqrt,a.c)),flush=True);return
 control=str(1000000007*1000000000039);test=run(control,20000,2000,3);assert test['proper_factor']
 result=dict(schema='native-flint-pp1/1',input=Path(a.input).name,input_decimal_sha256=hashlib.sha256(data.encode()).hexdigest(),input_digits=len(data),positive_control=test,B1=a.b1,B2_sqrt=a.b2_sqrt,trials=[],scope='An unsuccessful p+1 search gives no factor-size exclusion.')
 out=Path(a.output);out.write_text(json.dumps(result,indent=2)+'\n')
 for c in[3,4,5,6]:
  row=dict(c=c,status='started');result['trials'].append(row);out.write_text(json.dumps(result,indent=2)+'\n');t=time.monotonic()
  cmd=[sys.executable,__file__,a.input,'--worker','--b1',str(a.b1),'--b2-sqrt',str(a.b2_sqrt),'--c',str(c)]
  try:
   x=subprocess.run(cmd,capture_output=True,text=True,timeout=a.timeout);row['seconds']=time.monotonic()-t
   if x.returncode==0:row.update(json.loads(x.stdout));row['status']='completed'
   else:row.update(status='failed',exit_code=x.returncode,stderr=x.stderr[-1000:])
  except subprocess.TimeoutExpired:row.update(status='incomplete_timeout',seconds=time.monotonic()-t)
  out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(row),flush=True)
  if row.get('proper_factor')or row['status']!='completed':break
if __name__=='__main__':main()
