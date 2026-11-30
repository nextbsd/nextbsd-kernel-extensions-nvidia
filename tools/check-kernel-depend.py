#!/usr/bin/env python3
"""Fail if a .ko's MODULE_DEPEND on `kernel` doesn't prefer the kernel SDK's
__FreeBSD_version. A module built against another tree's sys/param.h (e.g. the
CI container's /usr/src) is refused at boot with "depends on kernel - not
available or version mismatch".

usage: check-kernel-depend.py <sys/sys/param.h> <file.ko>...
"""
import re
import struct
import sys


def kernel_depends(path):
    d = open(path, 'rb').read()
    if d[:4] != b'\x7fELF' or d[4] != 2 or d[5] != 1:
        sys.exit(f"FAIL: {path}: not a little-endian ELF64 file")
    shoff, = struct.unpack_from('<Q', d, 0x28)
    shentsize, shnum = struct.unpack_from('<HH', d, 0x3a)
    sh = [struct.unpack_from('<IIQQQQIIQQ', d, shoff + i * shentsize) for i in range(shnum)]
    found = []
    for s in sh:
        if s[1] != 2:  # SHT_SYMTAB
            continue
        strtab = sh[s[6]]
        for j in range(s[5] // 24):
            name_off, _info, _other, shndx, value, size = struct.unpack_from('<IBBHQQ', d, s[4] + j * 24)
            start = strtab[4] + name_off
            name = d[start:d.index(b'\0', start)].decode()
            if not name.endswith('_depend_on_kernel') or size != 12:
                continue
            if not 0 < shndx < len(sh) or sh[shndx][1] == 8:  # SHT_NOBITS
                sys.exit(f"FAIL: {path}: {name} has no initialized data")
            found.append((name, struct.unpack_from('<3i', d, sh[shndx][4] + value)))
    return found


def main():
    m = re.search(r'^#define\s+__FreeBSD_version\s+(\d+)', open(sys.argv[1]).read(), re.M)
    if not m:
        sys.exit(f"FAIL: no __FreeBSD_version in {sys.argv[1]}")
    want = int(m.group(1))
    bad = False
    for ko in sys.argv[2:]:
        deps = kernel_depends(ko)
        if not deps:
            print(f"::warning::{ko}: no MODULE_DEPEND on kernel found")
        for name, (lo, pref, hi) in deps:
            if pref != want:
                print(f"FAIL: {ko}: {name} = ({lo}, {pref}, {hi}), kernel SDK __FreeBSD_version is {want}")
                bad = True
            else:
                print(f"  OK {ko}: {name} prefers {pref}")
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
