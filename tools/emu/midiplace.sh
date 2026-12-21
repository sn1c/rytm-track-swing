# midiplace.sh TAG FW SNAP AT SWING [swingtest args...]: a note on auto channel 10, note 36 (track 9 in this project) in live
# record at AT, track 9 with stock's swing flags; stops when the MIDI path's call of the placement helper returns (0x40084344) and prints its output (step, micro)
tag=$1 fw=$2 snap=$3 at=$4 sw=$5; shift 5
flags=(); for s in 2 4 6 8 10 12 14 16; do flags+=(--trig 9:$s:0010); done
python3 tools/swingtest.py --fw $fw --snap $snap --swing $sw --probe 1:1:16 --trig 1:16:0000 "${flags[@]}" \
  --dtboot=--press --dtboot=RECORD@5080M:40M --dtboot=--midi --dtboot=992464@${at}M --dtboot=--midi --dtboot=892400@$((at+3))M \
  --dtboot=--break --dtboot=40084344 --dtboot=--break-after --dtboot=$((at-1))M --dtboot=--save --dtboot=out/hits/mp-$tag-$at.snap \
  --trace-out out/hits/mp-$tag-$at.log "$@" >/dev/null 2>&1
w=($(rg "^stack at" out/hits/mp-$tag-$at.log | head -1 | cut -d: -f2)); ptr=$w[3]
mem=$(DTEMU_FW=$fw external/rytm-emu/target/release/dtpeek out/hits/mp-$tag-$at.snap mem $ptr 3 2>/dev/null | tail -1 | cut -d: -f2)
echo "$at $tag track=$((16#$w[2])) out=$mem"
