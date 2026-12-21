"""Decoded differences of two Rytm pattern SysEx dumps: dumpdiff.py A.syx B.syx"""
import sys
def dec(p):
    d = open(p, 'rb').read(); body = d[d.index(0xF0) + 10:d.index(0xF7) - 4]; out = bytearray()
    for i in range(0, len(body), 8):
        top = body[i]
        for k, c in enumerate(body[i + 1:i + 8]):
            out.append(c | (0x80 if top & (0x40 >> k) else 0))
    return bytes(out)
a, b = dec(sys.argv[1]), dec(sys.argv[2]); print('decoded', len(a), len(b))
d = [i for i in range(min(len(a), len(b))) if a[i] != b[i]]
runs = []
for i in d:
    if runs and i - runs[-1][1] <= 4: runs[-1][1] = i
    else: runs.append([i, i])
for s, e in runs[:40]:
    print('0x%05x..0x%05x  %s  ->  %s' % (s, e, a[s:e + 1].hex(), b[s:e + 1].hex()))
print(len(d), 'bytes differ in', len(runs), 'runs')
