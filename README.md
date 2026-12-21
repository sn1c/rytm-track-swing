# Track Swing for the Analog Rytm MKII

A [Modwerk](https://github.com/repeat98/modwerk) module for the Elektron Analog Rytm MKII, OS 1.74, that gives each of the 12 tracks its own swing amount (50-80%), set in the stock swing popup and kept with the pattern.

![The swing popup with PATTERN 57% and TRACK 66%](module/track-swing/media/track-66.png)

The module itself, with its documentation, controls, tutorial and limitations, is in [module/track-swing](module/track-swing/README.md).

## No firmware here

This repository contains only original source, test scripts and notes. It holds no Elektron firmware, stock code or built images; firmware is copyrighted and stays on your own computer. Stock code is referenced by address, length and SHA-256 only, and an image is built from your own copy of OS 1.74.

## Getting it onto a Rytm

Use Modwerk: it builds Track Swing into an image from your own OS 1.74 file. Flashing modified firmware is at your own risk. Keep a project backup (a project save, not only SysEx: SysEx pattern dumps don't carry the track values) and the stock OS 1.74 file to reflash.

## Contents

| Path | What |
| --- | --- |
| `module/track-swing/` | The Modwerk module: source (`src/`), build and manifest, README, [TESTING.md](module/track-swing/TESTING.md), screenshots |
| `MODLOG.md` | Every change, build and test, in order |
| `tools/build-image.sh` | Links a local test image with Modwerk from your own stock OS file (never committed) |
| `tools/swingtest.py`, `tools/samehits.py` | Swing timing tests in [rytm-emu](https://github.com/trigcondition/rytm-emu): plays a pattern and measures onsets against stock's math |
| `tools/emu/` | Further rytm-emu scripts: regression against stock, live recording, SysEx, slides, screenshots |

The tools expect checkouts of Modwerk and rytm-emu under `external/` and your stock OS under `firmware/stock/`, both ignored by git.

## Licence

GPL-2.0-only ([LICENSE](LICENSE)), by Sebastian Nickels (@sn1c). Credits for the code it builds on are in the [module's README](module/track-swing/README.md#authorship-and-licences).
