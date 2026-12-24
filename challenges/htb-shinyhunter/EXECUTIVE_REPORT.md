# ShinyHunter :  Executive Report

**Challenge:** ShinyHunter (HTB, Easy, 4.6 difficulty, 260 XP)
**Status:** ✅ Solved
**Flag:** `HTB{th3_sh1n1ng_3x4mp13_0f_l0w_r4nd0mn3s5}`

## Summary
A Pokémon-themed TCP service asks you to name your character and choose a starter.
The "first Pokémon" is shininess-random, but its RNG is fully predictable: it is
seeded from `formatted_time + MAC`, where `formatted_time` is simply the number of
seconds since the server process booted. By timing when we submit our name, we can
force `formatted_time` to a value at which a starter is shiny, select it, and
receive the flag.

## Impact
Retrieving the challenge flag. No production systems affected :  this was an
authorized Hack The Box lab exercise.

## Root cause (business view)
The service treats a predictable, client-influenced value (elapsed boot time) as
an RNG seed. An attacker who can control when they interact can steer the
"random" starter to a desired (shiny) outcome.

## Resolution
1. Recovered `chall.py` and modelled the RNG (LCG + Mersenne Twister) offline.
2. Identified `formatted_time` (seconds since boot) as the controllable seed input.
3. Built a replica (`sim.py`) and a live solver (`solve.py`) that:
   - reads the per-connection MAC,
   - precomputes which `formatted_time` seconds yield a shiny starter,
   - sends the name at the precise moment to land on such a second,
   - measures the effective second back from the server's own timestamps (robust
     against network jitter) and picks the correct starter,
   - handles a subtle +2 offset (`boot_time` is set 2s after the logo).
4. Solved on the first real attempt (`t=220`, Squirturtle).

## Lessons / recommendations (if this were production)
- Never seed security-relevant randomness from low-entropy or client-controllable
  values. Use a CSPRNG (`secrets`) with a secret, high-entropy seed.
- If any randomness is seedable by time, assume it is predictable and do not use
  it for anything security-sensitive.

## Appendix
- Technical deep-dive: `WRITEUP.md`
- Working solver: `POC.md`
- Operational steps: `RUNBOOK.md`
