import sys
sys.path.insert(0, 'tools')
import swingtest as st
fw, snap = sys.argv[1], sys.argv[2]
P0, PS = 0x407c89e3, 85760
data = st.peek(fw, snap, P0, 129 * PS)
bad = []
for k in range(129):
    for t in range(12):
        v = data[k * PS + t * 917 + 785] >> 3
        if v:
            bad.append((k, t, v))
print('%s: %d patterns x 12 tracks, %d non-PTN %s' % (snap.split('/')[-1], 129, len(bad), bad[:10]))
