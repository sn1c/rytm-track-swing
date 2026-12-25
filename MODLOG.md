# Modification log

Every change to the machine, the toolchain or a firmware image, in order. Newest last.

## Reference

- Device: Analog Rytm MKII, OS 1.74.
- Stock file: `Analog-Rytm_MKII_OS1.74.syx`, sha256 `cb0f99d620edde994fb860c0e79cc2464e427d06882828cfdfb00fc53700e123`
  (main OS `34cd0c4da8e4b810d1b25284475a99ea53821e2ab7d30a978bf15dc578251f3b`). Original on the Desktop, read-only
  copy in `firmware/stock/`.
- Rollback: send the stock `.syx` with Elektron Transfer and confirm with YES on the unit.
- Recovery (unit does not boot): hold FUNC while powering on, choose TRIG 4 (OS UPGRADE), send the stock `.syx`
  from Transfer's SysEx Transfer Recovery Mode over MIDI DIN.

## 2026-12-20

- Installed Homebrew `binutils` 2.47 (keg-only) for a ColdFire disassembler.
- Installed Homebrew `m68k-elf-binutils` 2.47 and `m68k-elf-gcc` 16.2.0 (Modwerk's `MODWERK_CROSS` default prefix).
- Cloned Modwerk at `e997c5e0078a09b24f3be788fd46731c0c52b7e4` into `external/modwerk` (not committed).
- Copied the stock OS into `firmware/stock/` (hash checked, made read-only).
- `npm ci` in `external/modwerk`.
- Cloned rytm-emu at `2ac0f1f09e0c126d314b87de494f8da2848cfa8b` into `external/rytm-emu`, built release binaries
  (`CARGO_TARGET_DIR=external/rytm-emu/target`).
- Built TS00 (Modwerk base only, no track-swing code) with `scripts/link-image.mjs` and
  `modwerk-base-analog-rytm-mkii-1ff3ad57.elemod`: `firmware/builds/TS00-base-plain.syx`, sha256
  `0b74e7d154c49551ced96c79e880c886dddabefffb32e78c8ce09f0e083139de`, layout ID `0x828a73b9`. Emulator only.
- Emulator snapshots of the booted main screen (`--instr 5G --press YES@3000M --press NO@3400M --press NO@4200M`):
  `firmware/emu/stock-boot.snap` (stock 1.74) and `firmware/emu/ts00-boot.snap` (TS00), each on its own card copy.
- Wrote `tools/swingtest.py`: pokes a test pattern into a snapshot's RAM, presses PLAY, records the analog voices
  and compares straight-to-swung trig intervals with the stock formula (tolerance 1.5 ms; one swing percent is
  2.36 ms at 127 BPM). rytm-emu notes: analog audio is a 1 s ring buffer drained at `--every` checkpoints; the
  emulator skips idle time, so instruction counts don't map to a fixed audio time; the first bar after PLAY runs
  about 1.5 ms short and is skipped.
- Harness results, BD (track 1, steps 1 to 6) and CP (track 4, steps 9 to 14), pattern swing 50/60/66/75/80%:
  stock all OK; TS00 all OK with BD intervals identical to stock. A wrong expectation (52% against 50%) fails.
  Timing resolution in the emulator is one 32-sample audio block (0.67 ms).
- Wrote the track-swing module 0.1.0 in `module/track-swing/` (copied into `external/modwerk/sdk/analog-rytm-mkii/
  modules/track-swing/` by `tools/build-image.sh`, as the package builder skips symlinks). Two `jmp` sites in
  trig_fire, 14 bytes each, nop-padded by the linker:
  - `0x4009ad84` (stock sha256 `870d3d19e45fca6bc4566456d42d858ca137a0635c071419df5d954444ad36f7`), resumes at
    `0x4009ad92`;
  - `0x4009ae5a` (stock sha256 `773d7d3cff40dff8a603ed155b8efadf1e69e88d4cbf55fb53495e1b1866e903`), resumes at
    `0x4009ae68`.
  One storage field, `track_swing`: track scope, 5 bits, 0 follows the pattern, N plays swing byte N - 1 held to 30.
  No UI.
- Built TS01 (`tools/build-image.sh TS01`, lockfile in from TS00): `firmware/builds/TS01.syx`, sha256
  `b5202ac3f1d4fd404ad2ec3a4e9b64f6e776f6f32b5f4e6cc514a90e8477730f`, layout ID `0xbe3330f5` (reads `0x828a73b9`'s
  projects), `track_swing` at track bit 0 (top five bits of live track +785). Emulator only.
- TS01 in rytm-emu (`firmware/emu/ts01-boot.snap`, own card copy): sites hold `jmp 0x47b54d20` / `jmp 0x47b54d34`
  plus nops; the stub disassembled from RAM matches the source; descriptor `0x41400000`.
- TS01 results (harness, BD steps 1 to 6 and CP steps 9 to 14):
  - field unset, pattern 50/60/66/75/80%: all OK, BD intervals identical to stock's.
  - per track: pattern 50 with BD 66 and CP 75; pattern 60 with BD 75 and CP 54; pattern 70 with BD 50 and CP 58;
    pattern 66 with CP 51; raw field 31 (held to 80%) and 1 (50%) under pattern 55: all OK.
  - micro timing on the swung step (+8, and -12 with +5 on the straight one): OK; BD 66% by track equals stock's
    66% by pattern sample for sample.
  - registers at both resume addresses (`dtboot --break`, slide trig then swung trig, pattern 60, BD 73%): identical
    to stock's but d0 = 0x17 (stock 0x0a), stack pointer included.
- Harness change: CP's clap can hide its first burst, giving one interval 14 ms long (seen once; the audio shows the
  real onset on time), so the verdict is now the median plus at least 75% of intervals within 1.5 ms.
- Nothing flashed.

## Track Swing 0.2.0: the TRACK SWING page (TS02)

- Added `module/track-swing/src/ui.c`: page id 19, TRACK SWING, contributed to the AMP view (`core_view_pages`), so
  pressing AMP again on the AMP page opens it. Knob A sets the selected track's value in the edited pattern through
  `core_store_set` (PTN, then 50-75%); the page draws the value and all twelve tracks (P = follows the pattern).
  Selected track: `0x4017fa0a` -> `0x400af0e2` -> vtable `0x28`, as euclid-accents. Covered-view checks and the small
  font from Sidechain Shaper (chevyone, GPL-2.0-or-later). Events ev_draw / ev_tick / ev_enc / ev_key.
- Manifest 0.2.0: access is the page, a control entry for knob A, events and claims as in `build.json`, credit to
  chevyone.
- Built TS02 (`tools/build-image.sh TS02 firmware/builds/TS01.lock.json`): `firmware/builds/TS02.syx`, sha256
  `8d7ceed5aaf402140d21223ac993b6d17085c7939fd6b36c932590ed02c058dd`, layout unchanged from TS01. Not flashed.
- TS02 in rytm-emu (`firmware/emu/ts02.img`, `firmware/emu/ts02-boot.snap`, booted as TS01), screens in `out/ui/`:
  - AMP twice: the page, PTN 57% (A01's swing), BD boxed. AMP a third time: the stock AMP page.
  - Knob A 17 clicks: TRACK 66%, BD 66; live track +785 reads `0x88` (field 17). In the same run, PLAY: BD 156.00 ms
    (want 155.91, 14/14), SD on 57% 134.67 ms (14/14).
  - SD pad: the box moves to SD. FLTR: the stock filter page. GLOBAL: the menu, nothing drawn over it. MUTE / SCNE
    / PERF: the page stays, as the stock AMP page stays for the same keys.
  - Knob A on the stock AMP page (AMP three times, 40 clicks): ATK moves, the field stays 0.
- TS02 timing regression: field unset (CP 57%) as stock; BD in all TS01 cases OK; raw 31 under 55 gives 80%; micro
  +8 with BD 66% OK; SD 66% with RS 58% 14/14 and 13/13.
- Harness note: CP at steps 5-6 misses the 75% rule (medians right): stock's pattern-wide 75% gives the same CP
  intervals as TS02's CP-only 75%, outliers included (177.33 193.33 176.67 ... within 0.05 ms), so the detector,
  not the module. TS01 fails the same case the same way today (its logged CP passes were at steps 9-14). Per-track
  verdicts now use the analog voices (BD, SD, RS); CP is compared with stock instead.
- A snapshot saved after a run and loaded again plays nothing (even with no keys pressed), so page edits and PLAY
  go in one run from a boot snapshot (`--dtboot=--press ...`).
- Nothing flashed.

## Track Swing 0.3.0: per-track swing in stock's PATTERN SWING popup (TS03)

- The TRACK SWING page behind AMP is gone (a sound page was the wrong home for a sequencer setting). Research, stock
  1.74 in rytm-emu (dumped to `firmware/emu/stock-ram-40000000.bin`, git-ignored):
  - `SwingMenuView` (type name at `0x4024173b`, typeinfo `0x401d4ac4`, vtable `0x401d4ad8`), ctor `0x40067268`,
    menu id 0xc6, built once by PatternGridView's ctor (`jsr` at `0x4003b520`) and kept at PatternGridView +168.
    PatternGridView binds keys 0x63 / 0xc6 to it (table at `0x4003ce6a` / `0x4003cece`).
  - FUNC + key 0xc6 (rytm-emu's BANK_G) opens it: PATTERN SWING, the value on LEVEL/DATA (encoder 8); knobs A-H do
    nothing in it; it stays after FUNC is released, NO closes it; pads still select the track (footer SD LEV).
  - While open it is the top view of the manager (brain +32 -> manager, +24 the top node).
  - Free band in the popup: x 33-124, y 38-48 (under the value, right of the icon).
- `ui.c` rewritten: when the top view's vtable is `0x401d4ad8`, a line under the value shows the selected track
  (`BD PTN`, `BD 66%`); knob A sets it. No page, no key hook; events ev_draw / ev_tick / ev_enc. Manifest 0.3.0.
- Built TS03 (`tools/build-image.sh TS03 firmware/builds/TS02.lock.json`): `firmware/builds/TS03.syx`, sha256
  `e7fdf173ff0cf89c3c8268677c555b07345a86989fe46acf86133cd264e72357`. Not flashed.
- TS03 in rytm-emu (`firmware/emu/ts03.img`, `firmware/emu/ts03-boot.snap`), screens `out/ui/ts03-*.png`:
  - FUNC + 0xc6: PATTERN SWING 57%, BD PTN. Knob A 17 clicks: BD 66%, live track +785 = `0x88`.
  - SD pad: SD PTN; BD pad again: BD 66%. LEVEL/DATA 5 clicks: 62%, BD 66% kept. NO: the popup closes.
  - AMP twice: the stock AMP page (no extra page).
- TS03 timing: BD set to 66% in the popup, NO, PLAY in one run: 156.00 ms (want 155.91, 14/14), SD on 57% 14/14;
  SD 66 / RS 58 OK; BD 75 with micro +8 under 60 OK; field unset at 60%: BD OK, RS steps 5-6 143.33 ms (want
  141.73) on stock and TS03 alike (within 0.05 ms), a detector offset on RS, not the module.
- Nothing flashed.

## Track Swing 0.3.1: the popup line reads TRACK (TS04)

- Stock's sequencer menus say TRACK / TRK (SCALE: TRACK 1; TRIGS: TRK 1 QUANTIZE) and the footer already names the
  selected voice (BD LEV), so the line is now `TRACK PTN` / `TRACK 66%` instead of `BD PTN` / `BD 66%`.
- Built TS04 (`tools/build-image.sh TS04 firmware/builds/TS03.lock.json`): `firmware/builds/TS04.syx`, sha256
  `5d47515cfe7a52faec7b2bd7701fefa72e7b3c7c67550e6157f7a38dd44094b6`. rytm-emu (`firmware/emu/ts04.img`,
  `firmware/emu/ts04-boot.snap`): `out/ui/ts04-ptn.png`, `out/ui/ts04-66.png` (knob A 17 clicks). Timing code
  unchanged from TS03. Nothing flashed.

## Layout drafts for the swing popup (TSD1, TSD2: drafts only, never to be flashed)

- Stock's popup (draw method `0x40067712`): title "PATTERN SWING" with `text_draw 0x4007154c` in font `0x4027af94`,
  value with `0x400712d8 (bmp, font, x, y, mode, str)` in font `0x40272a58` ("%d" digits mode 3 right-aligned to
  x 68 of its 122 x 32 bitmap, "%" mode 1 at 69). `0x40071bf2` measures a std::string object, not a char *, so the
  drafts measure from stock's pixels instead: title font 5 + 1 a glyph (I 1 + 1), value digits 5 + 1.
- `ui.c` under `-DTS_DRAFTS` only: knob B picks a layout. `build.json` cflags set to `-DTS_DRAFTS` for these two
  builds and put back to `[]` straight after.
- Homebrew's node 26.9.0 stopped starting (`libllhttp.9.4.dylib` gone, llhttp now 9.5.0), so these builds ran with
  Cursor's bundled node (v24.22.1, `PATH` prefix for the one command). Homebrew untouched.
- TSD1 (`74984966…`): right-aligned values wrong (the width routine above). TSD2
  (`firmware/builds/TSD2-drafts-NEVER-FLASH.syx`): screens `out/ui/draft{1..4}-{66,ptn}.png`.

## Track Swing 0.4.0: the popup redrawn as SWING, PATTERN | TRACK (TS05, draft 2)

- `ui.c`: draft 2 made the only layout, the draft code removed. With the popup on top, its box (x 2-125, y 15-50)
  is cleared and drawn as SWING over two columns, PATTERN | TRACK, in the popup's own fonts and calls. PATTERN's
  value comes from the popup's own path (`0x400af0ac` -> `0x400ab34a` -> `0x400aaf80`, + 50, as its draw at
  `0x40067770`); TRACK's is the field (PTN or the %). Controls unchanged: LEVEL/DATA the pattern, knob A the track.
- Built TS05 with Cursor's node (`tools/build-image.sh TS05 firmware/builds/TS04.lock.json`):
  `firmware/builds/TS05.syx`, sha256 `c9c77f3463ed853a9a6270699083d62f32237d7603ca9e24da6f3c22e8c0645a`.
- rytm-emu (`firmware/emu/ts05.img`, `firmware/emu/ts05-boot.snap`), `out/ui/ts05-*.png`: PTN by default; knob A 17
  clicks 66%; SD pad PTN; LEVEL/DATA 5 clicks 57 -> 62% with TRACK kept; 40 clicks each: PATTERN 80%, TRACK 75%; NO
  closes it.
- Timing: BD 66% set in the popup then PLAY, 156.00 ms (want 155.91, 14/14), SD on 57% 14/14; field unset at 66%
  as stock; SD 66 / RS 58 OK.
- Nothing flashed.

## Track Swing 0.4.0 (TS05) against stock: retrigs, conditions, pattern changes, clear, mutes, scenes

- No new build; nothing flashed. Harness: `tools/swingtest.py` gained `--cond T:STEP:HEX` (track +0x240 + step),
  `--retrig T:STEP:LEN:RATE:VEL` (+0x180, +0x1c0, +0x200; layout from core-ar2's `trackedit.c`) and `--onsets FILE`;
  `tools/samehits.py` compares two onset files. Method: stock at X% by pattern against TS05 at 50% by pattern and
  the tracks at X%; the same hits mean no swing read left unpatched. Control: 66 against 66 0.043 ms, 66 against 65
  2.7 ms.
- Retrig bit: trig word 0x0002, found on stock by onset counts (0x0381 37, 0x0383 76; 0x0389, 0x0781, 0x4381,
  0x8381, 0x03a1 no change). Retrigs on both trigs, on the swung one, at rate 5, and with pattern 55 / BD 70: same
  hits.
- Conditions: byte +0x240 (0xff none, read in trig_fire at `0x4009ab7c`). 0x08, 0x20 and 0x40 drop hits (23, 20, 16
  of 30) and give the same hits; 0x20 with a retrig too.
- Pattern change: in this project A02 has its own tempo (82 BPM, word at +0x14ebc; A01 127), so the test copies A01's
  settings (+0x14eb0..+0x14ebf) into A02 first. A01 BD 66% -> A02 BD 58%, and A01 BD 66% -> A02 PTN at 58%: as
  stock's 66 -> 58 pattern change, bar for bar.
- Clear: the Rytm's FUNC + RECORD / PLAY / STOP are copy / clear / paste (generic view dispatch `0x4007843a`: 0x50
  slot +52, 0x51 slot +56, 0x52 slot +60; MainScreenView vtable `0x401e20cc`: copy `0x400cc2aa`, clear `0x400cc4ea`,
  paste `0x400cc416`). Clear (`0x400ac188`) saves the live pattern for undo and runs pattern init (`0x40011ab8`),
  which core-ar2 hooks (`st_pat_init`, and `st_track_init` at `0x400118e8`) to zero the module bytes: the track
  goes to PTN. UNDO CLEAR restores the 66%; paste into A02 carries it. Boot: all 129 live patterns PTN, on stock's
  snapshot too. Stock-saved projects load with zeros by core-ar2's store design (no layout ID).
- Mutes: MUTE then a pad mutes (LEDs and audio). SD or BD muted to the end: same hits. A second pad press anywhere
  in the run cancels the whole mute in the recording. (Corrected under "TS06 offline tests": the presses were
  too close together; with the unmute 770M after the mute it measures.)
- Scenes: SCNE then the BD pad makes the run louder (so the scene has content): same hits. PERF with the SD pad
  held: same hits, no audible change, so it is unknown whether a macro ran.
- `module/track-swing/TESTING.md` updated.

## Track Swing 0.4.1 (TS06): live-recording step placement per track

- Found while testing live recording: the helper that places a live-recorded trig (`0x4009cb2c`, called from the
  pad and MIDI note paths at `0x40084152` / `0x4008433e`) picks the current or next step by the swing-adjusted time,
  reading the pattern's swing byte (`-24 * speed * byte`, at `0x4009cbe0`-`0x4009cbf4` and `0x4009cc12`-
  `0x4009cc26`). TS05 left these reads alone, so a pad press near a swung step on a track with its own value could
  land on a different step than stock's at that value: 6 of 23 presses.
