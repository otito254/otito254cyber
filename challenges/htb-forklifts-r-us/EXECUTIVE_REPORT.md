# EXECUTIVE REPORT :  Forklifts R Us (HTB Challenge)

**Challenge:** Forklifts R Us  
**Platform:** Hack The Box :  authorized ethical-hacking lab  
**Target:** `154.57.164.68:31687`  
**Difficulty:** Easy (3.9 / 17 user votes)  
**Status:** Solved  
**Flag:** `HTB{r3d3f1n3_r34l1ty_w1th_f0rth}`  
**Prepared by:** ktito254  

---

## 1. Summary

The "Forklifts R Us" challenge presents a management console for a forklift diagnostic terminal. Option 3 ("Diagnostic tests") exposes an interactive **Forth interpreter** whose dictionary includes a `system` word that passes an arbitrary string to the host operating-system shell. An unauthenticated user who selects the diagnostic menu gains immediate command execution as an unprivileged user (`ctf`) and can read the challenge flag.

**Root cause:** The diagnostic console embeds an unrestricted Forth interpreter with dangerous words (`system`, `execute`, `evaluate`, file I/O) exposed to the operator, with no authentication or sandboxing.

**Business impact:** Complete compromise of the diagnostic terminal's application context, including arbitrary command execution and retrieval of sensitive files (the flag). In a production environment this would extend to credential theft, lateral movement, and disruption of forklift fleet operations.

**Risk rating:** **High** (for an "Easy"-rated challenge shell; trivially exploitable, no authentication required).

---

## 2. Technical Findings

| # | Finding | Severity |
|---|---|---|
| 1 | Unauthenticated access to Forth diagnostic interpreter via menu option 3 | High |
| 2 | `system` word exposes arbitrary shell command execution | High |
| 3 | World-readable flag file (`/home/ctf/flag.txt`, mode 664) | Medium |
| 4 | No input sanitization or command allow-listing on `system` input | High |

### Attack path
1. Connect to `154.57.164.68:31687`.
2. Select menu option `3` to enter the Forth interpreter.
3. Execute `s" whoami" system` → confirms code execution as user `ctf`.
4. Execute `s" cat /home/ctf/flag.txt" system` → retrieves `HTB{r3d3f1n3_r34l1ty_w1th_f0rth}`.

No brute force, credentials, or prior access were required.

---

## 3. Evidence

- Menu banner confirms service identity: `Forklifts R Us -- We Stack 'm High!`
- Dictionary dump (`words` command) lists `system` among available Forth words.
- `whoami` returned `ctf`; `id` returned `uid=999(ctf) gid=999(ctf)`.
- `flag.txt` located at `/home/ctf/flag.txt` (33 bytes, world-readable).
- Flag value: `HTB{r3d3f1n3_r34l1ty_w1th_f0rth}`.

---

## 4. Recommendations

### Immediate (short-term)
1. Remove `system`, `call`, `execute`, `evaluate`, `include`, `include-file`, and file I/O words from the diagnostic Forth image.
2. Require authentication before granting access to the diagnostic console.
3. Restrict permissions on `flag.txt` and any production secrets (`chmod 600`, owned by root).
4. Run the diagnostic interpreter in a sandboxed container with a restricted filesystem and no shell access.

### Strategic (long-term)
1. Threat-model embedded diagnostic consoles in industrial equipment; treat them as privileged access points.
2. Implement a command allow-list for any diagnostic shell rather than exposing a general interpreter.
3. Add audit logging to all diagnostic sessions.
4. Segregate diagnostic networks from operational forklift control networks.

---

## 5. Conclusion

"Forklifts R Us" is an Easy-rated challenge that demonstrates how an exposed interpreter with a `system`-equivalent word yields immediate arbitrary code execution. The issue is resolved by removing dangerous words from the diagnostic dictionary, authenticating console access, and sandboxing the interpreter. The challenge flag `HTB{r3d3f1n3_r34l1ty_w1th_f0rth}` was retrieved successfully.
