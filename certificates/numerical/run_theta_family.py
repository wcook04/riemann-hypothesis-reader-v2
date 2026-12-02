#!/usr/bin/env python3
"""Run independent conductor certificates with small bounded parallelism."""
import argparse
import concurrent.futures
import hashlib
import json
import math
import subprocess
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
Q,D=18480,9239


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=3)
    parser.add_argument('--output-directory',type=Path,default=HERE/'theta_family')
    args=parser.parse_args()
    started=time.monotonic()
    out=args.output_directory.resolve()
    out.mkdir(parents=True,exist_ok=True)
    source=HERE/'batch_theta_contour.py'
    digest=hashlib.sha256(source.read_bytes()).hexdigest()
    conductors=[f for f in range(1,Q+1) if Q%f==0 and f%4!=2]
    assert len(conductors)==64
    def worker(f):
        output=out/f'conductor_{f:05}.json'
        if output.exists():
            data=json.loads(output.read_text())
            assert data['source_sha256']==digest
            return {'f':f,'status':'resumed','characters':data['certified_characters'],
                    'orbits':data['conjugacy_orbits'],'seconds':data['elapsed_seconds']}
        command=[sys.executable,str(source),'--f',str(f),'--output',str(output)]
        (out/f'conductor_{f:05}.command.json').write_text(json.dumps(command)+'\n')
        with (out/f'conductor_{f:05}.output.txt').open('w') as log:
            process=subprocess.run(command,cwd=HERE,stdout=log,stderr=subprocess.STDOUT)
        if process.returncode:
            return {'f':f,'status':'failed','returncode':process.returncode}
        data=json.loads(output.read_text())
        assert data['source_sha256']==digest
        return {'f':f,'status':'complete','characters':data['certified_characters'],
                'orbits':data['conjugacy_orbits'],'seconds':data['elapsed_seconds']}
    receipts=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures={pool.submit(worker,f):f for f in sorted(conductors,reverse=True)}
        for future in concurrent.futures.as_completed(futures):
            result=future.result()
            receipts.append(result)
            print(json.dumps(result),flush=True)
            status={'schema':'rubinstein-theta-family-progress/1',
                    'conductors_requested':64,'conductors_finished':len(receipts),
                    'characters_certified':sum(r.get('characters',0) for r in receipts),
                    'orbits_certified':sum(r.get('orbits',0) for r in receipts),
                    'elapsed_seconds':time.monotonic()-started,'receipts':sorted(receipts,key=lambda r:r['f'])}
            (out/'progress.json').write_text(json.dumps(status,indent=2)+'\n')
    assert all(r['status']!='failed' for r in receipts),receipts
    assert sum(r['characters'] for r in receipts)==3840
    assert sum(r['orbits'] for r in receipts)==1952
    print('ALL 3840 TWISTS CERTIFIED, 1952 CONJUGATION ORBITS',flush=True)


if __name__=='__main__':
    main()
