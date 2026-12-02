#!/usr/bin/env python3
"""Reproduce the full finite-range certificate. Requires g++ and python-flint.

Run from any directory: python3 /path/to/calculations/run_grid.py
The inherited constant is re-summed and checked; its L-function evaluations
are not recomputed by this command. Its original evaluator is included.
"""
import hashlib
import json
import platform
import subprocess
import sys
import tempfile
from pathlib import Path
import flint

HERE=Path(__file__).resolve().parent
commands=[]

def command(argv,output):
    commands.append([str(x) for x in argv])
    with (HERE/output).open('w') as f:
        subprocess.run([str(x) for x in argv],cwd=HERE,stdout=f,stderr=subprocess.STDOUT,check=True)

def main():
    command([sys.executable,'generate_inputs.py'],'generate_inputs.output.txt')
    options=['-O3','-std=c++17','-fno-fast-math','-ffp-contract=off','-Wall','-Wextra']
    with tempfile.TemporaryDirectory(prefix='rubinstein-r6-grid-') as d:
        binary=Path(d)/'grid'
        binary2=Path(d)/'grid-independent'
        command(['g++',*options,'progression_grid.cpp','-o',binary],'compile_grid.output.txt')
        command([binary,'cutoffs.txt','progression_grid.raw.tsv'],'progression_grid.run.log')
        command(['g++',*options,'-DSIEVE_ALL_MULTIPLES','-DBLOCK_BITS=22','progression_grid.cpp','-o',binary2],'compile_grid_independent.output.txt')
        command([binary2,'cutoffs.txt','progression_grid.independent.tsv'],'progression_grid.independent.log')
        assert (HERE/'progression_grid.raw.tsv').read_bytes()==(HERE/'progression_grid.independent.tsv').read_bytes()
        command([binary,'--log-values','log_check_integers.txt'],'log_check_values.tsv')
    command([sys.executable,'check_log_error.py'],'check_log_error.output.txt')
    command([sys.executable,'inherited_constant/verify_constant_ledger.py'],'verify_constant_ledger.rerun.txt')
    command([sys.executable,'certify_grid.py'],'certify_grid.output.txt')
    receipt={
      'status':'passed','Python':platform.python_version(),'python_flint':flint.__version__,
      'compiler':subprocess.check_output(['g++','--version'],text=True).splitlines()[0],
      'independent_sieve_outputs_byte_identical':True,
      'command_template':'python3 calculations/run_grid.py',
      'complete_constant_recomputed':False,
      'constant_ledger_reverified':True,
      'commands_executed':commands,
      'results_sha256':{f:hashlib.sha256((HERE/f).read_bytes()).hexdigest() for f in [
        'progression_grid.raw.tsv','progression_grid.independent.tsv','log_error_certificate.json',
        'dense_remainder_grid.output.json','continuous_interval_certificate.json']},
    }
    (HERE/'RUN_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
