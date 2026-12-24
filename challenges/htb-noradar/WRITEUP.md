# NoRadar :  WRITEUP.md
## Technical Deep-Dive

### Challenge Details
- **Name:** NoRadar
- **Difficulty:** Easy (4.4★, 260 XP)
- **Category:** GamePwn / Misc (reverse engineering)
- **Flag:** `HTB{GR33N_CUB3_ST4LKER}`

### 1. Artifacts
- `noradar` :  ELF64 LSB PIE, x86-64, dynamically linked against SDL2, SDL2_image, libm, libc. Not stripped; full symbols including `green_cube1_new/update`, `green_cube2_new`, `green_cube3_new/update`, `raycast`, `load_assets`, `player_init`, `input`, `event`.
- `assets.dmp` :  3,869,318-byte custom TLV archive:
  - tag 1: 16-byte player config
  - tag 2: map 350×21, 3 bytes/cell (22,050 bytes)
  - tag 3: `skybox` 1024×906 RGBA (3,710,976 bytes)
  - tag 4: texture table: `htb` 128×128, `floor` 128×128, `green_cube` 33×37 (all RGBA)

### 2. Ruling Out the Obvious
- No plaintext flag in `noradar` strings (only asset/error strings and source filenames: `colf.c`, `entity.c`, `texture.c`, `window.c`, `player.c`, `raycast.c`, `event.c`).
- No flag string in `assets.dmp` (only `skybox`, `floor`, `green_cube`).
- Extracting the textures and viewing them shows only cosmetic content: HTB branding, a floor pattern, and a green cube. The map is a repeating maze tile.
- Therefore the flag is not in the rendered assets; it must be in the game logic/data.

### 3. Finding the Real Cube
Disassembling `main` shows the entity spawn logic:
- `green_cube1_new` is called where `(x+y) % 15 == 0 && y % 8 == 0` :  a chasing decoy swarm.
- `green_cube2_new` is called where `(x+y) % 5 == 0 && y % 3 == 0` :  static decoys.
- `green_cube3_new` is called exactly once, and only that entity is registered to `green_cube3_update`.

This is the "NoRadar" trick: the real cube is buried in a swarm of decoys. The decoys are not the flag carrier.

### 4. The Waypoint Table
`green_cube3_update` copies `0xBB0` bytes from `.rodata` offset `0x5060` and indexes 16-byte entries:
- 187 valid `(x, y)` double pairs (0xBB0 / 16 = 188 slots; the final slot overlaps the following string and is invalid).
- Values are in `0..7`, i.e., a 7×7-ish grid per glyph.
- A `(0.0, 0.0)` entry is a pen-lift / letter-break marker.

### 5. Rendering the Flag
The update routine advances the cube along the waypoints. Interpreting that as a polyline draw call:
- `offset_x = 0`
- For each point:
  - if `(x, y) == (0, 0)`: `offset_x += 14`; skip
  - else draw a line from the previous point `(x + offset_x, y)` to the current point `(x + offset_x, y)`
- Plot onto the 350×21 map.

This produces 23 glyphs, one per `(0,0)`-separated group, laid out left to right. Each glyph is a 7-row-tall, ~14-column-wide character.

### 6. The 23 Glyphs
Reading the rendered glyphs left to right:

| # | Char | # | Char |
|---|------|---|------|
| 1 | H | 13 | B |
| 2 | T | 14 | 3 |
| 3 | B | 15 | _ |
| 4 | { | 16 | S |
| 5 | G | 17 | T |
| 6 | R | 18 | 4 |
| 7 | 3 | 19 | L |
| 8 | 3 | 20 | K |
| 9 | N | 21 | E |
| 10 | _ | 22 | R |
| 11 | C | 23 | } |
| 12 | U | | |

Assembled: `HTB{GR33N_CUB3_ST4LKER}`

(The table above is compact; the exact sequence is the 23-character string shown.)

### 7. Why This Works
The waypoint table is a hardcoded drawing program: each group of points is a stroke path, and `(0,0)` is the pen-up/next-letter command. The game's own "patrol" logic is the encoder. No dynamic gameplay, maze solving, or texture inspection is needed :  the flag is a data-exploitation problem in `.rodata`.

### 8. Why Other Approaches Failed
| Approach | Result |
|----------|--------|
| String search in binary/assets | No plaintext flag |
| Texture OCR / visual inspection | Only cosmetic HTB/floor/cube art |
| Map maze solving | Maze is decorative; flag not in layout |
| Decoy cube tracking | Decoys are chasers/static noise; only cube3 patrols |
| Waypoint coordinate plot | **Succeeds** :  the trajectory is the flag |

### 9. Files
- `solve.py` :  extracts waypoints, renders glyphs, prints the flag
- `RUNBOOK.md` :  operational guide
- `EXECUTIVE_REPORT.md` :  management summary
- `POC.md` :  proof of concept with output