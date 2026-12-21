# liverec.sh FW SNAP NAME SWING [swingtest args...]: SD on step 1 marks the bar, BD empty with stock's swing flags
fw=$1 snap=$2 name=$3 sw=$4; shift 4
flags=(); for s in 2 4 6 8 10 12 14 16; do flags+=(--trig 0:$s:0010); done
python3 tools/swingtest.py --fw $fw --snap $snap --swing $sw --probe 1:1:16 --trig 1:16:0000 "${flags[@]}" \
  --onsets out/hits/$name.txt --wav out/hits/$name.wav \
  --dtboot=--press --dtboot=RECORD@${REC_AT:-5080M}:40M "$@" >/dev/null 2>&1
python3 - out/hits/$name.txt <<'P'
import sys
t=[float(x) for x in open(sys.argv[1])]
step=60/127/4; bar=16*step
sd=[x for x in t if any(abs(x-y)<0.002 for y in [t[0]+k*bar for k in range(40)])]
print('bars at', ' '.join('%.3f'%x for x in sd[:3]), '...')
for x in t:
    ph=(x-t[0])%bar
    if ph>0.01: print('  bar %2d  %7.2f ms = step %5.2f' % ((x-t[0])//bar+1, ph*1e3, ph/step+1))
P
