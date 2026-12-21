import os, subprocess, sys, struct
sys.path.insert(0, 'tools')
import swingtest as st
fw, snap, out, extra = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
img = st.Image(fw, snap)
bd = st.PATTERN0
img.put(bd, struct.pack('>4H', 0x0381, 0x0391, 0x0381, 0x0391))
old = st.peek(fw, snap, bd + 785, 1)[0]
img.put(bd + 785, bytes([(17 << 3) | (old & 7)]))
cmd = [os.path.join(st.EMU, 'dtboot'), fw, '--load', snap, '--instr', '5600M', '--every', '100M', '--save', out]
for p in img.pokes():
    cmd += ['--poke', p]
cmd += extra
env = dict(os.environ, DTBOOT_END_PNG=out.replace('.snap', '.png'))
subprocess.run(cmd, capture_output=True, check=True, env=env)
for name, s in ((("before", None),) + tuple((("after", out),)) ):
    if s is None:
        print('before: field 17 (66%), trigs 0381 0391 0381 0391 (poked)')
        continue
    f = st.peek(fw, s, bd + 785, 1)[0] >> 3
    w = struct.unpack('>4H', st.peek(fw, s, bd, 8))
    print('after:  field %d, trigs %s' % (f, ' '.join('%04x' % x for x in w)))
a2 = bd + 85760
f = st.peek(fw, out, a2 + 785, 1)[0] >> 3
w = struct.unpack('>4H', st.peek(fw, out, a2, 8))
print('A02:    field %d, trigs %s' % (f, ' '.join('%04x' % x for x in w)))
