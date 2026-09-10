import subprocess, sys
sys.path.insert(0, 'src')
from prime_radiant.schema import CANONICAL_STATE_VARIABLE_NAMES as C
for n in sorted(C):
    out = subprocess.run(['grep', '-rl', '--include=*.md', n, 'research/'], capture_output=True, text=True).stdout.split()
    out = [o for o in out if 'PROGRESS' not in o]
    counts = []
    for f in out:
        c = int(subprocess.run(['grep', '-c', n, f], capture_output=True, text=True).stdout.strip() or 0)
        counts.append((c, f))
    counts.sort(reverse=True)
    print(f"{n}: {len(out)} files; top: {counts[:5]}")
