"""Run the appendix calculations on a disposable copy of the published inputs."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
JOBS = {
    "a1": [("audit_a1.py",)],
    "a2": [("a2_exact.py",), ("a2_two_adic.py", "--output", "a2_two_adic.json")],
    "a3a4": [("appendix_a3.py",), ("a4_chain.py",), ("a4_spectral_certificate.py",), ("direct_matrix_check.py",)],
    "cofactor": [("exact_certificate.py",), ("verify_receipts.py",)],
    "comparison": [("check_comparison.py",)],
    "meta": [("cancellation.py",)],
}


def main():
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for family, commands in JOBS.items():
            folder = work / family
            shutil.copytree(HERE / family, folder)
            for argv in commands:
                result = subprocess.run([sys.executable, *argv], cwd=folder, capture_output=True)
                if result.returncode:
                    raise SystemExit(f"{family}/{argv[0]} failed\n" + result.stderr.decode(errors="replace"))
                print(f"{family}/{argv[0]} passed", flush=True)


if __name__ == "__main__":
    main()
