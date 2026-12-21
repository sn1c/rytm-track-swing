#!/usr/bin/env python3
"""An OS upgrade as Transfer sends it over USB MIDI, for rytm-emu's --usb-midi-file (never a unit).

The messages of Modwerk's src/engine/elektron/os-upgrade.ts: a start (0x50) naming the .syx file's size, then the
file in 2 KiB writes (0x51), each with zlib's crc32 seeded 0xffffffff, its length and offset (big-endian).

    upgrade_msgs.py OS.syx OUT.bin
"""
import struct
import sys
import zlib

HEADER = bytes([0xF0, 0x00, 0x20, 0x3C, 0x10, 0x00])
BLOCK = 0x800


def encode8in7(msg: bytes) -> bytes:
    out = bytearray()
    for j in range(0, len(msg), 7):
        chunk = msg[j:j + 7]
        top = 0
        for k, b in enumerate(chunk):
            if b & 0x80:
                top |= 0x40 >> k
        out.append(top)
        out += bytes(b & 0x7F for b in chunk)
    return bytes(out)


def message(seq: int, body: bytes) -> bytes:
    return HEADER + encode8in7(bytes([seq >> 8 & 0xFF, seq & 0xFF, 0, 0]) + body) + b"\xF7"


def upgrade_messages(syx: bytes):
    seq = 1
    yield message(seq, bytes([0x50]) + struct.pack('<I', len(syx)) + b'sysex\x00\x01')
    for off in range(0, len(syx), BLOCK):
        block = syx[off:off + BLOCK]
        seq += 1
        yield message(seq, bytes([0x51]) + struct.pack('>III', zlib.crc32(block, 0xFFFFFFFF), len(block), off) + block)


if __name__ == '__main__':
    syx = open(sys.argv[1], 'rb').read()
    msgs = list(upgrade_messages(syx))
    with open(sys.argv[2], 'wb') as f:
        for m in msgs:
            f.write(m)
    print('%d messages, %d bytes' % (len(msgs), sum(map(len, msgs))))
