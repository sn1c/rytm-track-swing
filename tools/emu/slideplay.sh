# slideplay.sh TAG FW SNAP DUMP [swingtest args...]: the pattern from DUMP (DIN MIDI at 5020M), PLAY at 6400M; onsets,
# BD's tune words (frame +90, +92) traced to out/hits/TAG.trace, the end snapshot in out/hits/TAG.snap
tag=$1 fw=$2 snap=$3 dump=$4; shift 4
python3 tools/swingtest.py --fw $fw --snap $snap --swing 50 --probe 0:1:2 --play-at 6400M --trace 90,92 \
  --dtboot=--midi-file --dtboot=$dump@5020M --dtboot=--save --dtboot=out/hits/$tag.snap \
  --trace-out out/hits/$tag.trace --onsets out/hits/$tag.txt --wav out/hits/$tag.wav "$@" >/dev/null 2>&1
echo "$tag: $(wc -l < out/hits/$tag.txt) onsets, $(rg -c '90' out/hits/$tag.trace) trace lines"
