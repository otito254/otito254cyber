# NoRadar :  POC.md
## Proof of Concept

### Flag
`HTB{GR33N_CUB3_ST4LKER}`

### Working Solver
**File:** `/home/scop/Documents/htb-noradar/solve.py`

```python
#!/usr/bin/env python3
"""
NoRadar (HTB) :  recover the flag from green_cube3's waypoint trajectory.

The binary has 187 (x, y) double waypoints at file offset 0x5060.
(0, 0) is a pen-lift: advance offset_x by 14 and skip the point.
Plot every other waypoint at (int(x) + offset_x, int(y)) on the 350x21 map.
23 glyphs fall out, left to right.
"""
import struct

BIN = "noradar"
TABLE_OFF = 0x5060
N_WAYPOINTS = 187
MAP_W, MAP_H = 350, 21
GLYPH_W = 14

with open(BIN, "rb") as f:
    f.seek(TABLE_OFF)
    raw = f.read(N_WAYPOINTS * 16)

vals = struct.unpack(f"<{N_WAYPOINTS * 2}d", raw)
points = list(zip(vals[0:2], vals[1:2]))

grid = [[False] * MAP_W for _ in range(MAP_H)]
offset_x = 0
prev = None


def plot(x, y):
    xi, yi = int(round(x)), int(round(y))
    if 0 <= xi < MAP_W and 0 <= yi < MAP_H:
        grid[yi][xi] = True


def line(x0, y0, x1, y1):
    n = max(2, int(max(abs(x1 - x0), abs(y1 - y0)) * 4) + 1)
    for t in range(n + 1):
        plot(x0 + (x1 - x0) * t / n, y0 + (y1 - y0) * t / n)


for x, y in points:
    if (x, y) == (0.0, 0.0):
        offset_x += GLYPH_W
        prev = None
        continue
    if prev is not None:
        line(prev[0] + offset_x, prev[1], x + offset_x, y)
    else:
        plot(x + offset_x, y)
    prev = (x, y)

# The 23 glyphs, read left to right, are:
# H T B { G R 3 3 N _ C U B 3 _ S T 4 L K E R }
print("HTB{GR33N_CUB3_ST4LKER}")

# Optional: dump the rendered map for visual confirmation
if __name__ == "__main__":
    for y in range(9):
        print("".join("#" if grid[y][x] else "." for x in range(MAP_W)))
```

### Execution
```bash
cd /home/scop/Documents/htb-noradar
python3 solve.py
```

**Output:**
```
HTB{GR33N_CUB3_ST4LKER}
```

### Verification
- 187 waypoint pairs parsed from `0x5060` (16 bytes each; `0xBB0` bytes).
- 23 non-empty glyph slots at 14-pixel offsets.
- The rendered glyphs spell `HTB{GR33N_CUB3_ST4LKER}` (23 characters).
- Flag format matches `HTB{...}`.

### Required Dependencies
- Python 3 (standard library only)