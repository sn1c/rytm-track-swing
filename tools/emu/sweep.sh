cd "$(dirname "$0")/../.."
one(){ # fw snap tag at swing extra...
  fw=$1 snap=$2 tag=$3 at=$4 sw=$5; shift 5
  zsh tools/emu/liverec.sh $fw $snap sw-$tag-$at $sw "$@" --dtboot=--press --dtboot=BD@${at}M:3M --dtboot=--save --dtboot=out/hits/sw-$tag-$at.snap | sed -n 2p | awk '{print $6}' > out/hits/sw-$tag-$at.tap
  python3 tools/emu/readrec.py $fw out/hits/sw-$tag-$at.snap | head -1 | cut -c7- > out/hits/sw-$tag-$at.rec
}
for at in $(seq 5142 3 5208); do
  one firmware/stock/Analog-Rytm_MKII_OS1.74.syx firmware/emu/stock-boot.snap s $at 75 &
  one firmware/builds/TS06.syx firmware/emu/ts06-boot.snap m $at 50 --track-swing 0:75 &
  one firmware/builds/TS05.syx firmware/emu/ts05-boot.snap o $at 50 --track-swing 0:75 &
  wait
done
for at in $(seq 5142 3 5208); do
  s=$(cat out/hits/sw-s-$at.rec); m=$(cat out/hits/sw-m-$at.rec); o=$(cat out/hits/sw-o-$at.rec)
  step(){ echo $1 | tr ' ' '\n' | grep -n 0381\\\|0391 | cut -d: -f1 | tr '\n' ' '; }
  printf 'press at step %-5s stock step %-3s TS06 step %-3s %s  TS05 step %-3s %s\n' "$(cat out/hits/sw-s-$at.tap)" "$(step "$s")" "$(step "$m")" "$([ "$s" = "$m" ] && echo SAME || echo DIFF)" "$(step "$o")" "$([ "$s" = "$o" ] && echo same || echo diff)"
done
