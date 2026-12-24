# NoRadar :  EXECUTIVE_REPORT.md
## Management Summary

### Challenge: NoRadar
- **Difficulty:** Easy (4.4★, 260 XP)
- **Category:** GamePwn / Misc
- **Status:** SOLVED
- **Flag:** `HTB{GR33N_CUB3_ST4LKER}`

### Executive Summary
NoRadar is an SDL2 raycasting game that appears to be a maze-chasing game: hundreds of decoy green cubes are scattered across a 350×21 map. The flag is not hidden in the maze, textures, or any rendered asset. It is encoded in the movement path of the one real `green_cube3` entity, which follows a hardcoded waypoint table embedded in the binary's `.rodata`.

### The Insight
The challenge is a "decoy overload" problem. Disassembly shows:
- `green_cube1_new` is called at many map cells as a chasing decoy.
- `green_cube2_new` is called at many map cells as a static decoy.
- `green_cube3_new` is called exactly once and is the only instance with a per-frame `green_cube3_update` patrol routine.

The patrol routine reads a 187-pair waypoint table at file offset `0x5060`. `(0,0)` entries are separators, not coordinates. Plotting the path as a polyline :  advancing a 14-pixel offset at each separator :  draws 23 glyphs across the map. Reading them left to right yields the flag.

### Impact
- Complete recovery of the challenge flag from static analysis alone; no game interaction or maze navigation required.
- The design relies on visual clutter (decoy cubes, maze, textures) to hide a simple data artifact. The "NoRadar" name is literal: the signal is invisible from the in-game first-person view and only appears in a bird's-eye coordinate plot.

### Remediation / Design Lesson
- Do not encode secrets in game-object trajectories or hardcoded tables that are trivially extractable from the binary.
- If a game is used for a CTF-style secret, obfuscate or encrypt the trajectory data, and avoid sentinel values that are visually/programmatically distinguishable from real coordinates.
- For defenders: hardcoded waypoint tables and per-entity update logic are high-value static analysis targets; strip symbols and encrypt/derive them at runtime if they protect sensitive data.