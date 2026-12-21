"""Hits per bar on steps 1 and 2 (BD probe 0:1:2) and their peaks: perstep.py WAV ONSETS [BPM]"""
import sys, wave, struct
w = wave.open(sys.argv[1]); r = w.getframerate(); ch = w.getnchannels(); raw = w.readframes(w.getnframes())
m = struct.unpack('<%dh' % (len(raw) // 2), raw)[::ch]
t = [float(x) for x in open(sys.argv[2])]; bpm = float(sys.argv[3]) if len(sys.argv) > 3 else 127
step = 60 / bpm / 4; bar = 16 * step; t0 = t[0]; rows = {}
for x in t:
    ph = ((x - t0) % bar) / step; b = int((x - t0 + step / 2) // bar) + 1
    k = 's1' if min(ph, 16 - ph) < 0.5 else ('s2' if 0.5 <= ph < 2 else '?')
    a = int(x * r); rows.setdefault(b, {})[k] = max(abs(v) for v in m[a:a + int(0.03 * r)])
print(' '.join('bar%d:%s' % (b, '/'.join(str(rows[b].get(k, '-')) for k in ('s1', 's2'))) for b in sorted(rows)))
