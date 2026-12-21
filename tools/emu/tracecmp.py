"""Compare two DTEMU_FRAME_TRACE logs after aligning their first change: tracecmp.py A.trace B.trace"""
import sys
def load(p):
    out = [l.split() for l in open(p) if l.startswith('frame')]
    out = [(int(f[1]), ' '.join(f[2:])) for f in out][1:]
    return [(f - out[0][0], v) for f, v in out]
a, b = load(sys.argv[1]), load(sys.argv[2])
values = [x[1] for x in a] == [y[1] for y in b]
lag = max((abs(x[0] - y[0]) for x, y in zip(a, b)), default=0)
print('%d / %d changes; values %s; largest frame offset %d (%.3f ms at 48 kHz)'
      % (len(a), len(b), 'identical' if values else 'DIFFERENT', lag, lag / 48))