- `track-swing.s`: two 14-byte jmp sites, `0x4009cbe2` -> `track_swing_rec_cur` and `0x4009cc14` ->
  `track_swing_rec_next` (14 stock bytes each, sha256 `34f194b0…`), each redoing the
  displaced `muls.l %d4,%d0`, taking the byte for (pattern a0, track d2) from the shared `swing_of`, and resuming at
  `0x4009cbf0` / `0x4009cc22`. The upstream live-rec-retrig-fix module calls this helper but patches none of these
  sites. Claim added; version 0.4.1.
- Built TS06 (`tools/build-image.sh TS06 firmware/builds/TS05.lock.json`): `firmware/builds/TS06.syx`, sha256
  `5c9836898afc816c6b51d5eff923657f7c4c5afefcd7f47dd9b1ef2b0d93b5d6`. Booted in rytm-emu (`firmware/emu/ts06.img`,
  `ts06-boot.snap`).
- Sweep (`tools/emu/sweep.sh`): 23 presses, steps 2.7-5.5, stock 75% against pattern 50% / BD 75%: TS06 the same
  step on all 23. Micro timing not comparable: stock records micro 0 here (the helper's own output seen: step 2,
  micro -7).
- Regression (`tools/emu/regress.sh`): every TS05-against-stock case as before.
- Speed and scale (`--track-byte`, `--pattern-byte` added to `tools/swingtest.py`; `--every` too): track speed
  index at +0x2c7 (table `0x401db6f8`, ticks per step 3/4/6/8/12/24/48), scale mode at pattern +0x14eb9. BD at 2x,
  3/2x, 3/4x, 1/2x, length 12, NORM at 2x, SD and BD at their own speeds: same hits as stock.
- Not measurable in rytm-emu at the time: p-locks, slides and performance macros (a held trig key or pad isn't a
  hold here: hold + knob A moved TUNE on the sound, both steps' pitch with it); unmute while playing. Locks were not
  written by hand: the lock store is rebuilt by stock's notices. (Locks, slides and unmute were measured later, see
  "TS06 offline tests".)
- Scratch scripts moved from /tmp to `tools/emu/`. Nothing flashed.

## TS06 offline tests: image, flash rehearsal, persistence, SysEx, MIDI, locks, slides, unmute, combined build

All in rytm-emu and on host files; nothing flashed.

- Image (`tools/imgdiff.py`): against stock 1.74 only MAIN_OS differs; bootloader, panel MCU, META and SECTION are
  identical. Against TS00 (the Modwerk base alone) TS06 differs only at the four declared sites
  (`0x4009ad84`, `0x4009ae5a`, `0x4009cbe2`, `0x4009cc14`) and the appended module code.
- Flash rehearsal (`tools/emu/upgrade_msgs.py`, byte-identical to Modwerk's `rytm_link.ek_upgrade_messages`;
  `tools/emu/flashcmp.py`): stock 1.74 -> TS06 by USB-MIDI OS upgrade, YES, reboot: TS06 boots, every section byte
  written. The 18 bytes not written are syx padding past the image's end (`0x15B9F8`): the stock writer
  (`0x4009f404`) writes ceil(size/512) pages and the size ends at the last section. Back: TS06 with BD at 66% ->
  stock 1.74 by the same path: flash byte-identical to stock, reboot and cold boot run stock with the same
  project; BD's module byte reads 0, the pattern plays its 57%, swing verdict OK. This is the rollback.
- Persistence: power-off and cold boot keep BD's 66%. SAVE PROJECT as 003, clear the pattern, LOAD PROJECT 003:
  trigs and the 66% back.
- SysEx: a pattern dump (`tools/emu/lockdump.sh`, `tools/emu/dumpdiff.py`; 13101 bytes decoded, pattern swing at
  0x3326) is identical with and without a track's own swing: the format has no room for it. Receiving a pattern
  dump sets every track to PTN. So a SysEx backup (e.g. Transfer) loses track swing; project saves keep it.
- MIDI notes in live recording (`tools/emu/midiplace.sh`, `tools/emu/midisweep.sh`; auto channel 10, note 36 is
  track 9 in this project): both call sites of the placement helper serve pads and MIDI. 23 points: TS06 = stock on
  22; the 23rd differs by one micro unit, from the input timer's jitter (about 0.14 micro). TS05 differs on 17.
- P-locks: knob turns in live recording write locks (the lock table changes in the dump). Within TS06, pattern 66%
  against BD 66% by track: dumps identical but the swing byte, hits identical (0.000 ms). Whether a lock is audible
  is unsure: the LEV knob isn't modelled in the emulator's audio.
- Slides (`tools/emu/slideplay.sh`, `tools/emu/tracecmp.py`): a slide from step 3 into swung step 4 with tune
  locks, stock 66% against TS06 BD 66% by track: 1095 tune-word changes, values identical, at most 1 frame
  (0.021 ms) apart; the 50% control is 38 ms off. Hits the same.
- Unmute while playing (`tools/emu/framediff.py`): mute at 5230M, unmute at 6000M, BD and SD by track: 55 hits the
  same (0.042 ms), trig frames match. The earlier "lazy render" reading was wrong: the presses were too close.
- `tools/swingtest.py` writes `--trace-out` before failing on a non-zero exit.
- `tools/emu/regress.sh`: FW, SN and X (file suffix) from the environment. The "own" verdict probed SD at steps
  5->6; with track 5 at 72% its step 4 lands 66 ms before SD's step 5 and the onset detector merges them (stock at
  pattern 72% loses them the same way). Probe moved to 7->8: OK on TS06.

### Combined build with live-rec-retrig-fix (TSC1, never to be flashed)

- `firmware/builds/TSC1-combo-NEVER-FLASH.syx`, sha256
  `b69d8f0929f0059d0a46f4946fd25ac555b3da6f87b33bf095dd693b62e64e33`, lock `TSC1.lock.json` from TS06's. Order: core
  0.7.1, live-rec-retrig-fix 0.2.2-experimental, track-swing 0.4.1. Linked without claim or site conflicts: the
  retrig module patches 22 other sites and calls the placement helper `0x4009cb2c` (with the track, so its recorded
  hits take the track's own swing through TS06's sites).
- Booted (`firmware/emu/tsc1.img`, `tsc1-boot.snap`). Full regression: every verdict, same-hits case, pattern
  change, clear, undo, paste and the boot field scan as TS06. MIDI live-record sweep: all 23 points as TS06.
- Gap found: Retrig Grid (`retrig-grid.c`, lines 155 and 395) reads the pattern's swing byte
  (`pattern[PAT_SWING]`) for the grid that pad rolls follow while the sequencer plays (QUANT RTRG TO SEQ, on by
  default). RTRG + BD held, swing trigs on BD's even steps: pattern 50% with BD 75% by track rolls straight (118 ms
  steps), pattern 75% rolls 177 / 59 ms. So with both modules a roll on a track with its own swing follows the
  pattern's swing, not the track's. No crash; the sequenced trigs still play at the track's value. In LIVE
  RECORDING the roll's grid (pattern swing) and the recorded hit's step (track swing, through the helper) could then
  disagree; not tested. Fixing it means Retrig Grid reading the track's value, a change to the other module (or an
  interface between them); not done.

## 2026-12-21: TS06 flashed by the owner

- The owner flashed `firmware/builds/TS06.syx` (sha256 `5c983689…`) on the Analog Rytm MKII with Elektron Transfer.
  Per-track swing works in the popup. Two display faults reported: the popup's bottom edge looked cut off, and with
  TRK or RTRG pressed stock's PATTERN SWING layout showed in the background.

## Track Swing 0.4.2: the layout drawn inside the popup's own draw (TS07)

- Cause, both faults: 0.4.0-0.4.1 painted the layout over the finished screen (`ev_draw`), only while the swing
  popup was the topmost view, and cleared rows 15-50, erasing the frame's bottom line (row 49). Under another view
  the overlay stopped and stock's own drawing showed.
- Stock's draw (`0x40067712`, SwingMenuView's vtable slot at `0x401d4ae8`, its only reference) builds a 122 x 32
  bitmap at `%fp-28` (ctor `0x4006f9b2`), clears it (`0x40070c78`), draws icon, title and value into it, then clears
  and outlines the frame on the screen (`0x40070726`, `0x400703f4`) from `0x4006783a` and blits the bitmap centred
  (screen x 3-124, rows 16-47). The one temporary string (`%fp-40`) is destroyed before `0x4006783a`; the bitmap's
  destructor (`0x4006f960`) runs at the end as before. `0x40067754` and `0x4006783a` both run with six argument longs
  on the stack. No branch in the function before `0x40067848`; no other SDK module patches it.
