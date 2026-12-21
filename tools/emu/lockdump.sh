# lockdump.sh TAG FW SNAP SWING [swingtest args...]: plays BD on steps 1 and 2 (probe 0:1:2), then STOP and the
# pattern sent from GLOBAL > SYSEX DUMP > SYSEX SEND > PATTERN; onsets in out/hits/TAG.txt, the dump in out/hits/TAG.syx
tag=$1 fw=$2 snap=$3 sw=$4; shift 4
D=(); for k in STOP@5600M GLOBAL@5700M DOWN@5900M DOWN@6000M DOWN@6100M DOWN@6200M YES@6400M YES@6600M \
  DOWN@6800M DOWN@6900M DOWN@7000M YES@7200M YES@7400M; do D+=(--dtboot=--press --dtboot=$k); done
python3 tools/swingtest.py --fw $fw --snap $snap --swing $sw --probe 0:1:2 --run 2600M "${D[@]}" \
  --dtboot=--midi-out --dtboot=out/hits/$tag.syx --onsets out/hits/$tag.txt --wav out/hits/$tag.wav "$@" >/dev/null 2>&1
echo "$tag: $(wc -l < out/hits/$tag.txt) onsets, dump $(wc -c < out/hits/$tag.syx) bytes"
