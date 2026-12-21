"""Changed byte ranges between two decoded MAIN_OS sections (fwinfo -o): imgdiff.py A.bin B.bin [BASE]."""
import sys
a, b = open(sys.argv[1], 'rb').read(), open(sys.argv[2], 'rb').read()
base = int(sys.argv[3], 16) if len(sys.argv) > 3 else 0x40000400
n = min(len(a), len(b)); runs = []; i = 0
while i < n:
    if a[i] != b[i]:
        j = i
        while j < n and (a[j] != b[j] or (j + 1 < n and a[j + 1] != b[j + 1])):
            j += 1
        runs.append((i, j)); i = j
    else:
        i += 1
for s, e in runs:
    print('0x%08x len %d' % (base + s, e - s))
print('%d ranges; length %d -> %d (%+d at 0x%08x)' % (len(runs), len(a), len(b), len(b) - len(a), base + n))
