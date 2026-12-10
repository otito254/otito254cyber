#!/usr/bin/env python3
"""Phosphor Ghost public PoC.

Reads the supplied wraith_runner.vram, extracts the second index string,
applies the single-byte XOR, and decodes it through the PHOS font table.

Usage:
    python3 phosphor-ghost-poc.py wraith_runner.vram

The flag is not hardcoded; the PoC prints it when run against the challenge
artifact. For public use, run it locally and do not publish the output.
"""

from __future__ import annotations

import sys
from pathlib import Path

# 16-byte glyph indices used by the index strings.
FONT = {
    0: " ",
    1: "A",
    2: "G",
    3: "I",
    4: "L",
    5: "N",
    6: "O",
    7: "S",
    8: "T",
    17: "B",
    18: "D",
    19: "E",
    20: "F",
    21: "B",
    22: "C",
    23: "H",
    24: "N",
    25: "J",
    26: "R",
    27: "T",
    28: "U",
    29: "_",
    30: "{",
    31: "}",
}


def decode_second_string(data: bytes) -> str:
    # Header is 32 bytes; glyph table is 64 * 8 = 512 bytes.
    # The two index strings start at 0x227 and 0x29f.
    second_start = 0x227 + 49
    second_end = 0x29f
    raw = data[second_start:second_end]
    if 0 in raw:
        raw = raw[: raw.index(0)]

    # The second string is XORed with 0x10.
    decoded = [b ^ 0x10 for b in raw]
    return "".join(FONT.get(i, "?") for i in decoded)


def main() -> int:
    if len(sys.argv) != 2:
        print(f"usage: {Path(sys.argv[0]).name} wraith_runner.vram", file=sys.stderr)
        return 2

    data = Path(sys.argv[1]).read_bytes()
    if data[:4] != b"PHOS":
        print("not a PHOS file", file=sys.stderr)
        return 1

    print(decode_second_string(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())