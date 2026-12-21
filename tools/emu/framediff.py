"""Frame words whose own changes differ between two full-frame traces: framediff.py A.trace B.trace"""
import sys, collections
def changes(p):
    d = collections.defaultdict(list); last = {}
    for l in open(p):
        if not l.startswith('frame'): continue
        f = l.split(); fr = int(f[1])
        for kv in f[2:]:
            k, v = kv.split(':'); k = int(k)
            if last.get(k) != v: d[k].append((fr, v)); last[k] = v
    return d
a, b = changes(sys.argv[1]), changes(sys.argv[2])
diff = [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
print('words that differ:', diff)
for k in diff[:8]:
    print('+%d  A: %d changes %s ...  B: %d changes %s ...' % (k, len(a.get(k, [])), a.get(k, [])[:3], len(b.get(k, [])), b.get(k, [])[:3]))
