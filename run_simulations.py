import itertools
import subprocess
import sys
from pathlib import Path
from create_csv import main as create_csv, METRICS
import re

ROOT = Path(__file__).resolve().parent
trace_files = ['A-9_new_1.5.pdf.trc', 'A-9_new_trunk1.trc', 'A-9_new_trunk2.trc', 'A-10_new_1.5_a.pdf.trc', 'Corruption2.trc']
cache_sizes = [8, 64, 256, 1024]
block_sizes = [8, 16, 64]
associativities = [1, 2, 4, 8, 16]
replacement_policies = ['RR', 'RND']

def main():
    runs = list(itertools.product(trace_files, cache_sizes, block_sizes, associativities, replacement_policies))
    failed = []
    for i, (trace, size, block, assoc, policy) in enumerate(runs, 1):
        name = f'Team_02_Sim_{trace}_{assoc}_{size}_{block}_{policy}_M#3.txt'
        existing = list(ROOT.rglob(name))
        if '--force' not in sys.argv and any(all(re.search(r'^\s*'+re.escape(label)+r'\s*\d', p.read_text(errors='replace'), re.M) for label in METRICS.values()) and re.search(r'^\s*CPI:.*?\([\d,]+(?:\s+instructions)?\)', p.read_text(errors='replace'), re.M) for p in existing):
            print(f'[{i}/{len(runs)}] Already complete: {name}', flush=True)
            continue
        print(f'[{i}/{len(runs)}] Running: {name}', flush=True)
        cmd = [sys.executable, 'main.py', '-s', str(size), '-b', str(block), '-a', str(assoc), '-r', policy, '-p', '1024', '-n', '100', '-u', '75', '-f', trace]
        result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        if result.returncode or not (ROOT/name).is_file():
            failed.append(name+'\n'+result.stdout+'\n'+result.stderr)
            print('FAILED:', name, flush=True)
    (ROOT/'simulation_failures.txt').write_text('\n\n'.join(failed))
    create_csv()
    print(f'Failed runs this session: {len(failed)}')

if __name__ == '__main__':
    main()
