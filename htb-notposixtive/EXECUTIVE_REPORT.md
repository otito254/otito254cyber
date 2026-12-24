# EXECUTIVE REPORT :  HTB "Not Posixtive"

**Challenge:** Not Posixtive (Misc / Coding)  
**Difficulty:** Easy :  4.8/25 :  260 XP  
**Target:** `154.57.164.78:33046`  
**Status:** SOLVED  
**Flag:** `HTB{ret_n3gativ3s_Ar3_b4d_P0SIX_kn3w!}`  
**Solving user:** ktito254  
**Date:** 2026-12-21  

---

## 1. Summary

The "Not Posixtive" challenge presents a menu-driven network service (`server.py`) that invokes `subprocess.run([bin, switch, compl])` twice and compares the two results via a hash-collision inequality check. The win condition requires two integer results `(-1, -2)` because Python maps both to the same hash (`-2`) while keeping them unequal.

A naive reading suggests `mode = 1` and signal-killed subprocesses (returncodes `-1` SIGHUP, `-2` SIGINT). That path is a dead end on this target: `kill`/`ps` are not installed, there is no controlling terminal (PTY), and no available binary dies by signal within the 2-second timeout.

**The root cause and fix:** `check_operands` (the mode validator) rejects the minus sign `-` but not the bitwise-NOT operator `~`. Since `eval("~0") == -1`, `mode` can be **negative**. With `mode = -1`, the computed result `z = -returncode`, so ordinary exit codes `{1, 2}` yield the required `{-1, -2}` :  no signals needed.

**Solution:** `bin = grep`, `mode = ~0` (-1), slot0 = `grep zzzz flag.txt` (rc 1 → z1 = -1), slot1 = `grep x y` (rc 2 → z2 = -2). `check_win()` passes and the flag is returned.

---

## 2. Business / Security relevance

Although framed as a CTF puzzle, the underlying weakness is a classic **input-validation bypass via an incomplete allowlist/denylist**:

- The developer blacklisted specific operators (`+ - * / % = x o b`) but failed to account for unary operators (`~`, `!`, `not`) that `eval()` still accepts.
- The resulting negative `mode` flips the sign of subprocess returncodes, subverting the intended signal-death requirement.
- In real-world terms: any service that `eval()`s user-controlled input with an incomplete operator denylist is vulnerable to unexpected expression evaluation, type coercion, and logic bypasses.

**Remediation guidance:** never `eval()` user input. If expression evaluation is required, use a strict parser with an explicit allowlist of permitted operators and operands, and validate the *resulting value* (e.g. `mode` must be positive) rather than only the input characters.

---

## 3. Evidence

| Item | Detail |
|------|--------|
| Target | `154.57.164.78:33046` (TCP) |
| Winning tuple | mode=`~0`, bin=`grep`, args=`flag.txt,y`, switches=`zzzz,x` |
| Returncodes | slot0 rc=1 (`grep zzzz flag.txt` no match), slot1 rc=2 (`grep x y` missing file) |
| Computed results | z1 = -1×1 = -1, z2 = -1×2 = -2 |
| Win condition | `hash(-1)==hash(-2)`, `-1!=-2`, `str(-1)!=str(-2)`, same type → PASS |
| Flag obtained | `HTB{ret_n3gativ3s_Ar3_b4d_P0SIX_kn3w!}` |

---

## 4. Conclusion

Challenge solved in one connection cycle. The bypass hinges on a single overlooked operator (`~`) in the mode validator, demonstrating that denylist-based input validation is fragile and that CTF-style "impossible" constraints (signal deaths without `kill`) often have an alternate arithmetic path.
