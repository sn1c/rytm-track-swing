import os, subprocess, sys, struct, tempfile
sys.path.insert(0, 'tools')
import swingtest as st
fw, snap = sys.argv[1], sys.argv[2]
fields = [int(x) for x in sys.argv[3].split(',')]      # BD's raw field in A01, A02
swings = [int(x) for x in sys.argv[4].split(',')]      # pattern SWING in A01, A02
extra = sys.argv[5:]
img = st.Image(fw, snap)
for k in range(2):
    p = st.PATTERN0 + 85760 * k
    for t in range(12):
        steps = [0] * 64
        if t == 0:
            steps[0], steps[1] = 0x0381, 0x0391
        img.put(p + 917 * t, b''.join(struct.pack('>H', w) for w in steps))
        img.put(p + 917 * t + 0x2c5, bytes([16]))
    if k:
        img.put(p + 0x14eb0, st.peek(fw, snap, st.PATTERN0 + 0x14eb0, 16))
    old = st.peek(fw, snap, p + 785, 1)[0]
    img.put(p + 785, bytes([(fields[k] << 3) | (old & 7)]))
    img.put(p + 0x14eb8, bytes([swings[k] - 50]))
wav = tempfile.mktemp(suffix='.wav')
cmd = [os.path.join(st.EMU, 'dtboot'), fw, '--load', snap, '--instr', '5600M', '--every', '100M',
       '--press', 'PLAY@5100M', '--analog-wav', wav]
for p in img.pokes():
    cmd += ['--poke', p]
subprocess.run(cmd + extra, capture_output=True, check=True)
times, _ = st.onsets(wav, 0.3)
os.unlink(wav)
pairs = [(times[i], times[i + 1] - times[i]) for i in range(len(times) - 1) if times[i + 1] - times[i] < 0.3]
print(' '.join('%.1fs:%.2f' % (t - times[0], d * 1e3) for t, d in pairs))
