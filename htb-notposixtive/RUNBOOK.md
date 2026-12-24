# RUNBOOK :  HTB "Not Posixtive"

**Challenge:** Not Posixtive  
**Category:** Misc / Coding  
**Difficulty:** Easy (4.8/25, 260 XP)  
**Target:** `154.57.164.78:33046` (TCP)  
**Status:** SOLVED  
**Flag:** `HTB{ret_n3gativ3s_Ar3_b4d_P0SIX_kn3w!}`  
**Solving user:** ktito254  

---

## 1. Objective

Gain code execution / win condition through a menu-driven service (`server.py`) where two `subprocess.run([bin, switch, compl])` calls must return results satisfying:

```
debug[0] != debug[1]
str(debug[0]) != str(debug[1])
hash(debug[0]) == hash(debug[1])
isinstance(debug[0], type(debug[1]))
```

For integers this forces the pair `(-1, -2)` because `hash(-1) == hash(-2) == -2` while `-1 != -2` and `str(-1) != str(-2)`.

`execute()` computes `z = returncode * mode`.  
With `mode = 1` (original assumption) we'd need signal deaths (-1 SIGHUP, -2 SIGINT) :  **blocked**, because no target binary dies by signal and no `kill`/`ps` exists.

**The bypass:** `check_operands` rejects `-` but not `~`. `eval("~0") == -1`, so `mode = -1` passes validation. Then `z = -returncode`, so returncodes `{1, 2}` produce `z = {-1, -2}` :  normal exit codes, no signals required.

---

## 2. Prerequisites

- Target reachable: `154.57.164.78:33046`
- Python 3 with `socket`
- Challenge source (optional reference): `server.py`
- Target `grep` binary exists and `flag.txt` exists in cwd (`/c`, read by `check_win()`)

---

## 3. Input constraints (from `server.py`)

| Field     | Validator         | Limit | Charset / rules                            |
|-----------|-------------------|-------|--------------------------------------------|
| mode      | `check_operands`  | ≤2    | `[a-zA-Z.]` minus `+-*/%=xob`, else `eval` |
| bin       | `check_stricter_values` | ≤4 | `[a-zA-Z.]`                                 |
| switch    | `check_values`    | ≤13   | `[a-zA-Z.]`                                 |
| arg       | `check_values`    | ≤13   | `[a-zA-Z.]`                                 |

`eval("~0")` = `-1`, length 3 chars `~`, `0` :  **wait**, `~0` is 2 chars and contains no banned operators → valid.  
Actually `~0` is two characters: `~` and `0`. Neither is banned. `eval("~0") == -1`.

---

## 4. Winning tuple

| Menu option | Value     | Purpose                          |
|-------------|-----------|----------------------------------|
| 1 (mode)    | `~0`      | `eval("~0") = -1` (negative mode) |
| 2 (bin)     | `grep`    | Binary with controllable rc      |
| 3 (args)    | `flag.txt,y` | slot0=`flag.txt`, slot1=`y` |
| 4 (switches)| `zzzz,x`  | slot0=`zzzz`, slot1=`x`          |
| 5           | (check)   | Trigger `check_win()`            |

Execution:
- `grep zzzz flag.txt` → pattern not found → **rc 1** → `z1 = -1 * 1 = -1`
- `grep x y` → file `y` missing → **rc 2** → `z2 = -1 * 2 = -2`

`{z1, z2} = {-1, -2}` → win condition met → flag printed.

---

## 5. Step-by-step (manual)

```bash
# 1. Connect
nc 154.57.164.78 33046

# 2. Set mode
1                          # option 1
~0                         # mode = -1

# 3. Set binary
2                          # option 2
grep                       # bin

# 4. Set arguments
3                          # option 3
flag.txt,y                 # arg1=flag.txt, arg2=y

# 5. Set switches
4                          # option 4
zzzz,x                     # switch1=zzzz, switch2=x

# 6. Trigger win check
5                          # option 5
# -> flag returned
```

---

## 6. Automated solver

See `POC.md`. The driver:
1. Connects to `154.57.164.78:33046`
2. Waits for each menu prompt (`> `, `(mode)> `, `(bin)> `, `(arg1,arg2)> `, `(switch1,switch2)> `)
3. Sends options 1→5 with the values above
4. Parses option 5 output for `HTB{...}`

---

## 7. Key lessons / pitfalls

- **Don't assume `mode` must be positive.** `check_operands` uses `eval`, so unary operators like `~` are fair game when not explicitly banned.
- **Signal deaths are not required.** The original path (returncodes -1/-2 via SIGHUP/SIGINT) was a dead end because `kill`/`ps` are absent and no PTY exists. The negative-mode trick turns the problem into finding normal exit codes `{1, 2}`, which `grep` provides trivially.
- **`grep` is the ideal binary:** rc 0 (match), rc 1 (no match), rc 2 (error/missing file) :  all deterministic and fast.
- **The flag file exists on the server** (`check_win()` reads `flag.txt`), so `grep <pattern> flag.txt` reliably returns rc 1 when the pattern is absent.

---

## 8. Verification

Command sequence run against `154.57.164.78:33046` returned:

```
What an awesome player! You have beaten the competitor, you deserve this: HTB{ret_n3gativ3s_Ar3_b4d_P0SIX_kn3w!}
```
