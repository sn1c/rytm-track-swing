#!/usr/bin/env python3
"""Compare two runs' onsets (swingtest.py --onsets): the same count, and each
onset at the same time after the run's first one, within --tol (default
0.1 ms, a sixth of an audio block).

    tools/samehits.py A.txt B.txt [--tol 0.0001]
"""
import argparse
import sys


def load(path):
    with open(path) as f:
        t = [float(x) for x in f if x.strip()]
    return [x - t[0] for x in t] if t else []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('a')
    ap.add_argument('b')
    ap.add_argument('--tol', type=float, default=0.0001)
    a = ap.parse_args()
    x, y = load(a.a), load(a.b)
    n = min(len(x), len(y))
    worst = max((abs(x[i] - y[i]) for i in range(n)), default=0.0)
    same = len(x) == len(y) and worst <= a.tol
    print('%d / %d onsets, largest difference %.3f ms: %s'
          % (len(x), len(y), worst * 1e3, 'SAME' if same else 'DIFFERENT'))
    if not same:
        for i in range(n):
            if abs(x[i] - y[i]) > a.tol:
                print('  first at onset %d: %.3f ms against %.3f ms' % (i, x[i] * 1e3, y[i] * 1e3))
                break
    sys.exit(0 if same else 1)


if __name__ == '__main__':
    main()
