#!/usr/bin/env python3
"""Recheck static certificates, independent tables, small degrees and archived coverage.
No universal855 execution: the complete replay is described in README.md.
The original records are not overwritten. Requires Python 3 and C++17.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse, hashlib, shutil, subprocess, sys

ROOT=Path(__file__).resolve().parent
PY=sys.executable

def run(args, cwd):
    print('+', ' '.join(str(s) for s in args), flush=True)
    subprocess.run([str(a) for a in args], cwd=cwd, check=True)

def check_hashes(directory):
    for line in (directory/'SHA256SUMS').read_text().splitlines():
        digest,name=line.split(maxsplit=1)
        name=name.lstrip('*')
        actual=hashlib.sha256((directory/name).read_bytes()).hexdigest()
        if actual != digest:
            raise RuntimeError('Hash mismatch: '+name)
    print('Archived 855 hashes match.',flush=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--compiler',default='g++')
    args=ap.parse_args()
    if sys.flags.optimize:
        raise RuntimeError('Do not run with Python -O.')
    for f in ('verify_certificate.py','verify_sturm.py'):
        run([PY,f],ROOT/'computations_5_6')
    check_hashes(ROOT/'computations_855')
    with TemporaryDirectory(prefix='wirsing-quick-') as tmp:
        work=Path(tmp)/'computations_855'
        shutil.copytree(ROOT/'computations_855',work)
        run([PY,'summarize_verification.py','--require-complete'],work)
        for v in (17,50):
            run([PY,'independent_shiftcap/replay_shiftcap.py','--b','855','--vm',v,
                 '--trace',f'independent_shiftcap/trace_{v}.log',
                 '--table',f'generated/shiftcap855_{v}.h','--reference',f'supplied/shiftcap855_{v}.h',
                 '--output',f'replay_quick_{v}.json'],work)
        binpath=Path(tmp)/'small855'
        run([args.compiler,'-std=c++17','-O2','-fsanitize=signed-integer-overflow',
             '-fno-sanitize-recover=all','sources/small855.cpp','-o',binpath],work)
        stdout=subprocess.check_output([str(binpath)],cwd=work)
        if stdout!=(work/'supplied/small.log').read_bytes():
            raise RuntimeError('small855 output differs from supplied record')
        print(stdout.decode(),end='')
    print('Quick verification passed. Universal runs: archived coverage only; not replayed.')
if __name__=='__main__': main()
