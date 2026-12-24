# NoRadar :  RUNBOOK.md
## Operational Guide

### Challenge Overview
- **Challenge:** NoRadar (Easy, 4.4★, 260 XP)
- **Category:** GamePwn / Misc (reverse engineering)
- **Flag:** `HTB{GR33N_CUB3_ST4LKER}`
- **Zip password:** `hackthebox`
- **Challenge files:** `gamepwn_noradar/noradar` (ELF64 PIE, 36,320 bytes, not stripped) and `gamepwn_noradar/assets.dmp` (3,869,318 bytes)

### The Game
`noradar` is an SDL2 Wolfenstein-style raycaster. `assets.dmp` is a custom TLV archive:
- tag 1: 16-byte player spawn config
- tag 2: 350×21 map, 3 bytes/cell (only the first byte per cell is the wall/floor value used by the raycaster)
- tag 3: `skybox` 1024×906 RGBA texture
- tag 4: texture table (`htb`, `floor`, `green_cube`)

The game spawns three kinds of green cubes:
- `green_cube1` :  decoys, spawned where `(x+y) % 15 == 0 && y % 8 == 0`, and they chase the player.
- `green_cube2` :  decoys, spawned where `(x+y) % 5 == 0 && y % 3 == 0`, static.
- `green_cube3` :  the target. Called exactly once from `main`, and the only instance wired to `green_cube3_update`, which walks a hardcoded waypoint table in `.rodata`.

### The Signal
The flag is **not** in any texture or in the maze. It is encoded in the *trajectory* of the single `green_cube3` entity. The waypoint table is at file offset `0x5060` in `noradar`:

- 187 valid `(x, y)` double pairs, 16 bytes each, `0xBB0` bytes total (the last 16 bytes overlap the following string and are not a valid waypoint).
- A waypoint of exactly `(0.0, 0.0)` is a **pen-lift / letter-break** marker: it advances a running `offset_x` by 14 and is not drawn.
- Every other waypoint is plotted at `(int(x) + offset_x, int(y))` on the 350×21 map, with lines connecting consecutive points. This draws 23 glyphs left to right.

### Step-by-Step Execution
1. Extract the archive (password `hackthebox`):
   ```bash
   unzip -P hackthebox a12c736e-853d-4a25-a233-f1106ea2f90b.zip -d noraderc
   ```
2. Locate the waypoint table:
   ```bash
   nm noradar | grep green_cube3
   objdump -d -M intel --disassemble=green_cube3_update noradar
   ```
   The update copies `0xBB0` bytes from `0x5060` and indexes 16-byte entries.
3. Parse the 187 double pairs and render the polyline with the pen-lift rule:
   ```bash
   cd /home/scop/Documents/htb-noradar
   python3 solve.py
   ```
4. Read the 23 glyphs left to right:
   ```
   H T B { G R 3 3 N _ C U B 3 _ S T 4 L K E R }
   ```
5. Flag: `HTB{GR33N_CUB3_ST4LKER}`

### File Locations
- Working directory: `/home/scop/Documents/htb-noradar/`
- Solver: `/home/scop/Documents/htb-noradar/solve.py`
- Analysis artifacts: `/home/scop/.hermes/cache/scratch/noraderc/` (`noradar`, `assets.dmp`, extracted textures, rendered glyph map)

### Dependencies
- Python 3 (standard library only: `struct`)
- No SDL/game runtime required :  pure static analysis

### Notes
- The map's first byte per cell is the collision value; the green/blue channels are decorative and do not carry the flag.
- The `htb`, `floor`, and `green_cube` textures are cosmetic (HTB branding, floor, and a green cube). None contains the flag.
- `(0,0)` is a sentinel, not a coordinate. Treating it as a normal point corrupts the glyphs.
- `offset_x` increments by exactly 14 per pen-lift; 23 pen-lifts produce 23 glyphs.