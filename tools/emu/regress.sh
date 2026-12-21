cd "$(dirname "$0")/../.."
FW=${FW:-firmware/builds/TS06.syx}; SN=${SN:-firmware/emu/ts06-boot.snap}; X=${X:-t6}
V(){ n=$1; shift; r=$(python3 tools/swingtest.py --fw $FW --snap $SN "$@" 2>&1 | rg -c MISMATCH); echo "verdict $n: $([ "$r" = "0" ] || [ -z "$r" ] && echo OK || echo "MISMATCH x$r")"; }
M(){ n=$1; shift; python3 tools/swingtest.py --fw $FW --snap $SN --onsets out/hits/$n-$X.txt "$@" >/dev/null 2>&1; }
V unset60 --swing 60 --probe 0:1:2 --probe 4:3:4 &
V unset66 --swing 66 --probe 0:1:2 &
V own --swing 57 --probe 0:1:2 --probe 1:7:8 --probe 4:3:4 --track-swing 0:66 --track-swing 4:72 &
V micro --swing 50 --probe 0:1:2 --track-swing 0:75 --micro 0:2:8 &
V raw31 --swing 50 --probe 0:1:2 --field 0:31 --expect 0:80 &
V raw1 --swing 66 --probe 0:1:2 --field 0:1 --expect 0:50 &
wait
P="--probe 0:1:2 --probe 1:5:6"
M plain --swing 50 --probe 0:1:2 --track-swing 0:66 &
M r1 --swing 50 --track-swing 0:66 --probe 0:1:2 --trig 0:1:0383 --trig 0:2:0393 &
M r2 --swing 50 --track-swing 0:66 --probe 0:1:2 --trig 0:2:0393 &
M r3 --swing 55 --track-swing 0:70 --probe 0:1:2 --trig 0:2:0393 --retrig 0:2:46:5:0 &
M c08 --swing 50 --track-swing 0:66 --probe 0:1:2 --cond 0:2:08 &
M c20 --swing 50 --track-swing 0:66 --probe 0:1:2 --cond 0:2:20 &
wait
M c40 --swing 50 --track-swing 0:66 --probe 0:1:2 --cond 0:2:40 &
M c20r --swing 50 --track-swing 0:66 --probe 0:1:2 --trig 0:2:0393 --cond 0:2:20 &
M mo --swing 50 --track-swing 0:66 --track-swing 1:66 $=P --dtboot=--press --dtboot=MUTE@5200M:20M --dtboot=--press --dtboot=SD@5230M:20M &
M mb --swing 50 --track-swing 0:66 --track-swing 1:66 $=P --dtboot=--press --dtboot=MUTE@5200M:20M --dtboot=--press --dtboot=BD@5230M:20M &
M sc --swing 50 --track-swing 0:66 --track-swing 1:66 $=P --dtboot=--press --dtboot=SCNE@5200M:20M --dtboot=--press --dtboot=BD@5230M:20M &
M pf --swing 50 --track-swing 0:66 --track-swing 1:66 $=P --dtboot=--press --dtboot=PERF@5200M:20M --dtboot=--press --dtboot=SD@5230M:250M &
wait
for p in "plain plain-stock66" "r1 r1-s" "r2 r2-s" "r3 r3-s" "c08 c08-s" "c20 c20-s" "c40 c40-s" "c20r c20r-s" "mo mo-s" "mb mb-s" "sc sc-s" "pf pf-s"; do set -- ${=p}; echo "same-hits $1: $(python3 tools/samehits.py out/hits/$2.txt out/hits/$1-$X.txt | head -1)"; done
python3 tools/emu/ptnchange.py $FW $SN 17,9 50,50 --press BANK_A@5420M:20M --press T2@5440M:20M > out/hits/ptn2-$X.txt
cmp -s <(sed 's/^0.0s:[0-9.]* //' out/hits/ptn2-s.txt) <(sed 's/^0.0s:[0-9.]* //' out/hits/ptn2-$X.txt) && echo "pattern change: same as stock" || { echo "pattern change: DIFFERENT"; cat out/hits/ptn2-$X.txt; }
echo "clear:"; python3 tools/emu/cleartest.py $FW $SN out/ui/clear-$X.snap --press FUNC@5100M:200M --press PLAY@5200M:20M | sed -n 2p
echo "undo:"; python3 tools/emu/cleartest.py $FW $SN out/ui/undo-$X.snap --press FUNC@5100M:300M --press PLAY@5200M:20M --press PLAY@5300M:20M | sed -n 2p
echo "paste:"; python3 tools/emu/cleartest.py $FW $SN out/ui/paste-$X.snap --press FUNC@5100M:60M --press RECORD@5130M:20M --press BANK_A@5250M:20M --press T2@5300M:20M --press FUNC@5450M:60M --press STOP@5480M:20M | tail -1
python3 tools/emu/fieldscan.py $FW $SN
