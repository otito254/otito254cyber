# ShinyHunter :  Writeup (Technical Deep-Dive)

**Challenge:** ShinyHunter (HTB, Easy, 4.6, 260 XP)
**Target:** `154.57.164.68:33763`
**Flag:** `HTB{th3_sh1n1ng_3x4mp13_0f_l0w_r4nd0mn3s5}`

## 1. The service
`chall.py` (247 lines, Alpine 3.20 + socat:1337) is a Pokémon-themed REPL:

1. Prints a logo containing the connection's **MAC address**.
2. Runs a fixed dialogue ("Booting up…", "battery died, time reset to 0", then six
   professor monologues), each `print_ascii_box` ending in `time.sleep(2)`.
3. Reads the player's name (`input("Enter your name: ")`).
4. Computes the RNG seed from the current time and the MAC.
5. Shows three starters; picking a "shiny" one reveals the flag.

The key line (step 4):
```python
time_passed   = time.time() - boot_time        # line 182
dialog_time   = system_time + time_passed       # line 183 (system_time == 0)
formatted_time = int(dialog_time)               # line 184
initial_seed  = int(formatted_time + int(device_mac.replace(":",""), 16))  # line 186
seed = lcg(initial_seed)
tid, sid = generate_ids(seed)
starter_poketmons = [generate_poketmon(seed + i, tid, sid, name) for i in range(3)]
```

`battery_died = True` (line 152) forces `system_time = 0`, so `formatted_time`
reduces to `int(time.time() - boot_time)` :  **the number of seconds since the
process started**. That is the whole vulnerability: a security-ish "random"
starter is seeded by a low-entropy, attacker-influenced clock value.

## 2. RNG reconstruction
`chall.py` uses:
- **LCG** (`lcg`, lines 111-112): `lcg(s) = (1664525*s + 1013904223) mod 2^32`.
- **Mersenne Twister** via `random.seed` for IDs and Pokémon stats.
- `generate_ids` (114-118): `random.seed(seed); tid=randint(0,65535); sid=randint(0,65535)`.
- `generate_poketmon(seed+i, tid, sid, name)` (120-141): `random.seed(seed+i)`,
  6× `randint(20,31)` for stats, `choice(natures)`, then
  `pid = randint(0, 2**32-1)`, and
  `is_shiny = ((tid ^ sid) ^ (pid & 0xFFFF) ^ (pid >> 16)) < 8`.

`sim.py` reproduces all of this exactly (verified against `chall.py`). For a given
`formatted_time` and MAC, it can compute which (if any) starter is shiny. The
shiny probability per starter is ~8/2^32 ≈ 1/2730, so a given MAC has a "good
second" roughly every ~2400 boot-seconds.

## 3. The +2 offset (the critical subtlety)
`boot_time` is assigned at **line 148**, but the logo is printed by
`dialog(get_logo(...))` at **line 146**, which `sleep(2)`s before returning.
So `boot_time` is set **~2 seconds after the logo is printed**.

This has two effects, and both must be corrected or every choice is off by 2:
1. **Measurement**: after sending the name, the starters print ~10s later (five
   2s dialogs at lines 191/193/195/197/199). Measuring
   `actual_t = int(T_starters - T_logo - 10)` yields `formatted_time + 2`
   (because `T_logo` precedes `boot_time` by ~2s). Real `formatted_time = actual_t - 2`.
2. **Targeting**: aiming `T_send` so that `(T_send - T_logo) + RTT == t` actually
   produces `formatted_time == t - 2`. To hit `formatted_time == t`, send at
   `T_send = T_logo + t + 2 + 0.5 - RTT`.

Missing either offset causes a systematic "Shiny: No" even when the math looks
right (this is exactly what bit an early run at `t=157`: measured `actual_t=157`
but real `formatted_time=155`, which has no shiny starter).

## 4. Solving strategy
`formatted_time` is seconds-since-boot, so to land on a good second you must
wait that long after boot. The solver:
1. Connects, reads the MAC, measures connect RTT (≈ the stable data-path delay
   `D ≈ 0.2s`).
2. Uses `sim.py` to enumerate good `formatted_time` seconds for that MAC and picks
   the smallest `t >= 25` under a wait threshold (reconnect if none nearby, to
   avoid multi-minute waits).
3. Sends the name at `T_logo + t + 2 + 0.5 - RTT`.
4. After the starters print, recomputes the *actual* `formatted_time` from the
   server's own timestamps (`T_starters - T_logo - 10 - 2`) :  robust against
   network jitter, since `T_send` and the outbound/return delays cancel.
5. Chooses the starter shiny at that measured second and reads the flag.
6. On any miss/short MAC, reconnects for a fresh MAC and retries (up to 11).

## 5. Result
Attempt 1: MAC `09:91:6d:e9:ca:e7`, target `t=220` (Squirturtle). Measured
`actual_t=222 → formatted_time=220`, chose starter 3, flag returned:
```
HTB{th3_sh1n1ng_3x4mp13_0f_l0w_r4nd0mn3s5}
```

## 6. Debugging timeline (key fixes)
- v1 pre-timed the name by connect-RTT → unreliable on delay spikes (misses).
- v2 measured `formatted_time` post-facto but forgot the `+2` → systematic off-by-2
  ("Shiny: No" on an apparently correct second).
- v3 added the `+2` to both targeting and measurement, a 6-minute wait threshold
  (skip MACs with no nearby good second), and a read-until-close flag scan
  (the server can close right after emitting the flag, which crashed an earlier
  `wait()`). Solved on attempt 1.
