#!/usr/bin/env python3
"""Measure sequencer swing in rytm-emu (Analog Rytm MKII, OS 1.74).

Loads a snapshot taken at the main screen, writes a minimal test pattern into
the live pattern object (pattern 0), presses PLAY, records the analog voices
and measures, for each probed track, the time from a straight trig on step A
to a swing-flagged trig on step B of the same track:

    expected = (B - A) * step + (swing - 50) / 50 * step

    tools/swingtest.py --fw SYX --snap SNAP --swing 60 \
        --probe 0:1:6 --probe 3:9:14 [--poke ADDR=HEX ...] [--expect 0:66 ...]

--probe TRACK:A:B   track 0..11, steps 1..16; B gets the swing bit, A not.
--expect TRACK:PCT  the swing that track should play (default: --swing).
--poke ADDR=HEX     extra 32-bit writes (e.g. a mod's storage field).
--track-swing T:PCT track-swing's field for track T set to PCT (50..80), and
                    that track expected to play it.
--field T:RAW       the field's raw value (0..31: 0 follows the pattern,
                    N plays byte N - 1 held to 30); expectation unchanged.

track-swing's field (TS01.lock.json: track scope, 5 bits at bit 0) is the
top five bits of live track + 785, core-ar2's track home.

Layout (verified in the OS 1.74 disassembly, docs/PLAN.md): pattern object
0x407dd8e3 + 0x14f00 * p, track record + 917 * t, trig word big-endian at
+2 * step, micro timing + 0x140 + step, track length + 0x2c5, swing byte
+0x14eb8 (SWING - 50). Tempo word 0x40287ffc (BPM x 120).
"""
import argparse
import os
import struct
import subprocess
import sys
import tempfile
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EMU = os.path.join(ROOT, 'external', 'rytm-emu', 'target', 'release')
PATTERN0 = 0x407dd8e3
TRACK = 917
TRIG_NOTE = 0x0381
TRIG_SWING = 0x0010
TEMPO = 0x40287ffc
FIELD_BYTE = 785
FIELD_SHIFT = 3

def peek(fw, snap, addr, n):
    base = addr & ~15
    length = ((addr - base) + n + 15) // 16 * 16
    out = subprocess.run([os.path.join(EMU, 'dtpeek'), snap, 'mem', '%x' % base, str(length)],
                         capture_output=True, text=True, env=dict(os.environ, DTEMU_FW=fw), check=True).stdout
    data = []
    for line in out.splitlines():
        if ':' in line:
            data += [int(x, 16) for x in line.split(':', 1)[1].split()]
    return bytes(data[addr - base:addr - base + n])


class Image:
    """Desired bytes over the snapshot's, turned into aligned 32-bit pokes."""

    def __init__(self, fw, snap):
        self.fw, self.snap, self.want = fw, snap, {}

    def put(self, addr, data):
        for i, b in enumerate(data):
            self.want[addr + i] = b

    def pokes(self):
        words = sorted({a & ~3 for a in self.want})
        if not words:
            return []
        lo, hi = words[0], words[-1] + 4
        cur = bytearray(peek(self.fw, self.snap, lo, hi - lo))
        out = []
        for w in words:
            b = bytearray(cur[w - lo:w - lo + 4])
            for i in range(4):
                if w + i in self.want:
                    b[i] = self.want[w + i]
            if b != cur[w - lo:w - lo + 4]:
                out.append('%08x=%08x' % (w, struct.unpack('>I', bytes(b))[0]))
        return out


