#!/usr/bin/env python3
"""Extract the SpookyPass flag from the .data integer array.

The binary builds the flag from 26 little-endian uint32 values at vaddr 0x4060
in .data (25 characters plus a NUL terminator). This maps the virtual address
through the ELF program headers so it does not depend on the file offset.
"""

import struct
import sys

PATH = "pass"
FLAG_VADDR = 0x4060
COUNT = 26


def vaddr_to_offset(data: bytes, vaddr: int) -> int:
    """Return the file offset for an ELF64 virtual address in a PT_LOAD segment."""
    if data[:4] != b"\x7fELF" or data[4] != 2:
        raise ValueError("expected a 64-bit ELF")

    e_phoff = struct.unpack_from("<Q", data, 0x20)[0]
    e_phentsize = struct.unpack_from("<H", data, 0x36)[0]
    e_phnum = struct.unpack_from("<H", data, 0x38)[0]

    for i in range(e_phnum):
        off = e_phoff + i * e_phentsize
        (p_type, _p_flags, p_offset, p_vaddr, _p_paddr,
         p_filesz, _p_memsz, _p_align) = struct.unpack_from("<IIQQQQQQ", data, off)
        if p_type == 1 and p_vaddr <= vaddr < p_vaddr + p_filesz:
            return p_offset + (vaddr - p_vaddr)

    raise ValueError(f"vaddr 0x{vaddr:x} is not mapped by a PT_LOAD segment")


def main() -> int:
    try:
        data = open(PATH, "rb").read()
    except OSError as exc:
        print(f"cannot read {PATH}: {exc}", file=sys.stderr)
        return 1

    try:
        offset = vaddr_to_offset(data, FLAG_VADDR)
        values = struct.unpack_from(f"<{COUNT}I", data, offset)
    except (ValueError, struct.error) as exc:
        print(f"extraction failed: {exc}", file=sys.stderr)
        return 1

    raw = bytes(value & 0xFF for value in values)
    flag = raw.split(b"\0", 1)[0].decode()
    print(flag)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())