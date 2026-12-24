# ShinyHunter :  RUNBOOK

Operational guide to solving the ShinyHunter HTB challenge (Easy, 4.6, 260 XP).

## Target
- Host: `154.57.164.68:33763`
- Source: `chall.py` (247 lines) from `a12c7342-eb06-437b-8965-ca15f52e39c0.zip` (pw: `hackthebox`)
- Deploy: Alpine 3.20 + socat on 1337, runs `chall.py`

## Flag
```
HTB{th3_sh1n1ng_3x4mp13_0f_l0w_r4nd0mn3s5}
```

## Core idea
The server seeds its RNG with `formatted_time + MAC`, where `formatted_time` is
the **seconds since the process booted** (battery reset sets system time to 0).
The "first Pokémon" shininess depends only on that seed. If you make
`formatted_time` equal a value where a starter is shiny, and pick that starter,
you get the flag.

`formatted_time = int(system_time + (time.time() - boot_time))` with
`system_time = 0` → `int(time.time() - boot_time)` = seconds since boot.
Because it is *seconds since boot*, you can choose it by *when you send your
name* (the name is read, then formatted_time is computed, then 10s of dialogs
before the starters print).

## The +2 offset (critical)
`boot_time` is assigned at line 148, **after** the logo dialog (line 146), which
`sleep(2)`s. So the logo is printed ~2s BEFORE `boot_time`. Consequences:

- Measurement: `actual_t = int(T_starters - T_logo - 10)` = `formatted_time + 2`.
  Real `formatted_time = actual_t - 2`.
- Targeting: to hit `formatted_time = t`, send at
  `T_send = T_logo + t + 2 + 0.5 - RTT` (the `+2` is not optional).

Also: there are exactly **5 `time.sleep(2)` dialogs** between name-entry and the
starter list (lines 191,193,195,197,199) = 10s. This 10s cancels in the
measurement.

## Shiny check
```
seed = lcg(formatted_time + int(MAC,16))
tid, sid = generate_ids(seed)            # random.seed(seed); two randint(0,65535)
for each starter i:  pid from random.seed(seed+i) after 6x randint(20,31) + choice(natures)
shiny iff ((tid ^ sid) ^ (pid & 0xFFFF) ^ (pid >> 16)) < 8   # ~1/2730 per starter
```
LCG: `lcg(s) = (1664525*s + 1013904223) mod 2^32`.

## Procedure (per connection)
1. Connect; read logo, capture `T_logo` (first byte) and MAC.
2. Measure connect RTT (`≈ D = L1+L2`, stable ~0.2s).
3. Compute good `formatted_time` values for this MAC (via `sim.py`); pick the
   smallest `t >= 25` that is `<= THRESHOLD` (default 360s) to bound waits. If
   none, reconnect for a fresh MAC.
4. Send name at `T_logo + t + 2 + 0.5 - RTT`.
5. Read starters; measure `actual_t = int(T_starters - T_logo - 10)`,
   `formatted_time = actual_t - 2`.
6. If a starter is shiny at `formatted_time`, choose it and capture the flag.
   Else reconnect (new MAC).

## Solver
`solve.py` (see POC.md). Verified: solved on attempt 1 with `t=220`, Squirturtle.

## Files
- `sim.py` :  RNG replica (`lcg`, `generate_ids`, `starter_shiny`, `good_times`)
- `solve.py` :  live solver
- `probe.py` :  measures network delay D