- Site `0x40067754`, 6 bytes (clr.l -(sp) / pea 6.w; sha256 `e6620d6f…`) -> `track_swing_popup`:
  calls `track_swing_popup_draw(bitmap)`; 1 resumes at `0x4006783a`, 0 redoes the two instructions and resumes at
  `0x4006775a` (stock's drawing). `ui.c` draws in the bitmap's coordinates (x - 3, y = 47 - row); the `ev_draw`
  subscription is gone. Version 0.4.2.
- Built TS07 (`tools/build-image.sh TS07 firmware/builds/TS06.lock.json`): `firmware/builds/TS07.syx`, sha256
  `976b6572b1cd3f886134a8638985a80d5e64e0ec62a6febc0fe40d26561d9b3c`. Against TS06: the new site, the four old
  sites' targets and the module code; bootloader, panel MCU, META and SECTION identical to stock.
- rytm-emu (`firmware/emu/ts07.img`, `ts07-boot.snap`; `out/ui/ts07-*.png`, `tools/emu/pngascii.py`): same layout,
  pixel for pixel, with the frame's bottom line back; knob A 17 clicks 66%; SD pad PTN; BD again 66%; LEVEL/DATA
  57 -> 62% with TRACK kept; NO closes it cleanly. Full regression as TS06. TRK or RTRG over the popup opens nothing
  in rytm-emu (stock either), so the background case is checked by construction only: every draw of the popup is
  the module's. Not flashed.

## 2026-12-21: TS07 flashed by the owner; Track Swing 0.4.3, TRACK up to 80% (TS08)

- The owner flashed TS07: the popup's frame and the TRK / RTRG background case look right on the unit.
- At the owner's request, TRACK now goes to 80% like stock's PATTERN (was 75%, from the original brief). `ui.c`
  `SWING_MAX` 75 -> 80: field value 31, the most its 5 bits hold. Playback and storage unchanged (they already held
  1..31 to stock's 0..30). Version 0.4.3.
- Built TS08 (`tools/build-image.sh TS08 firmware/builds/TS07.lock.json`): `firmware/builds/TS08.syx`, sha256
  `5d4e89750a2409e2163c9ec2d011581678fa9d295a2c95f4a41377a2b5cf27d3`. Against TS07: 10 bytes in the module's code,
  the knob limit's compares; stock code and sites as TS07.
- rytm-emu (`firmware/emu/ts08.img`, `ts08-boot.snap`; `out/ui/ts08-*.png`): knob A 40 clicks stops at 80%, one
  back 79%, all the way back PTN. BD 80% by track over a 50% pattern: 188.67 ms, as stock's pattern 80% (want
  188.98, 14/14); SD on 50% OK. Full regression as TS07. Not flashed.

## 2026-12-21: published (own repository, Modwerk draft pull request)

- The owner reported TS08 working on the unit. Own repository: https://github.com/sn1c/rytm-track-swing (public;
  source, tools and logs, no firmware).
- Modwerk: fork sn1c/modwerk, branch `track-swing`, draft pull request repeat98/modwerk#3131. Current `main`
  (`9781a02a`) still has the plain base `1ff3ad57` and rebuilds TS08 byte for byte with TS07's lockfile. No other
  Rytm module patches the five sites.
- Manifest summary corrected (it still said "a track left at 0"); no code change, `evidence.sourceSha256` unchanged.
- Source-only package `track-swing-0.4.3-os1.74.elemod`, sha256 `1faaf05f…378f`, built twice natively from
  `9f033ba3` (GCC 16.2.0, binutils 2.47; Docker was not running): same recipe; `verify-elemod-release-exports.mjs`
  reproduces it. Pinned at `d6223751` in `sdk/imports/elekloader-track-swing-2026-12-21.json`.
- `npm run test:procedure` (`--no-unit`): build `d4d902af…`, from the package and from source alike. It differs from
  TS08 only in the storage lineage: TS08's lockfile chain names the base-only lockfile `0x828a73b9` as an ancestor,
  a fresh link does not; four bytes, everything after shifted. Regression and the three screenshots on it: as TS08.
- TSL1 (never to be flashed): the plain base, Track Swing and 15 library packages link and boot in rytm-emu. The
  field moves to track bit 1 (after Euclid Accents'); `tools/swingtest.py` gained `--field-offset` for that, since it
  had written bit 0 (72% read back as 63%). With it: 66%, 72%, 80% and unset all as TS08 alone.
- `npm run pr:ready` passed locally (licences, modules, elekloader catalog, compatibility, typecheck, bundle, tests)
  after adding the library sleeve `public/module-sleeves/analog-rytm-mkii-track-swing.svg` (the bundle needs one per
  module). PR head `0a7bb2d8`, still a draft. CI on the fork's PR waits for a maintainer's approval (`action_required`);
  its `elemod-source` job is the first isolated (Docker) rebuild of the package.

## 2026-12-21: TSM1, Track Swing with 10 library modules (owner's set)

- Set: Track Swing 0.4.3, Dice Lock, Euclid Accents, Filter Hz, HH Alloy, Improved AMP, Improved FLTR, LFO RND, Light
  Taps, Quick Trig Conditions, Improved Modulation (quick-velocity-aftertouch-assign), all from the vendored catalog at
  Modwerk `0a7bb2d8`. HH Alloy is a voice machine, so the voices base `93c5cf27`, as the site picks it.
- Linked with `--lock-in firmware/builds/TS08.lock.json`: track_swing stays at track bit 0, as patterns saved on TS08
  have it; new fields after it (Euclid Accents track bit 5, LFO RND and the voice type in sound storage, Light Taps in
  the project). `firmware/builds/TSM1.syx`, sha256 `72acb869f54c1aaee3e2ce1bb307a30ccceeefbf7f31972b1003925130d82c42`,
  lock `TSM1.lock.json`. Not flashed.
- rytm-emu: boots to the kit screen; the three popup screenshots byte-identical to the module's; clear, undo, paste,
  pattern change and the 129 patterns at PTN as TS08.
- `regress.sh` differed: BT (track 5) silent, and every run's first onset 1.48 ms early. Controls: voices base + Track
  Swing alone plays BT and matches; the 10 modules without Track Swing keep BT silent; one image a module: only
  Improved AMP silences BT, and Improved AMP alone moves the first onset 1.52 ms. TSM1 with BD 66% by track matches
  the Improved AMP image at pattern 66% within 0.001 ms. So both come from Improved AMP, not Track Swing. Improved AMP's
  README: HLD 0 is "no hold" where stock's 0 is AUTO, so kit sounds relying on stock HLD play differently (BT's AMP
  values in the emulator's kit not read).
- Interactions reviewed from the packages' manifests: no shared sites (the link refuses overlaps). Knob turns
  (`ev_enc`) reach Dice Lock and Improved Modulation (order 30) before Track Swing (40); Dice Lock acts only with a
  knob's button held on a sound page, Improved Modulation only with FIX, CHRO, LFO, SCENE or PERF held. In the popup,
  knob A 17 clicks then LEVEL 5 clicks: TRACK 66%, PATTERN 62%, screen byte-identical to TS08's.
- The scene case's 58 of 59 onsets, pattern swing 66% and no Track Swing: Improved AMP alone 58 (the same 1108.688 ms
  difference), the 10 modules 58, Improved Modulation alone 59, Dice Lock alone 59, voices base + Track Swing 59. So
  Improved AMP's as well.
- HH Alloy: a voice's hit comes from stock's trig in the audio interrupt (`modwerk/voice.h`), the trig Track Swing
  times, so its hats should follow a track's swing; not measured (the regression kit has no HH Alloy track).

## 2026-12-22: TSM2, TSM1 without Improved AMP

- The owner dropped Improved AMP (always on; reads saved HLD, ATK, DEC, REL and OVR bytes on new curves).
- Set: Track Swing 0.4.3, Dice Lock, Euclid Accents, Filter Hz, HH Alloy, Improved FLTR, LFO RND, Light Taps, Quick
  Trig Conditions, Improved Modulation, from the vendored catalog at Modwerk `0a7bb2d8`, on the voices base `93c5cf27`.
  Linked with `--lock-in firmware/builds/TSM1.lock.json`; the new lock's fields, layout and ancestors equal TSM1's, so
  patterns and projects saved on TS08 or TSM1 read the same. `firmware/builds/TSM2.syx`, sha256
  `e46af74a78b0c1a08b9b60d8972b98030b94ee839489432ef8a1d7bcac8eca96`, lock `TSM2.lock.json`. Not flashed.
- rytm-emu (card copy `firmware/emu/tsm2.img`, snapshot `tsm2-boot.snap`): `regress.sh` identical to TS08's: all
  verdicts OK, every same-hits case SAME within 0.042 ms (BT plays; scene case 59 / 59), pattern change as stock, clear,
  undo, paste as TS08, 129 patterns at PTN. Popup after knob A 17 clicks and LEVEL 5: byte-identical to TS08's.
- Remaining modules by how far they move stock, from their READMEs: Improved Modulation (0.8.0-experimental) changes
  stock chords (PERF + PLAY clears instead of starting, PERF + RECORD / STOP copy and paste, FIX or CHRO + PLAY clears
  links, PERF + knob edits locks) and RECORD + YES writes performance moves into the pattern, lengthening tracks;
  Quick Trig Conditions (0.2.0-experimental) takes trig + UP / DOWN / FILL in GRID RECORDING; Improved FLTR, HH Alloy,
  Dice Lock (0.1.0-experimental) act only when chosen or gestured; Light Taps off by default; Euclid Accents 1.2.0,
  Filter Hz 1.3.1 (display only) and LFO RND 1.2.0 opt-in or display.

## 2026-12-22: TSM3, TSM2 with HH Alloy following notes (local change)

- HH Alloy 0.1.0 ignores the note: its hit and render read TUN, DEC, STK, COL and velocity, never the base's
  `mw_voice_play.ratio` (Mono Synth, Rave Stab and Analog BD read it). Correction to an earlier answer: TUN moves the
  playback by 5/16 of its 3/8 semitone, about 0.117 semitone (11.7 cents) a step (`ha_rom_step`; TESTING: -750 and
  +738 cents at 0 and 127), so a semitone is about 8.5 TUN steps.
- Change (worktree `external/modwerk-hh`, local branch `hh-alloy-chro`, commit `54f6acf24` on `0a7bb2d87`, not
  pushed, not for the PR): `ha_rom_knobs.ratio` from `p->ratio`; `ha_rom_render`'s step is
  `qmul(ha_rom_step(tune) << 3, ratio)`, exactly the old step at ratio 1.0 (Q28). Version `0.1.1-chro-local`; evidence
  tier `none` (no hardware test of this version); `retainedUiVersion` `0.1.0-experimental` (page and list unchanged, the
  author's screenshots kept). README: one line on notes.
- Before the change, the unmodified module rebuilt to the shipped package's code byte for byte (only the catalog
  description differs). Host tests (`tools/run_host_test.sh`, UBSan): the 21 checks pass, plus three new: notes 48, 60, 72
  end at 993.3, 497.2, 249.1 ms; a fifth reads 698.3 cents faster; +35 semitones plays, peak 0.47.
- Package `firmware/builds/packages/hh-alloy-0.1.1-chro-local-os1.74.elemod`, sha256
  `d189123a420649799e4cba3c6f5e5d02a3d532e0cef6b46242cbe6286e2e9a33`, two builds identical, the committed source gives
  the same. Against 0.1.0: the description and relocation offsets (code 12 to 32 bytes longer).
- `firmware/builds/TSM3.syx`, sha256 `c01c460b0bcc13fee9a3d82554440b78a9510a865ac1120d69ec8ef7b771eea6`: TSM2's set with
  this package, `--lock-in TSM2.lock.json`; lock `TSM3.lock.json` equivalent to TSM2's. Not flashed.
