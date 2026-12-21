# uishot.py FW SNAP PNG END [dtboot args]: the harness's pokes (BD trigs 1, 2 swung), then dtboot to END with a screenshot
import os, subprocess, sys, struct
sys.path.insert(0, 'tools'); import swingtest as st
fw, snap, png, end = sys.argv[1:5]; extra = sys.argv[5:]
img = st.Image(fw, snap)
img.put(st.PATTERN0, struct.pack('>2H', 0x0381, 0x0391))
cmd = [os.path.join(st.EMU, 'dtboot'), fw, '--load', snap, '--instr', end, '--every', '100M']
for p in img.pokes(): cmd += ['--poke', p]
subprocess.run(cmd + extra, capture_output=True, env=dict(os.environ, DTBOOT_END_PNG=png))
