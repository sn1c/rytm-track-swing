"""Compare the OS container in an emulator flash image (at 0x80000) with a .syx's: flashcmp.py FLASH.img OS.syx"""
import sys
def decode_syx(d):
    out = bytearray(); i = 0
    while i < len(d):
        j = d.index(0xF7, i); body = d[i + 1:j]; i = j + 1
        if len(body) != 126: continue
        p = body[9:125]; k = 0
        while k < len(p):
            ms = p[k]; k += 1
            for n in range(7):
                if k >= len(p): break
                out.append(p[k] | (0x80 if (ms >> (6 - n)) & 1 else 0)); k += 1
    return bytes(out)
f = open(sys.argv[1], 'rb').read()[0x80000:]
dec = decode_syx(open(sys.argv[2], 'rb').read()); c = dec[dec.index(b'ELE3'):]
diff = [i for i in range(len(c)) if f[i] != c[i]]
print('container %d bytes; %d differ%s; after it: %s' % (len(c), len(diff),
      (' (first at +0x%x..+0x%x)' % (diff[0], diff[-1])) if diff else '',
      'erased (0xff)' if set(f[len(c):len(c) + 4096]) == {0xff} else 'not erased'))