def onsets(path, threshold):
    with wave.open(path) as w:
        rate, ch, width = w.getframerate(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(w.getnframes())
    if width != 2:
        sys.exit('expected 16-bit audio, got %d bytes a sample' % width)
    s = struct.unpack('<%dh' % (len(raw) // 2), raw)
    mono = [max(abs(s[i + c]) for c in range(ch)) for i in range(0, len(s), ch)]
    # Voices differ about tenfold in level, so an onset is a jump over the
    # recent envelope rather than a fixed fraction of the loudest hit.
    ms = rate // 1000
    env = [max(mono[k:k + ms]) for k in range(0, len(mono) - ms + 1, ms)]
    floor = 4 * (sorted(env)[len(env) // 10] + 1)
    found, last = [], -10**9
    for i in range(30, len(env) - 5):
        hit = max(env[i:i + 5])
        if env[i] > floor and env[i] > 2.2 * max(env[i - 30:i - 2]) and i - last > 40:
            # Time the hit where it first crosses a fraction of its own peak,
            # so identical sounds share the same offset.
            lvl = threshold * hit
            j = next(k for k in range(i * ms - 2 * ms, (i + 5) * ms) if mono[k] >= lvl)
            found.append(j / rate)
            last = i
    return found, rate


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fw', required=True)
    ap.add_argument('--snap', required=True)
    ap.add_argument('--swing', type=int, default=50)
    ap.add_argument('--probe', action='append', required=True)
    ap.add_argument('--expect', action='append', default=[])
    ap.add_argument('--poke', action='append', default=[])
    ap.add_argument('--track-swing', action='append', default=[])
    ap.add_argument('--field', action='append', default=[])
    ap.add_argument('--field-offset', type=int, default=0, choices=range(4),
                    help="track_swing's offset in the set's lockfile (track scope); 0 when it links alone")
    ap.add_argument('--micro', action='append', default=[], help='T:STEP:VAL, micro timing -23..23 (1/24 step), in the expectation too')
    ap.add_argument('--trig', action='append', default=[], help='T:STEP:HEX, a trig word of your own (step 1-based)')
    ap.add_argument('--cond', action='append', default=[], help='T:STEP:HEX, the step\'s condition byte (+0x240, 0xff none)')
    ap.add_argument('--retrig', action='append', default=[],
                    help='T:STEP:LEN:RATE:VEL, the step\'s retrig bytes (+0x180, +0x1c0, +0x200; stock 46:9:0)')
    ap.add_argument('--onsets', help='write every onset time (s, one a line) to this file')
    ap.add_argument('--track-byte', action='append', default=[],
                    help='T:OFF:HEX, a byte of the track record (e.g. 2c5 length, 2c7 speed), after the defaults')
    ap.add_argument('--pattern-byte', action='append', default=[],
                    help='OFF:HEX, a byte of the pattern (e.g. 14eb9 scale mode, 14eba speed, 14eb3 length)')
    ap.add_argument('--every', default='100M', help="dtboot's checkpoint interval")
    ap.add_argument('--dtboot', action='append', default=[], help="one more argument for dtboot, e.g. --dtboot=--break --dtboot=4009ae68")
    ap.add_argument('--trace', help='DTEMU_FRAME_TRACE byte offsets, e.g. 160,162')
    ap.add_argument('--trace-out', help="file for dtboot's output with the frame trace")
    ap.add_argument('--play-at', default='5100M')
    ap.add_argument('--run', default='400M', help='instructions after PLAY; the emulator skips idle time, so 400M is roughly 15 s of audio')
    ap.add_argument('--threshold', type=float, default=0.3)
    ap.add_argument('--wav')
    a = ap.parse_args()

    img = Image(a.fw, a.snap)
    probes = []
    for p in a.probe:
        t, s1, s2 = (int(x) for x in p.split(':'))
        probes.append((t, s1, s2))
    for t in range(12):
        rec = PATTERN0 + TRACK * t
        steps = [0] * 64
        for pt, s1, s2 in probes:
            if pt == t:
                steps[s1 - 1] = TRIG_NOTE
                steps[s2 - 1] = TRIG_NOTE | TRIG_SWING
        for e in a.trig:
            tt, st, word = e.split(':')
            if int(tt) == t:
                steps[int(st) - 1] = int(word, 16)
        img.put(rec, b''.join(struct.pack('>H', w) for w in steps))
        micro = bytearray(64)
        for e in a.micro:
            tt, st, val = (int(x) for x in e.split(':'))
            if tt == t:
                micro[st - 1] = val & 0xff
        img.put(rec + 0x140, bytes(micro))
        img.put(rec + 0x2c5, bytes([16]))
        for e in a.cond:
            tt, st, val = e.split(':')
            if int(tt) == t:
                img.put(rec + 0x240 + int(st) - 1, bytes([int(val, 16)]))
        for e in a.retrig:
            tt, st, ln, rt, vl = (int(x) for x in e.split(':'))
            if tt == t:
                for off, v in ((0x180, ln), (0x1c0, rt), (0x200, vl)):
                    img.put(rec + off + st - 1, bytes([v & 0xff]))
    img.put(PATTERN0 + 0x14eb8, bytes([a.swing - 50]))
    for e in a.track_byte:
        t, off, val = e.split(':')
        img.put(PATTERN0 + TRACK * int(t) + int(off, 16), bytes([int(val, 16)]))
    for e in a.pattern_byte:
        off, val = e.split(':')
        img.put(PATTERN0 + int(off, 16), bytes([int(val, 16)]))
    fields = {}
    for e in a.track_swing:
        t, pct = (int(x) for x in e.split(':'))
        fields[t] = pct - 50 + 1
        a.expect.append('%d:%d' % (t, pct))
    for e in a.field:
        t, raw = (int(x) for x in e.split(':'))
        fields[t] = raw
    shift = FIELD_SHIFT - a.field_offset
    for t, raw in fields.items():
        addr = PATTERN0 + TRACK * t + FIELD_BYTE
        old = peek(a.fw, a.snap, addr, 1)[0]
        img.put(addr, bytes([(raw << shift) | (old & ~(31 << shift) & 0xff)]))
    pokes = img.pokes() + a.poke

    tempo = struct.unpack('>I', peek(a.fw, a.snap, TEMPO, 4))[0] / 120.0
    step = 60.0 / tempo / 4
    count = lambda v: int(float(v.rstrip('MG')) * (1e9 if v.endswith('G') else 1e6))
    play = count(a.play_at)
    end = play + count(a.run)
    wav = a.wav or tempfile.mktemp(suffix='.wav')
    cmd = [os.path.join(EMU, 'dtboot'), a.fw, '--load', a.snap, '--instr', str(end), '--every', a.every,  # dtboot keeps only 1 s of analog audio between checkpoints
           '--press', 'PLAY@%d' % play, '--analog-wav', wav]
    for p in pokes:
        cmd += ['--poke', p]
    cmd += a.dtboot
    env = dict(os.environ)
    if a.trace:
        env['DTEMU_FRAME_TRACE'] = a.trace
    res = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if a.trace_out:
        with open(a.trace_out, 'w') as f:
            f.write(res.stderr + res.stdout)    # the frame trace goes to stderr
    res.check_returncode()
    times, rate = onsets(wav, a.threshold)
    if a.onsets:
        with open(a.onsets, 'w') as f:
            f.write(''.join('%.6f\n' % x for x in times))

    expect = {int(k): int(v) for k, v in (e.split(':') for e in a.expect)}
    print('tempo %.2f BPM, step %.2f ms, pattern swing %d%%, %d pokes, %d onsets at %d Hz'
          % (tempo, step * 1e3, a.swing, len(pokes), len(times), rate))
    bar = 16 * step
    ok = True
    for t, s1, s2 in probes:
        want_swing = expect.get(t, a.swing)
        mic = {(int(x), int(y)): int(z) for x, y, z in (e.split(':') for e in a.micro)}
        want = ((s2 - s1) + (want_swing - 50) / 50.0
                + (mic.get((t, s2), 0) - mic.get((t, s1), 0)) / 24.0) * step
        got = []
        # The first bar after PLAY starts the sequencer and runs short, so skip it.
        for x in times:
            if x - times[0] < bar - step / 2:
                continue
            ph = (x - times[0] - (s1 - 1) * step) % bar
            if min(ph, bar - ph) < step / 2:
                nxt = [y for y in times if 0 < y - x < bar / 2]
                if nxt:
                    got.append(nxt[0] - x)
        # A clap's later burst can be taken for its onset, so judge on the median and list the strays.
        med = sorted(got)[len(got) // 2] if got else float('nan')
        near = [g for g in got if abs(g - want) < 0.0015]
        good = bool(got) and abs(med - want) < 0.0015 and len(near) >= 0.75 * len(got)
        ok &= good
        print('track %2d  steps %d->%d  want %.2f ms (swing %d%%)  median %.2f, %d/%d within 1.5 ms  %s'
              % (t + 1, s1, s2, want * 1e3, want_swing, med * 1e3, len(near), len(got), 'OK' if good else 'MISMATCH'))
        print('          got %s' % (' '.join('%.2f' % (g * 1e3) for g in got) or '-'))
    if not a.wav:
        os.unlink(wav)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
