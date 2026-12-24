# Broken Shell :  EXECUTIVE_REPORT.md
## Management Summary

### Challenge: Broken Shell
- **Difficulty:** Easy (4.8★, 46 solves, 260 XP)
- **Category:** Restricted Shell / Sandbox Escape
- **Status:** SOLVED
- **Flag:** `HTB{?y0u?4r3?4?tru3?b45h?3xp3rt}`

### Executive Summary
The challenge presents a "secure sandbox environment" that claims to be "inescapable" by restricting shell input to a whitelist of symbols and digits, explicitly forbidding all alphabetic characters. The intended message :  "security at its best" :  is misleading: the restriction is applied to the raw input string, not to the results of shell expansion.

An attacker can abuse bash parameter expansion to synthesize arbitrary characters (including letters) from the shell's own `$0` value, which contains the full path `/home/restricted_user/broken_shell.sh`. By using `${0:OFFSET:LENGTH}` substring expansion :  whose syntax uses only digits, colons, braces, and dollar signs (all whitelisted) :  the attacker extracts individual characters from `$0` and assembles the command `/bin/sh`, spawning an unrestricted shell. From there, the flag is read directly.

### Vulnerability
- **Root cause:** Input filtering that inspects the literal command string rather than expanded output.
- **Impact:** Complete bypass of the sandbox; arbitrary command execution as `restricted_user` (uid 101).
- **Affected component:** `/home/restricted_user/broken_shell.sh` (the restricted shell wrapper).

### Attack Chain (Summary)
1. Probe `${0:N:1}` to decode the script path from `$0`.
2. Assemble `/bin/sh` from extracted characters via `${0:0:1}${0:22:1}${0:11:1}${0:27:1}${0:0:1}${0:29:1}${0:30:1}`.
3. Execute `/bin/sh` to obtain an unrestricted shell.
4. `cat /home/restricted_user/this_is_the_flag_gg` to retrieve the flag.

### Business/Security Context
This is a training/lab scenario, but the pattern generalizes to any environment that filters input by character class while still invoking a capable interpreter. The core lesson: **character whitelisting must account for expansion/globbing/parameter substitution**, not just literal input.

### Remediation
- Do not rely on character-blacklist/whitelist filters for shell input. Use an allowlist of executable commands and arguments (e.g., a restricted `execve` allowlist), not a character filter on the command line.
- If shell expansion must be permitted, sanitize the *expanded* command (post-expansion validation) rather than the raw input.
- Run sandboxed shells with `rbash`/`restricted bash` plus a `PATH` that contains no writable directories, and disable `command_not_found_handle` and function exports.
- Prefer dropping privileges to a dedicated account with no access to sensitive files; the flag file here was world-readable (`-rw-rw-r--`), which compounded the impact.

### Conclusion
The "inescapable" sandbox was escapable in seconds via bash parameter expansion. The design flaw is treating a character filter as a security boundary; it is not.