- rytm-emu (`tsm3.img`, `tsm3-boot.snap`; `/tmp/hha/chro.py`: CH track, CC 15 41, the module's neutral voice path,
  CH/OH voice from `--usb-wav`, a hit's length to -50 dB): MIDI notes on the auto channel 24..59 play -12 to +23
  semitones on TSM3 (each within 0.02), MIDI 36 the unshifted pitch; TSM2 plays all at one length. 60 and up are silent
  on both (stock's range). CHRO mode, the 12 pads: TSM3 0 to +11 semitones within 0.01; TSM2 one pitch. MIDI 36:
  CH/OH voice and MAIN L sample for sample identical to TSM2 (335,968 samples, 0 differ). `regress.sh` the same as
  TS08's.
- Not tested: on a unit; a trig's NOTE lock and slides in a pattern (the base recomputes the ratio each block, so a
  slide should glide); low notes' cost (one more multiply a block).
- 2026-12-22, more TSM3 tests in rytm-emu. A NOTE lock (`/tmp/hha/lockrun.sh`: GRID RECORDING, step 5's existing CH
  trig held, knob A 7 x 4 counts: the screen reads D#3 (+3), inverted), then PLAY: TSM2 and TSM3 differ only at step 5,
  once a bar (6974.7 and 8864.7 ms); TSM3's hit matches TSM2's read +3.00 semitones faster (`lockdiff.py`, 1.2 %
  residual); every other hit sample for sample the same. A zero-crossing pitch estimate (`chro2.py`) proved too
  coarse (0, +1, +4, +6, +8 read as 0, +2.7, +4.0, +5.2, +7.0), so stock CH CLASSIC's response to CHRO stays unknown.
- The author's intent: chevyone's first commit (`175dcf128`) gave the synth engine the ratio with "not used: a hat's
  pitch is TUN"; the ROM voice shipped without it. The same author's Mono Synth and Rave Stab follow notes; Analog BD
  (repeat98) transposes by the note in chromatic mode. TUN's playback range is +-7.5 semitones; notes reach -12..+23 by
  MIDI (measured), and the base allows -48..+35.
- 2026-12-22, stock CB CLASSIC in CHRO mode (TSM2, rytm-emu's analog model, CY/CB voice of `--usb-wav`,
  `/tmp/hha/chro3.py` with STOCK=1 TRACK=CB): the pads raise the pitch a semitone each. Against SD, matched by resampling:
  CP +2.00, BT +3.30, LT +4.10, MT +5.30, HT +6.10, CH +6.85, OH +7.85, CY +8.95 (expected +2..+9); RS and CB fit
  poorly (the analog oscillators' phase is not reset, residuals 30 to 110 %). BD's hit was not caught.

## 2026-12-22: TSM4, TSM3 with HH Alloy TAPE / FIX (local change)

- Why: on TSM3 a higher note also shortens HH Alloy (a sample's repitch), while stock's analog machines keep their
  decay when pitched (CB CLASSIC by pads, above). The user asked for both behaviours on a switch, with neither the note
  nor TUN changing the length in the fixed one.
- Change (worktree `external/modwerk-hh`, branch `hh-alloy-chro`, commit `d13ae6a56` on `54f6acf24`, not pushed, not
  for the PR), version `0.1.2-fix-local`, evidence tier `none`: two types through the base's type mechanism
  (`mw_voice.types` 2, a tap of A, as SY RAVE's on slots 40-42; the bottom bar names TAPE or FIX; A stays TUN, its long
  name "Tune, the length follows" / "Tune, the length stays"). TAPE, the default, is the old render path. FIX: two read
  heads at the pitch, each restarting in turn at an anchor that advances at the hit's own speed, crossfaded over 16 ms
  (24 blocks); the first 16 ms are head A alone from the hit's start (the strike as TAPE), and FIX stays on one head
  until the pitch leaves 1.0. The crossfade keeps the power of heads that correlate 0.45: equal-power (sin) swelled
  1.3 to 1.9 dB mid-crossfade and linear dipped 1.0 to 1.9 dB on the host, because the heads read the hat's low end and
  DC a few ms apart; `x / sqrt(x^2 + (1-x)^2 + 2 rho x (1-x))` at rho 0.45 leaves at most 0.83 dB over the cycle
  (`tools/gen_tables.py`, `ha_fade_tab`).
- Saved sounds open in TAPE: the type lives in the sound's `mw_voice_type` field (sound 0/3, in the lock since TS08);
  with one type before, a tap could only store 0, and no other typed voice is in this set. The base does not reset the
  type on a machine change.
- Host (`tools/run_host_test.sh`, UBSan): the 24 checks pass, plus six: FIX at its own pitch is TAPE sample for
  sample; FIX's first 16 ms are TAPE's at a fifth up; no step larger than TAPE's (0.465 vs 0.522); notes -12..+12 and
  TUN 0 / 127 end within 15.1 ms of the hit at its own pitch at DEC 127 and 90; the level swings at most 0.83 dB over
  the heads' cycle; a new hit restarts the heads. TAPE against 0.1.1 (`/tmp/hha/tape_dump.c`): 336 hits x 64,000
  samples with a retrigger and a TUN move, byte for byte identical. FIX's mean level against the hit at its own pitch:
  within 0.5 dB at DEC 127 for -12..+12; with a short DEC (30) 1.3 to 2.6 dB lower, 4.5 dB at +24.
- Package `firmware/builds/packages/hh-alloy-0.1.2-fix-local-os1.74.elemod`, sha256
  `57cec1ca48f6a819751368d54e75d8c7512f423d499630a4113783e9cadaaa3e`.
- `firmware/builds/TSM4.syx`, sha256 `dd18ea75d39e7644d085dece7294dc46f884b800df0065cc785a0cbf1fd88121`: TSM3's set with
  this package, `--lock-in TSM3.lock.json`; `TSM4.lock.json`'s fields, ancestors and layout identical to TSM3's. Not
  flashed.
- rytm-emu (`tsm4.img`, `tsm4-boot.snap`; `/tmp/hha/fix.py`, chro.py plus `TAP=n`: SRC, then PUSH_A n times): MIDI
  notes 24 30 36 43 48 55 at DEC 127. TAPE: 991.9 701.5 496.1 331.1 248.0 165.5 ms, TSM3's exactly, and the whole run's
  CH/OH voice sample for sample TSM3's. FIX (one tap): 506.5 502.7 496.1 490.7 487.8 485.2 ms; every hit's first 16 ms
  TAPE's sample for sample, note 36 whole. Two taps: TAPE again. Screens `out/ui/hh-alloy/synth-tsm4-fix.png` and
  `synth-tsm4-tape.png`: bottom bar FIX / TAPE, A still TUN. `regress.sh` (`out/hits/regress-tm4.log`) the same as
  TSM3's.
- CPU, the base's `mw_voice_meter` for slot 41 (marker `0xab0cc0de` at `0x47b55d00` in TSM4's RAM, found in the
  snapshot's DDR; `DTBOOT_PEEK`), the same six notes: ticks a block TSM3 1241 (max 1531), TSM4 TAPE 1407 (+13 %, max
  1697; the table read and the strike / tilt / envelope now run as two passes over a block), FIX 2149 (+73 %, max
  2534). The emulator's timer is not cycle-exact; scaled by the author's unit figure for this code (2.27 % mean, 3.06 %
  dearest block), FIX would be about 3.9 % mean and 5.1 % at its dearest block per voice ringing, TAPE about 2.6 %.
- Not tested: on a unit (sound, CPU, the tap and the type surviving a project save and power cycle, which the base
  does for SY MONO by the author's report); FIX with slides or TUN turned mid-hit by ear.

## 2026-12-22: TSM5, TSM4 with STR on E instead of the tap (local change)

- Why: the user preferred a knob to a tap (a number, lockable per step, a MIDI CC), as the Octatrack's TSTR.
- Change (worktree `external/modwerk-hh`, branch `hh-alloy-chro`, commit `7d2c7a9d0` on `d13ae6a56`, not pushed, not
  for the PR), version
  `0.1.3-str-local`: the type mechanism and the tap removed (`mw_voice.types` 1); E (sound index 16, CC 23) is STR,
  "Stretch", 0..127, default 0; the hit takes FIX from 64 (`ha_rom_hit` keeps it in the voice, so turning STR during a
  hit leaves that hit as it started). Host checks: the 31 pass, one new (STR to FIX 100 ms into a TAPE hit).
- A 0..1 record failed first in rytm-emu: no pointer travel on the base's plain dial, and a step down after a step up
  did nothing. 0..127 with a threshold replaced it.
- Package `firmware/builds/packages/hh-alloy-0.1.3-str-local-os1.74.elemod`, sha256
  `39f181e1a57302c9fb36d30915c56b690af725fb6575239658024df8870c9b30`; `firmware/builds/TSM5.syx`, sha256
  `b3d60f2bf81898b1ef45bc3cd97eaa0da01b092e2a3da253b70ae1ba20280b95`, `--lock-in TSM4.lock.json`, layout identical
  (built in `out/scratch`, copied unchanged). Not flashed. Throwaway images in `out/scratch` for the question below,
  never to be flashed: `NEVER-FLASH-min.syx` (base and HH Alloy alone), `NEVER-FLASH-F.syx` and `NEVER-FLASH-G.syx`
  (STR on F or G).
- CC 23 at 0 and 63 played TAPE, at 64 and 127 FIX. Panel turns of E (and of F, G on the throwaways) seemed not to
  reach the voice: the screen showed 67 and the note played TAPE. The cause was the test, not the firmware. rytm-emu's
  `--nudge` queues one panel message a value step, 10M instructions (50 ms) apart in one queue for all nudges, two
  wake-up messages first on an idle encoder (`machine.rs` `nudge_steps`), whatever the spacing asked: 17 nudges of 8
  were about 138 messages, delivered 5700M to about 7080M. E's value was 28 when the note played at 6000M and 67 when
  that run ended at 6400M (`DTBOOT_PEEK` on the CH track's target `0x8000e870`, its smoothed copy `0x8000f46c` and
  engine word `0x8000fa68`, which hold index 16; an end-of-run SRAM diff of panel against CC differs only there).
  Notes after 6400M play FIX, 506.8 ms, as CC's 506.5. TUN and DEC seemed to work because any part of their turn is
  heard. The earlier "panel turns to 70, 100, 127 stay TAPE" are the same artefact.
- Step lock (`out/scratch/lockstr.sh`, TSM5, TUN 127 by CC so that FIX differs from TAPE): GRID RECORDING, step 5
  (empty in this pattern) held while E is nudged up, then PLAY. E's engine word reads 92 at step 5 and 0 elsewhere,
  the sound's STR stays 0. Against a take with a plain trig on step 5 (one tap of T5), the locked trig is the same for
  16.02 ms from its onset, FIX's mark, then louder (TAPE shortens at +7.5 semitones, FIX does not); every other step
  the same, in both bars. A take with every hit FIX (CC 23) does not match step 5 sample for sample: `ha_rom_hit`
  keeps the envelope and the colour filter from the hit it cuts, and that take's earlier hits are FIX.
- Tooling: freshly compiled host binaries in `out/scratch` were killed and removed, sandboxed or not, probably by the
  endpoint security software; not worked around (the ASan build of the TAPE identity tool ran, identical).
- Not tested: the dial's picture away from 0; on a unit.

## 2026-12-22: TSM6, TSM5 with HH Alloy 0.1.4-local (STR switch, F/G boxes, listed after HH LAB)

- F and G as stock's dithered boxes: `mw_voice.none` = `MW_VOICE_NONE(12) | MW_VOICE_NONE(14)`, the base's support
  from repeat98/modwerk#2402 (merged 3 December; the voices base `93c5cf27` was pinned 20 December, after it), which
  the author tried on a unit as HA23. rytm-emu, `out/scratch/NEVER-FLASH-none.syx` (base and HH Alloy alone): the
  SYNTH page shows the two boxes; CC 19 and 21 at 127 leave indices 12 and 14 as they were (on the minimal image
  without the change they wrote 127), turns of F and G do nothing, every hit the same, CC 23 still FIX.
- HH ALLOY right after the stock HH machines (HH BASIC, HH LAB) on both tracks: `home` 8 (CH) -> 9 (OH), as stock's
  HH BASIC and HH LAB. A track's list holds its own machines, then other tracks', then home -1's, each group sorted
  by section, ties in machine-number order. With home CH it sat between CH METALLIC and OH CLASSIC on CH's list. A
  first try with home 10 (CY) put it last on both lists, after CH METALLIC on OH's; the owner chose after HH LAB. Stock reads home only through `0x40007116`, and
  only the list builder (`0x400bebce`) references it (three sites; the table `0x401bf42c` has no other reference; in
  rytm-emu `--watch-read` saw it read only while the list was open). Note: `out/fw/*/section_3_MAIN_OS.bin` loads at
  `0x40000400`. rytm-emu lists after the change: CH: CH CLASSIC, CH METALLIC, OH CLASSIC, OH METALLIC, HH BASIC,
  HH LAB, HH ALLOY; OH: OH CLASSIC, OH METALLIC, HH BASIC, HH LAB, HH ALLOY, CH CLASSIC, CH METALLIC; CY's list
  without it (only the CH/OH voice runs it). HH ALLOY still plays on CH (CC 23 FIX: 506.5 ms).
- STR as a switch (0..1), drawn and named as stock's. Findings first: stock's two-value knobs (HH BASIC's RST id
  224, UT IMPULSE's POL, the sample's LOP, the delay's X) keep their widget in the RAM record (`0x419a4888 + 84 id`):
  word 4 the encoder profile (switches `0x417e37ac`: no acceleration, 6 counts a step; the plain dial `0x417e37e4`:
  acceleration 2, 3 counts), words 5-8 the value text (`%d` at `0x400fb4c0`; ON / OFF at `0x400fb56c`; NEG / POS at
  `0x400fb596`), 9-12 the picture (the switch `0x400fedf4`, the plain dial `0x400feaa4`), 13-16 common, 17-20 FUNC's
  jump. The callbacks' storage holds the same four flags for every widget, no parameter id. In rytm-emu stock's RST
  also takes two steps down after one up: the first step back is absorbed, so the 0..1 STR's "step down after a step
  up did nothing" (0.1.3 attempt) was stock's behaviour, not a fault; its real lacks were the picture and the text.
- Change: STR `0, 1, 0`, FIX when the knob is not 0. `ha_tick` (ev_tick, order 60, after the base's first-tick
  dials at 50) gives STR's record RST's profile, picture and jump whenever they differ, after checking id 224 is
  slot 24's index 14 with range 0..1 (else STR keeps the plain dial). `hh_alloy_params` (core_params, order 9, before
  the base's 10, as Rave Stab's) answers TAPE or FIX for slot 41's index 16 and passes the rest. `build.json`:
  `-DPARAM_RECORDS_AT=0x401bfbc8` for 1.74; `modwerk.module.json` lists `ev_tick`.
- rytm-emu (`out/scratch/NEVER-FLASH-none.syx`): the switch picture, off at rest; one step up: header STRETCH, FIX
  under it; a second step down: TAPE. Note 24: untouched TAPE 991.9 ms; CC 23 at 127, CC 23 at 1 and one panel step
  FIX 506.5 ms. Step lock on step 5 (`lockstr.sh`): the locked trig departs from a plain trig 16.02 ms after its
  onset, both bars. STR's record (389) after boot: RST's profile, picture and jump words.
- Caveat: a value saved on TSM5's 0..127 STR from 1 to 63 (TAPE there) plays FIX here.
- Commit `5550f9990` on `7d2c7a9d0` (worktree `external/modwerk-hh`, branch `hh-alloy-chro`, not pushed, not for
  the PR). Package `firmware/builds/packages/hh-alloy-0.1.4-local-os1.74.elemod`, sha256
  `636da19cdaaa532931c4201f74208149e7ffbebd94f274caeedab4b88ff9f964` (rebuilt from the commit: the same bytes).
- `firmware/builds/TSM6.syx`, sha256 `1e584555503df4c6906965558e87acee52f210676d164de66cf42e0b34fe86ea`: TSM5's
  set with this package, `--lock-in TSM5.lock.json`, layout identical. Checks: host tests all pass; rytm-emu cold
  boot (32 TRAP #0 only, as the scratch image), idle at 5000M 819657 against TSM5's 819678; the switch picture and
  TAPE/FIX; CC 23 at 127 FIX; panel steps landed before the note FIX; step lock departs at 16.02 ms, both bars; CH
  and OH lists with HH ALLOY after HH LAB. In rytm-emu on TSM6 a single nudge leaves stock's RST and STR alike
  unchanged (the switch profile's 6 counts against the nudge's 4); two flip both. Not flashed. Fallback TSM5, then
  TSM4; stock `firmware/stock/Analog-Rytm_MKII_OS1.74.syx` (cb0f99d6...).

## 2026-12-22: TSM6 flashed by the owner; HH Alloy 0.2.0-experimental prepared for Modwerk (not submitted)

- The owner flashed TSM6 and played about 30 minutes: HH ALLOY on CH and OH, after HH LAB; STR switch, F/G boxes;
  CHRO notes, TAPE and FIX by ear; locks; beside the other modules; project save and reload. Reported as working.
- Modwerk worktree `external/modwerk-hhpr`, branch `hh-alloy-0.2` on main `02a9cad11`, pushed to sn1c/modwerk: `0722797ad`
  (source, docs, emulator screenshots, cases, changelog), `ae37f76a8` (package
  `hh-alloy-0.2.0-experimental-os1.74.elemod`, sha256 `5999972f…1c6a`; field for field 0.1.4-local's but for version
  and description), `114d64179` (pin, vendor, version record, test procedure, verification). Modwerk's checks green.
- Test images, rytm-emu only, never to be flashed (`out/scratch/hh020/final`): `HA30.syx` `995b76c3…` (voices base
  `93c5cf27` + the package alone; the evidence and capture image), `NEVER-FLASH-HC10.syx` `088276b6…` (the same base
  + the pinned 0.1.0 package, for comparison); `out/procedure-hh-dev/hh-alloy.syx` `96d2a726…` (HA31, a voices
  development base `f88f4a32` from `machine:base --dev`, for the test procedure's step 5).
- Found: on 0.1.0, CC 23 writes 127 into E (index 16), panel turns do not; such a sound opens in FIX on 0.2.0 (now
  in README, changelog, manifest).
- Modwerk's workflow asks for the module author's OK before a pull request changing their module: asked chevyone
  (and repeat98 for the young-module exception) in repeat98/modwerk#3175. The draft PR's body waits in
  `out/scratch/hh020/pr.md`; no pull request until chevyone says yes.

## 2026-12-22: TSM7, TSM6 with Analog BD 0.2.3-experimental and HH Alloy as the 0.2.0-experimental package

- Analog BD (repeat98's 808/909 models, npp1993's Rytm port, MIT): Modwerk's vendored
  `analog-bd-0.2.3-experimental-os1.74.elemod` (sha256 `1251b3ca8e66…`), unchanged. Slot 36, BD ANALOG on the BD, SD
  and BT tracks only (three voices at most); 808/909 by a tap of encoder B, saved in the voice type field of the
  sound (TSM's lock has carried it since TS08). Declares no conflicts or requirements beyond the voices base.
- HH Alloy: `firmware/builds/packages/hh-alloy-0.2.0-experimental-os1.74.elemod` (`5999972f…1c6a`), field for field
  TSM6's 0.1.4-local but for version and description, so the owner's runs are of the package under review in #3175.
- Check first: TSM6 relinked from its inputs (`--lock-in TSM5.lock.json`) is byte for byte `firmware/builds/TSM6.syx`.
- `firmware/builds/TSM7.syx`, sha256 `c41487ca6b48f8824e4d4d52f20fe617502576126481836dbc2f39cedd94c62b`: TSM6's set
  with both packages, `--lock-in TSM6.lock.json`; `TSM7.lock.json` equals TSM6's (same fields, generation, nothing
  new or freed), so saved projects keep their data. Flash headroom 1142336 (TSM6 1155344), RAM spare 3727232.
- rytm-emu, cold boots without a card (`out/scratch/tsm7/check.py`, results in `t1`): only TRAP #0 exceptions; BD
  ANALOG after BD ACOUSTIC in the BD track's list; SYNTH page TUN TON ATK DEC / SWP LOW HI LEV, one tap of B: SWT.
  Two pad hits each, BD voice channel: 808 peak 0.349, 985.9 ms to -50 dB; 909 peak 0.445, 1482.4 ms; two taps give
  the 808 back sample for sample. HH ALLOY on CH: TSM7's voice channel is HA30's sample for sample.
- Not tested in the emulator: several BD ANALOG voices at once, 909 sound locks, saving and reloading the type (the
  author's AB04 tests on hardware cover the last two). Not flashed. Fallback TSM6, then TSM5; stock
  `firmware/stock/Analog-Rytm_MKII_OS1.74.syx` (cb0f99d6...).

## 2026-12-22: TSM8, TSM7 with Analog BD 0.2.4-local (LOW and HIGH no longer click when turned)

- Reported by users, reproduced by the owner: turning LOW while a hit sounds clicks. Cause: the desk's band weights
  (LOW, HIGH) were worked out once a 32-sample block and applied whole at its edge, a step in the low band.
- Change (`external/modwerk-abd`, branch `analog-bd-smooth` on main `c6ce27805`, commit `3a13c1096`, not pushed):
  `ab_dsp.c` keeps each voice's weights where its last block ended (`ab_voice.gl2`, `gh`, after `set[]`); a block
  moves them an eighth of the way to the knobs' (the knobs' own once under a step; about 5 ms to settle), stepping
  every sample (`ab_desk_k.dgl2`, `dgh` at 48 and 52; `ab_desk.s` step 3: two `add.l` a sample). A hit opens on the
  knobs, so unturned knobs and locks play as before. `tools/asm_check.py` now turns LOW and HIGH 8 steps at a time
  while each model plays.
- Local build: branch `analog-bd-local` (`4b34ab5ad`, `52e8db52c`, `f5be5b550`: version 0.2.4-local, evidence tier
  none, screens retained from 0.2.3). Package `firmware/builds/packages/analog-bd-0.2.4-local-os1.74.elemod`,
  sha256 `45f6a0db8926296cecfece57af7e33eabba33b31eaac9a5d4578cdf787f7b5be`.
- Checks: host renders (`out/scratch/abclick/measure.py`), energy above 2 kHz of (turned - untouched): 808 LOW one
  step -74.9 to -116.4 dBFS, 8 steps -56.1 to -97.7; 909 LOW one step -68.5 to -102.0, 8 steps -49.7 to -83.2;
  unturned knobs and knobs set before the hit bit for bit as 0.2.3. `compare.py` against repeat98's models: output
  identical to 0.2.3's (model path `sdk/octatrack/...`; the tool still names `octabam`). `asm_check.py` on main's
  voices base `10094e43`: saved registers, desk 134991, bodies 270544, click 13156, noise 31648 blocks, 0 differences.
- `firmware/builds/TSM8.syx`, sha256 `3a6c1703961784011a0ca8c62590aeb9947e36911cee1da3f77f8ba2ddc7357c`: TSM7's set
  with this package, `--lock-in TSM7.lock.json`, lock identical (TSM7 relinked from its inputs first: byte for byte).
  rytm-emu cold boots (`out/scratch/tsm8/check.py`, `t2`): LOW turned 8 up, 8 down, 1 up early in a hit, loudest
  5 ms above 2 kHz of (turned - still): 808 -80.5 (TSM7) to -102.4 dBFS (TSM8), 909 -67.3 to -102.0; HIGH -103 and
  -102 on both; untouched hits sample for sample TSM7's; only TRAP #0 exceptions. Listening files
  `out/scratch/tsm8/listen-*.wav`. Not flashed. Fallback TSM7, then TSM6.

## 2026-12-22: TSM8 flashed by the owner; Analog BD fix offered to its author and maintainers

- The owner flashed TSM8 and reported it working perfectly, the LOW click gone.
- Analog BD's author is repeat98, its maintainers repeat98 and npp1993, so Modwerk's workflow asks for their OK before
  a pull request: branch `analog-bd-smooth` (commit `3a13c1096`) pushed to sn1c/modwerk and the change offered in an
  issue on repeat98/modwerk (#3177). No pull request until they say yes; it would add version 0.2.4-experimental, the
  changelog entry and the test record. `analog-bd-local` (the 0.2.4-local build) stays local.

## 2026-12-22: TSM9, TSM8 with SY RAVE, SY MONO and SY KEYS

- SY RAVE: Modwerk's vendored `rave-stab-0.2.0-experimental-os1.74.elemod` (`ac7cb38abfce…`), slot 39, chevyone,
  author-hardware. About 5 % of the audio block per ringing chord, six together about 15 % (author's README).
- SY MONO: vendored `mono-synth-0.1.0-experimental-os1.74.elemod` (`64d9877cfa8b…`), slot 40, chevyone,
  author-hardware. About 4 % a voice at its dearest; stops rendering once its AMP has closed (not with DEC INF).
- SY KEYS: not in the library. chevyone's pinned package from draft PR repeat98/modwerk#2843 (head `e42039de0`),
  `firmware/builds/packages/sy-keys-0.2.0-experimental-os1.74.elemod` (`6512a2b2c2ff…`, the PR's vendor and import
  copies identical). Slot 37; about 9 points of the block for a three-note POLY chord, 1 for one note (author's
  unit). Subscribes `ev_amp_record`, which the voices base `93c5cf27` has. Caveat: a draft; if its slot changes
  before release, sounds saved with it load as DISABLE on that release.
- None of the three adds mod storage or declares conflicts. Check first: TSM8 relinked from its inputs, byte for byte.
- `firmware/builds/TSM9.syx`, sha256 `0e03b1ef9c691ef23165d8a88b01cd619d10e5af774f391f6935b1518b9c4de8`: TSM8's set
  with the three, `--lock-in TSM8.lock.json`, lock identical. Flash headroom 1133184, RAM spare 3707304.
- rytm-emu cold boots (`out/scratch/tsm9/check.py`, `t1`): SY KEYS, SY RAVE, SY MONO together in the SY section of
  the list; each SYNTH page (POLY SUB DEP POR / 8' DET RAT LEV, FREE; T-1 PCH CHD STR / WAV VOI DET LEV; T16 LFO MOD
  PLS / SAW SUB NSE LEV); a pad hit sounds on each (LT 0.044, SD 0.296, MT 0.114 peak); BD ANALOG, SY RAVE, SY KEYS,
  SY MONO and HH ALLOY hit together all sound; BD ANALOG and HH ALLOY alone sample for sample as on TSM8; only
  TRAP #0 exceptions. The emulator does not judge timing: CPU load with many voices ringing is the authors' figures
  only. Not flashed. Fallback TSM8, then TSM7.

## 2026-12-22: TSM9 flashed by the owner; firmware moved to `~/Projects/Personal/analog-rytm`

- The owner flashed TSM9 and played SY RAVE, SY MONO and SY KEYS: "They all sound super dope".
- `firmware/` (stock, builds, packages, emulator cards) moved to `~/Projects/Personal/analog-rytm/firmware`, a rename
  on the same disk; `firmware` here is now a link to it (`../analog-rytm/firmware`, excluded in `.git/info/exclude`),
  so every path in this log still resolves. All 99 files' sha256 identical before and after; stock `cb0f99d6…`.
- `analog-rytm` is the owner's private index repo: README, `firmware/SHA256SUMS`, lockfiles and link logs
  (the firmware itself stays out of git), and this repo, the owner's Modwerk fork and rytm-emu as submodules.

## 2026-12-22: Track Swing PR ready for review (repeat98/modwerk#3131)

- CI on `0a7bb2d8` had passed (12 checks). The maintainer bot asked for a unit pass on the build that ships, live
  recording or a note that it is untested, and the checklist.
- `main` had moved 138 commits and replaced the plain base `1ff3ad57` with `8c2aecf9` (runtime loader back in the
  release bases). Merged `main` into `track-swing` (`efeafc71`, no conflicts). `test:procedure` on `8c2aecf9`, label
  TS09: `9de588cb410dbfc333f515e5151882a2d64910c946b5e08caa3c81a7f5cdd64c`, field at track bit 0. In rytm-emu: cold
  boot to the kit screen, `regress.sh` as TS08p (every verdict OK, every same-hits SAME, pattern change, clear,
  undo, paste, 129 patterns at PTN), the three screenshots byte-identical. Kept as
  `firmware/builds/TS09p-procedure.syx` (in SHA256SUMS). Not flashed.
- Owner's unit result recorded as he gave it: TSM9 (voices base, Track Swing beside 13 modules), popup, a track's
  swing by ear, save, reload, power cycle all worked; live recording not tried. `9de588cb` itself not run on the
  unit; TESTING.md, the manifest, the verification record and the PR say so.
- `78f8647b`: those records. `pr:ready` passed (after its practice task); `pr:body` passed. Checklist ticked with
  the owner's OK, PR marked ready. CI on the new head waits for a maintainer's approval (`action_required`).

## 2026-12-23: SY ACID, a 303-style voice prototype (emulator only, nothing flashed)

- Module `acid-voice` 0.0.1-local in `external/modwerk-acid` (worktree on `acid-303-local` at `0a7bb2d87`, TSM9's
  Modwerk commit), uncommitted. Slot 42, voices BD SD RS BT LT MT. Band-limited saw and square, glide on slide
  trigs, louder on accent trigs. A site at trig_fire `0x4009b082` (8 bytes, stock sha256 `cf8007a9…`) stores each
  track's final flag word; on a slide trig on a slot-42 track it also sets the trig's length to 128 steps, so the
  AMP (HLD 0 follows LEN) stays open into the next trig. Host tests (`tools/run_host_test.sh`, UBSan) pass.
- Images in `out/scratch/acid/img`, TSM9's set plus the module, lock TSM9's (never to be flashed): AC01 (glide,
  accent, `0bb514c5…`), AC02 (+ slide holds the gate, `f4d3e078…`), AC03/AC04 (+ the voice's own 303 filter,
  AC04 with half the output gain, `3e54d191…`).
- rytm-emu, analog filter path (AC02): notes exact (C2 +0 cents with the filter open); slides glide (tau about
  20 ms) and hold the AMP through the next step, also across an empty step; no dropout or level step at the
  slid-to trig (square wave, open filter, three cases); accent +3 dB at ACC 64. Stock accent does nothing for this
  machine. The stock analog filter envelope restarts on every slid-to trig (a 303's does not).
- Software filter (AC04): Open303's structure (four one-poles, 150 Hz high pass in the feedback, cubic soft clip),
  envelope that a slide does not restart, accent sweep into the cutoff. Page TUN CUT RES ENV / DEC ACC WAV LEV;
  slide time fixed. `mw_voice_meter`, one voice playing a 303 line: 2.4 % of the audio block without the filter
  (AC02), 3.7 % with it (AC04), dearest block 3.8 %. Emulator instruction counts, not the unit's timing.
- Tuned against Open303 (MIT, commit `313bf0d9`, built on the host in `out/scratch/acid/ref`), AC05
  (`69ed00d6…`): its cutoff, env mod and decay mappings, its accent (15 ms lag into the cutoff, 200 ms decay, up
  to +11 dB), its amp envelope (1.23 s, a slide does not restart it), its TB_303 ladder (fitted coefficients,
  run at 96 kHz with the feedback gain refitted to 96 kHz), its 44 Hz, 150 Hz and 24 Hz high passes, and a 37 Hz
  high pass for its 7.5 Hz notch. Held C2 at CUT 64 RES 100: harmonics within 0.4 dB up to 2.6 kHz. The 303 line
  at six settings: steps within about 0.5 dB, brightness 4 to 53 cents darker (130 at the brightest setting:
  the oscillator's top octave). Not modelled: Open303 drops the accent's boost when the gate closes (the tail
  after an accented note is up to 9 dB louder here; the Rytm's AMP shapes it). `mw_voice_meter`: 7.2 % of the
  block (AC04 3.7 %). Line plays at -9.6 dBFS peak, no clipping. Listening files in `out/scratch/acid`.
- SY ACID A (slot 43, same module), AC07 (`cb256bbe…`): the voice without its filter, through the track's analog
  filter. Stock restarts the filter envelope on a trig whose final flag word has bit 9 (TRIG page ENV;
  `0x401210fa`, state array `0x42fb49b4`, a voice x 32); a pattern trig with ENV locked off (word `0x2000` set,
  `0x0200` clear) does not. ac_trig.s clears bit 9 in the stored word on SY ACID A's trig after a slide trig.
  rytm-emu, four slid C2s, closed resonant filter, ENV 127: the envelope runs on through the slides (centroid
  138, 71, 45 Hz) where plain trigs restart it every step. Slot 43's SYNTH page shows only A 9, C 10, D 11 /
  E 12, F 13 (LEV . TUN ACC / WAV SLD . .), so drive, accent decay and sub are fixed. Accent is level only (no
  filter accent). `mw_voice_meter` 1.9 % of the block. SY ACID on slot 42 unchanged (AC07 against AC05: the
  same samples, one block earlier). Stock's stored-pattern note: the note byte is the MIDI note + 12.
- SY ACID A's accent into the analog filter, AC08 (`b5755569…`): its engine adds the accent's sweep (the accent
  envelope, ADC 60, through Open303's 15 ms lag) x ACC, up to an octave, to the voice's FRQ word in the control
  frame (`0x800063c0` + 58 + 2 x voice; (FRQ - 0x4000) x 2, a semitone a FRQ step, so 6144 an octave). Stock
  rewrites the word each block and our sum reaches the frame: `DTEMU_FRAME_TRACE=58`, FRQ 40 (-12288), ACC 64,
  ENV 0: the word rises 0.42 octave on accents and returns to -12288. Audio: accented notes' centroid 139 to
  182 Hz from about 30 ms, plain ones unchanged; back-to-back accents start brighter (the sweep builds up).
- Renamed, AC10 (`7d64e78e…`): slot 42 SY ACID 303 (label A303, the voice's own filter), slot 43 SY ACID VCF
  (AVCF, the analog filter; "SY ACID A" above). The machine list fits 11 characters ("SY ACID ANALOG" showed as
  "SY ACID ANA"); digits draw in its font (rytm-emu screenshot).
- Square and slide checked against Open303, AC11 (`1f5cb4f3…`). The square had been an ideal 50 % one with no
  even harmonics; Open303's square303 is -tanh(70 x saw + 4.37), mixed in at half level: a hard rise half a
  period after the saw's fall and a tanh fall (-tanh(140 x phase)) at 31/32, high 47 % of the period, even
  harmonics about -20 dB. Now the same (a rational tanh in fixed point within the fall, a polyBLEP step above
  343 Hz). Held C2, filter open: WAV 127 and WAV 64 within 0.3 dB of Open303 up to the 12th harmonic (were up to
  4 dB off). The fixed slide (SY ACID 303) and SY ACID VCF's SLD default go from 40 (63 % in about 15 ms) to 62,
  the best fit to Open303's 60 ms glide (rms 0.48 semitone over the glide). rytm-emu, the 303 line on
  SY ACID 303 against Open303 at the same knobs: notes within about 1 dB, brightness within about 5 % except
  the note after the accented slide (+5 semitones at WAV 0; +7 on AC05); tails between notes follow the Rytm's
  AMP, not Open303's gate. `mw_voice_meter`: 7.0 % (SY ACID 303), 1.9 % (SY ACID VCF).
- SY ACID VCF moved from slot 43 to slot 38, AC12 (`57d48e01…`), for its page. A probe image (PRB1, a machine
  in 34, 35 and 38 labelled by sound index) read the free slots' SYNTH pages: slot 34 A10 D11 / E14 G13 H9 (B, C
  and F boxes from stock's page table), slot 35 A10 B13 C14 D11 / E15 F12 G16 H9 (E a switch), slot 38 A10 B12
  C16 D11 / E13 F14 G15 H9. On 38 SY ACID VCF reads TUN . . . / SLD ACC WAV LEV, SY ACID 303's places without its
  filter knobs, LEV a bar; indices 11, 12 and 16 have no knob. ac_trig.s's slot test follows. rytm-emu: the VCF
  line gives the same per-step levels and pitches as on AC11. The machine list sorts by slot within SY, so SY
  ACID VCF now sits between SY KEYS and SY RAVE. Decided with the owner: CUT and RES stay on SY ACID 303's SYNTH
  page; no drive knob (the track's OVR and the FX track's distortion follow both machines; Open303 has none).

## 2026-12-23: TM10, TSM9 with SY ACID (checked in rytm-emu, not flashed)

- Named TM10: the set's name is the version the unit shows, exactly four characters, so not "TSM10".
- `sets/TM10.json` (analog-rytm): TSM9's 15 packages plus `packages/acid-voice-0.0.1-local-os1.74.elemod`
  (built from the uncommitted module in external/modwerk-acid, as AC12), `--lock-in TSM9.lock.json`.
  `firmware/builds/TM10.syx`, sha256 `eee461a3c04a26e7bf3a33e05b3706fade95f033ea83d210552bf0cf84039b9d`, rebuilt
  byte for byte from the set. Lockfile identical to TSM9's (SY ACID adds no mod storage). Flash headroom 1126608
  (TSM9 1133184), RAM spare 3696360 (TSM9 3707304). Against stock only MAIN_OS differs; TM10's MAIN_OS is AC12's
  byte for byte, so AC11/AC12's SY ACID results stand for it.
- rytm-emu cold boots (`out/scratch/tm10/check.py`, `t1`): SY ACID 303 and SY ACID VCF in the SY list, their SYNTH
  pages, a pad hit on each (BD 0.124, SD 0.225 peak); BD ANALOG, SY RAVE, SY KEYS, SY MONO, HH ALLOY and both SY
  ACIDs hit together all sound. Alone, BD ANALOG, SY RAVE, SY KEYS and HH ALLOY are TSM9's sample for sample. SY
  MONO's hit landed 224 samples earlier on TM10 and differed 42 dB down; TSM9 against itself with the hit 224
  samples later differs the same, and with TM10's press moved to land in the same block it is identical (its
  free-running state follows the block count). A sequenced line with accents and slides (ac_trig.s runs on every
  trig) on BD ANALOG and on stock BD HARD: TSM9 and TM10 identical over 31.8 s. Only TRAP #0 exceptions.
- The emulator does not judge CPU timing: SY ACID 303 7.0 % of the block a voice, SY ACID VCF 1.9 % (instruction
  counts). Fallback TSM9. Recovery from a unit that does not boot needs a DIN MIDI interface, not yet owned.

## 2026-12-23: TM11, SY ACID 0.0.2-local, TM10's accent bug fixed (checked in rytm-emu, not flashed)

- TM10's bug: about every 8 bars stock's trig_fire for the next step runs before the current step's hit in the same
  tick, so SY ACID 0.0.1's hit took the next trig's flags and the next hit none: an accent or slide missed or
  moved. 15 such bars in a 5-minute line on TM10. Don't flash TM10.
- Fix (`machine.c`): the hit takes its flags from stock's word for the track's playing trig, `0x8000e53c + 4 *
  track`, written as the trig plays: the final flag word with bit 16 set for the sequencer's trigs, without it for a
  pad hit or a MIDI note (which play with none). `ac_trig.s` is unchanged; its word only serves the next trig's
  slide length. AC13 (the fix at 0.0.1, `e8db6a4e…`), AC14 (0.0.2-local, `dab1d706…`). Source committed as
  `d049abbad` on `acid-303-local` in `external/modwerk-acid` (local branch, not pushed).
- `sets/TM11.json` (analog-rytm): TM10's set with `packages/acid-voice-0.0.2-local-os1.74.elemod` (AC14's
  package), `--lock-in TSM9.lock.json`. `firmware/builds/TM11.syx`, sha256
  `eaa482949e3e6ec8c258e86404631da0a33f1471695dd1945a26a736a5abd9d6`; lockfile identical to TSM9's; MAIN_OS
  differs from AC14's only in four version-string ranges at `0x4000041f..0x4000048e`.
- rytm-emu on TM11 (`out/scratch/tm10`: `soak.py`, `plugins.py`, `card.py`; output in `t2`):
  - 5 minutes, SY ACID 303 and SY ACID VCF lines with BD ANALOG, SY RAVE, SY KEYS, SY MONO and HH ALLOY: no bar
    more than 1.5 dB off (TM10: 15); BD TSM9's sample for sample; only TRAP #0. `mw_voice_meter`: sum of means
    19.7 %, of maxima 23.0 % (SY ACID 303 7.0 / 7.4 %, SY ACID VCF 1.9 / 2.3 %). Other tracks differ from TSM9
    only through the random state that every machine pick moves (TSM9 with the same picks does the same).
  - Plugins: Euclid Accents' OR* accents reach SY ACID (-24.2 against -30.7 dB). Euclid Accents 1.2.0 accents
    every trig once PL1 >= 1 and drops slides in accent mode, the same on TSM9: someone else's module, to
    report. Track Swing 70 is pattern swing 70 sample for sample. 1:2 alternates, FILL plays and skips as set,
    STOP after a slide trig leaves no stuck note. Dice Lock holds CUT after release; on an empty VCF knob it
    changes nothing.
  - P-locks recorded on the grid: CUT on step 5 +16 % brightness, WAV on step 9 -17 %, SLD on step 4 a slower
    glide, every other step within 1 %; a lock on SY ACID VCF's empty B knob changes nothing. LT's LFO onto
    A303:Cutoff (the destination list names SY ACID 303's parameters "A303:"): a 3.18 Hz cycle, 6 a bar, as SPD
    48 x MUL 16 gives.
  - Card: TM11 on a fresh card, both SY ACIDs, knobs turned, trigs, SAVE KIT, power off (the firmware's own
    power-fail save), cold boot: the same knobs; LT's hit and line sample for sample, MT's within its
    time-dependent brightness (447 to 673 Hz from one snapshot by the hit's time alone). A state saved on TSM9
    (BD 36, SD 39, a knob, trigs) cold-booted on TM11: TSM9's sample for sample. TSM9 on TM11's card: LT and MT
    greyed and silent, no fault; after TSM9's own power-off TM11 boots both SY ACIDs back, LT sample for sample.
  - Emulator: `dtcard format` keeps the raw working-state slots (delete the image for an empty card); a cold
    boot's USB audio starts at no fixed clock (anchor on the first sound).
- Kept per REBUILD (image, lockfile, link log, `expect.sha256`, SHA256SUMS); TM10's and TM11's sets, lockfiles and
  packages committed in analog-rytm. Not flashed.

## 2026-12-23: TM12, TM11 without SY ACID VCF and without Dice Lock (checked in rytm-emu, not flashed)

- The owner's call: SY ACID VCF sounded bad and made no sense next to SY ACID 303; Dice Lock not wanted. On a
  unit (rytm-emu) the default kit's AMP is HLD note / DEC infinite on every track, so a held CHRO key changes
  nothing until AMP DEC is turned down; then SY ACID 303 plays while held and stops on release, fading as Open303
  does (about 8 dB a second) while held.
- SY ACID 0.0.3-local (`f366b7bdf` on `acid-303-local`, local only): slot 42 alone; `ac_trig.s` sets the slide
  trig's length on slot 42 only; the accent sweep into the analog filter's FRQ word (`ac_frq_offset`) and its host
  test go. Host tests pass. AC15 (TSM9's set + 0.0.3, Dice Lock still in), package `c799c445…` before the commit.
- Dice Lock 0.1.0-experimental out of the set. It has no field in the lockfile (the five: core's voice type, LFO
  RND, Track Swing, Euclid Accents, Light Taps); values it rolled are plain p-locks and stay in patterns.
- `sets/TM12.json` (analog-rytm): 15 packages, `--lock-in TSM9.lock.json`. `firmware/builds/TM12.syx`, sha256
  `5d54dbdb1e93e39d42187c0d5690743c27694c8e638967c381d20f547d447f7e`; lockfile identical to TSM9's.
- rytm-emu (`out/scratch/tm10`, snapshots with SY ACID 303 on LT and MT, `TM11b` the same on TM11):
  - 30 s, every track playing: SY ACID 303 on LT, BD ANALOG and SY RAVE identical to TM11; SY KEYS, SY MONO,
    HH ALLOY and MT differ 37 dB or more down. AC15 between them splits it: removing either module alone gives
    such differences on those tracks, which follow free-running state (MT's modulation, SY MONO's block count,
    SY KEYS' timing) that any image change shifts, as seen on TSM9 and TM10.
  - 5 minutes against TSM9 (`soak.py 300 TM12`): no bar more than 1.5 dB off on either SY ACID 303 line; BD
    TSM9's sample for sample; only TRAP #0; SY ACID 303 at most 7.3 % of a block.
  - Machine list: SY KEYS, SY RAVE, SY MONO, SY ACID 303, no SY ACID VCF. Dice Lock's gesture (hold B's push, turn
    LEVEL) only sets the track level, as stock: every voice channel identical to no gesture.
  - Cold boot on TM11's saved card (SY ACID 303 on LT, SY ACID VCF on MT): LT's hit and line sample for sample;
    MT greyed and silent, no fault. A track saved with SY ACID VCF needs another machine on TM12.
- Kept per REBUILD; TM12's set, lockfile and the 0.0.3 package committed in analog-rytm. Not flashed.

## 2026-12-23: TM13, TM12 with SY ACID 0.0.4-local and ACID GEN (checked in rytm-emu, not flashed)

- The owner's ask: a slide and a randomised bassline on SY ACID 303. Slides are trig flags (GRID RECORDING,
  FUNC + BANK H = SLIDE, the trig key); SY ACID 303's glide follows the next trig's NOTE, while TUN locks slide as a
  stock parameter slide (linear over the whole gap), so notes beat TUN locks for acid lines.
- ACID GEN (`src/gen.c`, SY ACID 0.0.4-local, `5b7499de9` on `acid-303-local`, local only): on an SY ACID 303 track,
  SRC pressed again on the SYNTH page opens it over the page, again closes it. Stock's SRC key never steps the
  core's page lists (`core_view_pages` with view 0 added nothing, on HT as on LT), so the module takes the press
  itself while the SYNTH page (vtable `0x401e37ac`, page 0) is the top view under the see-through ones.
  A ROOT, B SCALE (MIN PHR DOR PENT MAJ CHR), C OCT, D LEN, E DENS, F ACC, G SLD, H SEED; each turn writes the line
  over the track's 64 steps (trig word `0x0381` plus accent/slide, note, condition none) with one notice. Every
  choice rolls per step on its own, so DENS adds and removes notes without moving the rest. Step 1 always a trig;
  slides only before a trig; a second accent in a row at a quarter of ACC. NO restores the trig words, notes and
  conditions as they were before the first turn; YES keeps the line; locks are left alone (owner's call). The
  build needs `-fno-late-combine-instructions` (the SDK's ColdFire check).
- `sets/TM13.json` (analog-rytm, `6a2cf5c`): TM12 with acid-voice 0.0.4-local (package `67703b25…`).
  `firmware/builds/TM13.syx`, sha256 `72d0884bca1c8b6cd9c86db9d9e3f1458484aae31b9839075667b80fc26a4074`;
  lockfile identical to TM12's.
- rytm-emu (`out/scratch/tm10/gen.py TM13`): SRC opens and closes it; BD's SRC does not; turns write the line, NO
  restores the four user trigs exactly, YES then NO keeps the line, SRC out keeps it, LFO then SRC shows the SYNTH
  page and SRC again ACID GEN; a SEED turn while playing rewrites the line as it plays; on a fresh card the line
  survives the power-fail save and a cold boot. `soak.py 300 TM13`: as TM12 (both SY ACID 303 lines within 0.56 dB,
  meters unchanged); only TRAP #0.
- Kept per REBUILD. Not flashed.

## 2026-12-23: TM14, TM13 with SY ACID 0.0.5-local (checked in rytm-emu, not flashed)

- From the owner's look at TM13's screens: ACID GEN's title sat on rows 5-9 and spilled out of the header's box
  (stock's kit name is on rows 2-6; the earlier "one pixel lower" went the wrong way); the knobs ran with stock's
  speed-up (8 quick detents took LEN 16 to 1); accents and slides were hard to see in the line.
- SY ACID 0.0.5-local (`176dade79` on `acid-303-local`, local only): the title on rows 2-6; LEN a step a detent,
  OCT, DENS, ACC and SLD 5 % a detent whatever the knob's speed, SEED with stock's speed-up, ROOT and SCALE as
  before; accents three rows tall, a slide runs to its step's end and climbs or falls to the next note.
- `sets/TM14.json` (analog-rytm): TM13 with acid-voice 0.0.5-local (package `d5c91739…`). `firmware/builds/TM14.syx`,
  sha256 `b5510622f6b2a424358d4b2bd3075b8877473161c9145de159f7301317649493`; lockfile identical to TM13's.
- rytm-emu: `gen.py TM14` passes as on TM13 (the turned line differs only by DENS's new steps); screens in
  `out/scratch/tm10/t2/shots/TM14-*.png`; `soak.py 300 TM14` as TM13; only TRAP #0.
- Kept per REBUILD. Not flashed.

## 2026-12-23: TM15, TM14 with SY ACID 0.0.6-local (checked in rytm-emu, not flashed)

- From the owner: ACID GEN behind SRC's second press took that press from stock (SRC twice opens the machine list),
  and a line cleared stock's swing trigs (every even step) on the steps it left empty. The owner chose AMP pressed
  twice for ACID GEN and to leave the pattern's swing alone.
- SY ACID 0.0.6-local (`e3fec8fb8`, `16013e74d`, `9bf633a08` on `acid-303-local`, local only): ACID GEN is a page
  in AMP's core page list (`core_view_pages`, page 18, shown on SY ACID 303 tracks only); SRC is untouched. A line
  writes only the trig, accent and slide bits of each step. Slides unchanged (note glide, about 48 ms; the owner's
  slow slides came from TUN locks in their own patterns).
- `sets/TM15.json` (analog-rytm): TM14 with acid-voice 0.0.6-local (package `6355da0a…`). `firmware/builds/TM15.syx`,
  sha256 `8ddeea8afb077878e0b82f2f13a90991230f8dc73077b767abfe7cc114bdcf0f`; lockfile identical to TM14's.
- rytm-emu: `gen.py TM15`: AMP twice on LT opens ACID GEN, AMP again returns to AMPLITUDE, BD never shows it, SRC
  twice on LT stays on SYNTH; lines, NO, YES, play and power-off as on TM14, swing on every even step throughout.
  Screens in `out/scratch/tm10/t2/shots/TM15-*.png`; `soak.py 300 TM15` identical to TM14; only TRAP #0.
- Kept per REBUILD. Not flashed.

## 2026-12-24: TM16, TM15 with SY ACID 0.0.7-local (checked in rytm-emu, not flashed)

- From the owner: generated lines sounded boring next to hand-made ones (TUN locks). The line sat in one octave
  above a fixed C2 and picked its notes evenly. The owner turned down a RANGE knob and two-way OCT jumps, and chose
  ROOT with its octave (asked for C0 to B4) plus strong notes favoured and accents on octave jumps.
- Measured in rytm-emu (TM15, SY ACID on LT): stock plays note bytes 36 (C1, 32.7 Hz) to 95 (B5) at their pitch;
  every note below 36 sounds at one wrong pitch and every note above 95 at B5. So ROOT is C1 to B4, not C0.
  TUN is no transpose: 3/16 semitone a step, in key only every 16 steps, +11.8 semitones at most.
- SY ACID 0.0.7-local (`178a65492` on `acid-303-local`, local only): ROOT a semitone a detent, C1 to B4, shown as
  e.g. F#2 (default C2, as before); a note above B5 drops an octave. Past the root's 30 %, the scale's 3rd, 5th and
  7th come three times as often; an accented note takes the octave up twice as often as OCT, a plain one less, so
  OCT stays the share (host, 1000 seeds, OCT 20 %: 19 % of notes, 40 % accented, 12 % plain).
- `sets/TM16.json` (analog-rytm): TM15 with acid-voice 0.0.7-local (package `105e38e1…`). `firmware/builds/TM16.syx`,
  sha256 `0dcbaa62d9f6ea6333c7b1b8c7162fdad6b65dcb2cf11fd4379c0098a5b9de51`; lockfile identical to TM15's.
- rytm-emu: `gen.py TM16` as TM15 plus ROOT at C1 and B4 (notes 38-58 and 85-93); played lines at C1 and B4 sound
  each note within 0.15 semitone; screens in `out/scratch/tm10/t2/shots/TM16-*.png`; `soak.py 300 TM16` identical
  to TM15; only TRAP #0.
- Kept per REBUILD. Not flashed.

## 2026-12-24: TM17, TM16 with SY ACID 0.0.8-local (checked in rytm-emu, not flashed)

- From the owner: OCT bigger, jumping down as well as up (one octave each way, chosen over two-octave jumps).
- SY ACID 0.0.8-local (`9384d08d1` on `acid-303-local`, local only): OCT is still the share of notes that leave the
  root's octave, now half down, half up; a jump past C1 or B5 goes the other way. The line is drawn from an octave
  under the root, three octaves up. Host, 1000 seeds, ROOT C2, OCT 20 %: 19 % of notes jump, 9 % down, notes 36-70.
- `sets/TM17.json` (analog-rytm): TM16 with acid-voice 0.0.8-local (package `5036a48c…`). `firmware/builds/TM17.syx`,
  sha256 `ce368cdf4fedd647c3b54a9c1a8846ff36827205cb51877418d147637dcfab3d`; lockfile identical to TM16's.
- rytm-emu: `gen.py TM17` passes (drops show, e.g. step 1 to C1 in the turned line); played lines at C2, C1 and B4
  (OCT 50 %) sound each note within 0.15 semitone; screens in `out/scratch/tm10/t2/shots/TM17-*.png`;
  `soak.py 300 TM17` identical to TM16; only TRAP #0.
- Kept per REBUILD. Not flashed.

## 2026-12-24: TM18, TM17 with SY ACID 0.0.9-local (checked in rytm-emu, not flashed)

- From the owner: SLD 100 % made the line go silent. Reproduced on TM17 (`out/scratch/tm10/gsld.py`): with DENS
  100 % every step slid into the next, round the loop too, so the voice's envelopes (Open303's: a slid-into note keeps
  them) never restarted; LT's peak a bar 0.245, 0.014, 0.003, then 0. DENS 70 % was fine (rests break the chains).
- SY ACID 0.0.9-local (`377140d82` on `acid-303-local`, local only): at most three slides in a row, counted round
  the phrase's loop (the owner's pick over two, or retriggering the voice). Host, 1000 seeds, LEN 1-64: longest run 3;
  SLD 100 % still slides 60-75 % of trigs. The voice and hand-placed slides are unchanged.
- `sets/TM18.json` (analog-rytm): TM17 with acid-voice 0.0.9-local (package `e1c95e85…`). `firmware/builds/TM18.syx`,
  sha256 `e413593056ec6e57278ac10f4be98188ce0a0510ad8ba6407b7a4df22d850662`; lockfile identical to TSM9's.
- rytm-emu: `gen.py TM18` as TM17; `gsld.py TM18 100`: LT's peak 0.24-0.28 every bar for 33 bars; `groot.py TM18`
  within 0.15 semitone; screens in `out/scratch/tm10/t2/shots/TM18-*.png`; `soak.py 300 TM18` identical to TM17;
  only TRAP #0.
- Kept per REBUILD. Not flashed.

## 2026-12-24: TM19, TM18 with SY ACID 0.0.10-local (checked in rytm-emu, not flashed)

- From the owner: on ACID GEN, selecting another track left the AMP page empty. Reproduced on TM18
  (`out/scratch/tm10/gtrk.py`): with BD selected the AMP view stayed on ACID GEN's page (18), hidden for BD, and
  stock drew only empty knob boxes; core's page key skips a hidden page, but a track change leaves the view as it is.
- SY ACID 0.0.10-local (`c2c9e2ae8` on `acid-303-local`, local only): each tick, with the AMP view in sight on ACID
  GEN and a track that isn't SY ACID 303 selected, the view goes back to its first page (stock's AMPLITUDE) and
  redraws (0x40078580, as sample-layer's TRANSIENT page does).
- Noted: the newer base's SEND page (sendbus.c in the SDK) also uses page id 18; the base in these sets (93c5cf27)
  doesn't contribute it, so nothing clashes here. ACID GEN needs another id before it meets that base.
- `sets/TM19.json` (analog-rytm): TM18 with acid-voice 0.0.10-local (package `df12d243…`). `firmware/builds/TM19.syx`,
  sha256 `19686cf82621d0ff8fc629055c25001b68b23a41ebc0b95bdb3ea8311391dbac`; lockfile identical to TSM9's.
- rytm-emu: `gtrk.py TM19`: BD selected on ACID GEN shows BD's AMPLITUDE, LT again AMPLITUDE, AMP twice on BD stays
  there; `gen.py`, `gsld.py`, `groot.py` as TM18; `soak.py 300 TM19` meters identical to TM18, TRAP #0 only
  (67127 against 67125).
- Kept per REBUILD. Not flashed.

## 2026-12-24: TSMA, TSM9 with Project Name Fix (checked in rytm-emu, not flashed)

- From the owner: a loaded project shorter than NEW PROJECT saves as 303 ACIDECT. Stock OS 1.74 (`cb0f99d6…`),
  reproduced in rytm-emu (`out/scratch/project-name/repro.sh`: save PRESETS, CREATE NEW, load it; SAVE PROJECT AS
  offers PRESETSJECT). The project load (0x4000cd2e) copies the loaded name with set_name (0x4002b794) at
  0x4000cda2 without clearing the 16-byte field; set_name strncpy()s only the name's length. Its five other
  callers clear the field first (0x40097c40). 0x4000cda2 runs at power-on and at LOAD PROJECT, not on save or
  CREATE NEW. No stock branch lands inside the 6-byte site.
- Module `project-name-fix` 0.1.0-local (`945ad5d44`, branch `project-name-fix` in `external/modwerk-pnf`, from
  Modwerk `ec729211f`; local, not pushed): a jsr site at 0x4000cda2 (stock sha256 `8ced7638…`) to a function that
  clears the field's n bytes, calls set_name, and puts them back if it returns 0 (stock leaves the field then).
  No storage, no events. Package `080b442c…`.
- Modwerk's module guide: a change that only fixes stock belongs in the machine's base draft, not a module. So
  upstream it goes to `base/analog-rytm-mkii-next` (no draft open; #3176 merged 22 Dec), after the unit check.
- `sets/TSMA.json` (analog-rytm; "TSM10" is five characters): TSM9's 15 packages plus this one, `--lock-in
  TSM9.lock.json`. `firmware/builds/TSMA.syx`, sha256 `653b8bff6f3b8b762c5845d69cdf660ab32a213feb6eaab57ed754de61fc4004`;
  lockfile identical to TSM9's.
- rytm-emu: repro.sh on TSMA offers PRESETS. Same run with `--power-off 17000M` after the load, then a cold boot
  on that card: TSMA offers PRESETS, stock PRESETSJECT (its power-fail save keeps the wrong name).
  `out/scratch/tsma/check.py`: BD ANALOG, SY RAVE, SY KEYS, SY MONO and HH ALLOY alone and all five together
  identical to TSM9 sample for sample; TRAP #0 only, the same counts.
- Kept per REBUILD. Not flashed.

## 2026-12-24: TM20, TM19 with SY ACID 0.0.11-local (checked in rytm-emu, not flashed)

- From the owner (on TM19, flashed): generated lines sound worse than hand-made ones. Compared with David Whiting's
  Endless Acid Banger (github.com/vitling/acid-banger, `src/pattern.ts`): it keeps to small note sets and weights
  steps by their place in the bar; ACID GEN used every scale note and the same chance on every step.
- SY ACID 0.0.11-local (`420263844` on `acid-303-local`, local only): SEED picks one to four scale notes besides the
  root (3rd, 5th and 7th favoured), the root 40 % of the notes; DENS fills beats first, then every third step, the
  other even steps, the odd ones last (100 % every step). Defaults DENS 50 %, SLD 15 %. Host statistics in TESTING.md
  (`out/scratch/acid/genlines.c`). The owner listened to an AC36 line (`t2/listen/acid-gen-0.0.11-play.wav`) and OKed it.
- Homebrew's node 26.9.0 stopped starting (llhttp 9.4 gone after an llhttp 9.5 update); `brew upgrade node` to
  26.15.1 with the owner's OK.
- `sets/TM20.json` (analog-rytm): TM19 with acid-voice 0.0.11-local (package `a566e01d…`). `firmware/builds/TM20.syx`,
  sha256 `9b052dee6fa20739f0e6a89fdbc021ea9fbbd194d11f64149aed358235a352f2`; lockfile identical to TSM9's.
- rytm-emu: `gtrk.py`, `gen.py`, `gsld.py` (100 %: LT's peak 0.23-0.27 every bar), `groot.py` (within 0.17 semitone)
  as TM19; screens in `out/scratch/tm10/t2/shots/TM20-*.png`; `soak.py 300 TM20` TRAP #0 only (67119 against 67127).
- Kept per REBUILD. Not flashed.

## 2026-12-25: TM21, TM20 with LFO 2 instead of LFO RND, and Project Name Fix (checked in rytm-emu, not flashed)

- The owner's ask: LFO 2 on every track and the FX track, LFO RND out; then SY ACID (TM20's line) in the same image.
- LFO 2 0.0.1-local (mine; `c1c91532c` on local branch `lfo-2-local` in `external/modwerk-lfo2`): stock's LFO block
  run a second time from LFO 2's settings; the LFO key steps LFO 1 (page 3, retitled) and LFO 2 (page 12) on voice
  and FX tracks. Settings in two sound fields (53 bits) and, for the FX track, two kit fields. Sites: the LFO block
  call (0x4012101a, as LFO RND), the destination list's read and write (0x400a8e66, 0x400a906c, as LFO RND), the
  lock edit (0x400385f8) and the knob's lock value (0x40039608). LFO 2 takes no p-locks: a turn on its page with a
  trig held changes nothing, so it uses none of the pattern's 72 lock slots. Tests in the module's TESTING.md
  (LF01 to LF06): bit-exact with stock's LFO, pages and titles, the same steps as LFO 1, the destination list, BD LEV
  modulated (peaks 3570..7973 against 5891 flat), no locks from LFO 2's page, power cycle keeps voice and FX settings.
  Bugs found and fixed on the way: the list opened on "none"; a held-trig turn on LFO 2's page made an LFO 1 lock;
  LFO 1's locks drew on LFO 2's page; the FX track's LFO page is ParameterPageView (0x401cc370), not FxPageView, so
  LFO 2's page edited FX LFO 1.
- `sets/TM21.json` (analog-rytm): TM20's packages, lfo-rnd out, lfo-2 0.0.1-local (package `eb91d055…`) and
  project-name-fix 0.1.0-local (as TSMA) in; `--lock-in TSM9.lock.json`. `firmware/builds/TM21.syx`, sha256
  `66ba682d8eb502d0dd9b4be2d30f367ac08a969b7fcf0a762682f04bb47a5cd4`.
- Lockfile: the sound scope repacked (generation 2, layout `0x7b42acdf`): 53 bits do not fit after LFO RND's, whose
  bits the linker does not reuse. Track Swing, Euclid Accents and Light Taps keep their places. Sounds saved before
  load their module data at defaults once: BD ANALOG's type, SY MONO's range and SY RAVE's octave go back to their
  first; LFO RND's settings are gone with it.
- rytm-emu (`out/scratch/tm10`): `mk_snap.py TM21`: every custom machine's pad hit sounds; BD, BT and CH identical to
  TM20, SD and LT one LSB on other channels, RS (SY KEYS) and MT (SY ACID) within 6e-4. SY ACID 303 track: LFO 1 /
  LFO 2 pages, the list shows A303's destinations, LFO 2 on A303 Level moves the hits' peaks (0.046..0.135 against a
  repeating 0.035..0.085); ACID GEN still opens on AMP pressed twice. `soak.py 300 TM21`: TRAP #0 only (67098 against
  67193), BD identical to TSM9, both SY ACID lines within 0.56 dB of their median every bar, meters as TM20. BT
  (SY MONO) differs more than on TM12 (0.739 against 0.076): nine notes in five minutes start 1 to 3 blocks apart,
  bar levels within 0.024 dB; SY MONO's free-running state, as MODLOG notes for image changes.
  `/tmp/tm21-emu/card21.py`: TSM9 saves BD ANALOG on 909 and powers off; TSM9 cold boots it identical, TM21 brings BD
  back on 808 (peak 0.350, TM21's 808 hit 0.349), SD identical on the hits.
- Not tested: kit and sound loads switching LFO 2 with the sound (ev_sound_applied), every FX destination, hardware.
- Kept per REBUILD. Not flashed.

## 2026-12-25: TM22, TM21 with Page Reload Fix (checked in rytm-emu, not flashed)

- The owner's report: [SRC]+NO on BD ANALOG doesn't reset it. Asked what it should do: go back to the last saved
  kit or sound, 808/909 included. Reload only restores the saved state (the manual, for kit, sound and page
  reloads); factory values come from CLEAR TRACK SOUND. On TM21 the knobs came back and the type did not.
- Cause: stock's page reload (0x400380ce to 0x400b0686 to 0x400af32c) copies the page's words from the saved kit,
  or the machine's defaults when the saved sound has another machine, then applies the sound through 0x4011f5c4.
  The base's type is its own sound field (`mw_voice_type`), which the copy doesn't reach, and the base follows
  applies at 0x4011f60a only, so `ev_sound_applied` didn't run either.
- Page Reload Fix 0.1.0-local (mine; `68f3397c4` on local branch `page-reload-fix` in `external/modwerk-prf`, from
  `e997c5e00`): a jsr at 0x400af45c (8 bytes, stock sha256 `f72bf231…`). On the SYNTH page (machine argument not -1),
  drum tracks only, it sets the live sound's type from the saved sound when the machines match, else 0, then calls
  the base's `mw_voice_applied` (the track's type and every `ev_sound_applied` subscriber). A separate module rather
  than a base change: the base exports what it needs, and the base isn't mine. Package `8937e332…`.
- `sets/TM22.json` (analog-rytm): TM21's packages plus page-reload-fix; `--lock-in TSM9.lock.json`, lockfile
  identical to TM21's. `firmware/builds/TM22.syx`, sha256
  `29dd2084074735da6db9920b010faee777095108c35dead9404eb1a986c699fd`.
- rytm-emu (`out/scratch/prf/srcno.py`, `srcno2.py`, `srcno3.py`; `mk_snap.py TM22` for the cold boot): kit saved on
  808, B tapped to 909 and TUN turned, [SRC]+NO: TM22's hit sample for sample as the saved one (TON label, TUN back),
  TM21 stays 909. [FLTR]+NO keeps 909. BD HARD saved, BD ANALOG chosen and tapped to 909, [SRC]+NO: 808 as a fresh
  BD ANALOG (TM21: 909). LFO 2's unsaved settings on BD unchanged by [SRC]+NO. Every custom machine's pad hit
  identical to TM21. Details in the module's TESTING.md (PR01 to PR05).
- Not tested: hardware; another digital voice machine's type.
- The other report, clicks on BD ANALOG after a project reload: not reproduced in rytm-emu. Found only a one-time
  cut of a ringing tail at the load (stock pauses the voice engines about 150 ms after the confirming YES). Per-hit
  clicks with BD ANALOG on several tracks may be CPU overrun on the unit, which the emulator doesn't time; waiting
  for the owner's checks on the unit.
- Kept per REBUILD. Not flashed.

## 2026-12-25: TM23, TM22 with LFO 2 0.0.2-local (checked in rytm-emu, not flashed)

- TM21's open LFO 2 items: kit reload, LOAD KIT, sound load and sound locks were checked on TM21 in rytm-emu and
  pass (TM21's note above missed them). Found there: [LFO]+NO on LFO 2's page reloaded LFO 1 and left LFO 2.
- Cause: stock's page reload copies the page's ids (64..71, LFO 1's, which LFO 2's page shows) from the saved kit
  into LFO 1 (0x400af32c).
- LFO 2 0.0.2-local (`f494c2026` on `lfo-2-local`, from `c1c91532c`), package `0b9e303d…`:
  - a jsr at 0x400af3cc (8 bytes, stock sha256 `a301886d…`), after the saved kit's lookup: with LFO 2's page on
    screen and only ids 64..71, LFO 2's row comes back from the saved kit's fields and stock copies nothing;
  - found testing the FX destinations: DST's list didn't move on LFO 2's page. The page's turn stopped in LFO 2's
    delta; and on the FX track stock reads the value through the kit parameter set's read (0x400a8efc, vtable
    0x401dcea0 +40), not param_set_read, so the list opened on, stepped from and drew LFO 1's destination. Now a DST
    turn with the list open passes to stock, and a jmp at 0x400a8efc (8 bytes, the same stock bytes as 0x400a8e66)
    answers LFO 2's destination there as on voice tracks.
- `sets/TM23.json` (analog-rytm): TM22's packages with lfo-2 0.0.2-local; lockfile identical to TM22's.
  `firmware/builds/TM23.syx`, sha256 `920c18c4c1349a8f0029dce29e3473d2d89a99c157bb0198a94eef3bdef6a0af`.
- rytm-emu (`out/scratch/prf`):
  - `lforeload.py BD|FX`: saved, changed, [LFO]+NO on LFO 2's page, then on LFO 1's. TM23 brings LFO 2 back at the
    first and keeps LFO 1; TM22 leaves LFO 2 changed and reloads LFO 1.
  - `fxcommit.py`: the list scrolls on LFO 2's page, YES sets LFO 2 (FX TIM, BD LEV), NO keeps none, LFO 1 stays
    none. Scrolling moves by stock's accumulated turn, unevenly in the emulator, the same on LFO 1's page.
  - `fxdest.py TM23 1|2`: LFO 2 and LFO 1 with the same settings stepped through all 26 FX destinations (DEL 9..17,
    REV 19..25, DIST 27..28, COMP 30..37; LFO 1's DST is kit byte 0x41256035) with three BD hits into DEL and REV.
    LFO 2 moves the main out the same as LFO 1 on every item: clearly on DEL TIM and HPF, REV PRE and HPF, DIST
    AMT, COMP THR, ATK, REL, SEQ, MUP and VOL; the rest near the floor (none against none 0.15% to 0.22% RMS) for
    both with this signal.
  - `srcno3.py TM22 TM23`: BD, SD, BT, CH and LT pad hits identical; RS and MT within 3.4e-4 and 1.2e-4 once
    aligned, every hit one 32-sample block earlier on TM23 (TM21 against TM22: all identical). `srcno.py TM23`:
    [SRC]+NO on BD ANALOG as on TM22.
- Not tested: hardware; the module machines' own destinations.
- Kept per REBUILD. Not flashed.
