cd "$(dirname "$0")/../.."
S=firmware/stock/Analog-Rytm_MKII_OS1.74.syx; T6=firmware/builds/TS06.syx; T5=firmware/builds/TS05.syx
for at in $(seq 5142 3 5208); do
  zsh tools/emu/midiplace.sh s $S firmware/emu/stock-boot.snap $at 75 > out/hits/mp-s-$at.txt &
  zsh tools/emu/midiplace.sh m $T6 firmware/emu/ts06-boot.snap $at 50 --track-swing 9:75 > out/hits/mp-m-$at.txt &
  zsh tools/emu/midiplace.sh o $T5 firmware/emu/ts05-boot.snap $at 50 --track-swing 9:75 > out/hits/mp-o-$at.txt &
  wait
done
for at in $(seq 5142 3 5208); do
  s=$(cut -d= -f3 out/hits/mp-s-$at.txt); m=$(cut -d= -f3 out/hits/mp-m-$at.txt); o=$(cut -d= -f3 out/hits/mp-o-$at.txt)
  printf '%s  stock%-9s TS06%-9s %s  TS05%-9s %s\n' $at "$s" "$m" "$([ "$s" = "$m" ] && echo SAME || echo DIFF)" "$o" "$([ "$s" = "$o" ] && echo same || echo diff)"
done
